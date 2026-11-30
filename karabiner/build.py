#!/usr/bin/env python3
"""Layer tables -> karabiner/layers.json + vscode/keybindings.json + keyboard/toucan.keymap.
Run: python3 karabiner/build.py

One set of MAC/APP/CODE tables feeds the Karabiner test bench (built-in Mac keyboard), VS Code and
the Toucan firmware. Layers are sticky: tap the trigger, press ONE key, back to normal. Any key not
in the layer cancels it (and is swallowed). A layer key sits where its letter sits on BASE, so the
tables may only use keys that exist on the Toucan BASE layer (GRID below; no brackets, no digits).
Key names are Karabiner's; VS_KEY and ZMK_KEY translate the ones the others spell differently.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
C, O, S, K = "left_command", "left_option", "left_shift", "left_control"
CODE_MODS = [K, O, C]  # reserved chord: nothing in macOS or VS Code uses ctrl+alt+cmd+letter

# layer -> (trigger key, {key: (label, key_to_send, modifiers)})
MAC = ("right_option", {
    "spacebar": ("Spotlight", "spacebar", [C]),
    "tab": ("last app", "tab", [C]),
    "j": ("desktop left", "left_arrow", [K]),
    "l": ("desktop right", "right_arrow", [K]),
    "i": ("Mission Control", "up_arrow", [K]),
    "k": ("app windows", "down_arrow", [K]),
    "w": ("next window", "grave_accent_and_tilde", [C]),
    "f": ("fullscreen", "f", [K, C]),
    "s": ("screenshot area", "4", [C, S]),
    "a": ("screenshot menu", "5", [C, S]),
    "e": ("emoji", "spacebar", [K, C]),
    "q": ("lock", "q", [K, C]),
})
APP = ("caps_lock", {
    **{k: (label, k, [C]) for k, label in {
        "s": "save", "f": "find", "w": "close", "t": "new tab", "n": "new", "o": "open",
        "z": "undo", "x": "cut", "c": "copy", "v": "paste", "a": "select all",
        "r": "reload", "q": "quit", "comma": "settings"}.items()},
    "y": ("redo", "z", [C, S]),
    "j": ("prev tab", "open_bracket", [C, S]),
    "l": ("next tab", "close_bracket", [C, S]),
})
# Directions are always the inverted T i/j/k/l: the index never leaves its home column for them.
# key -> (label, VS Code command). r is taken by an existing binding, so rename is n ("name").
CODE_CMDS = {
    "p": ("open file", "workbench.action.quickOpen"),
    "c": ("commands", "workbench.action.showCommands"),
    "t": ("terminal", "workbench.action.terminal.toggleTerminal"),
    "e": ("explorer", "workbench.view.explorer"),
    "g": ("git", "workbench.view.scm"),
    "f": ("search all", "workbench.action.findInFiles"),
    "b": ("sidebar", "workbench.action.toggleSidebarVisibility"),
    "a": ("agents", "workbench.action.openAgentsWindow"),
    "d": ("definition", "editor.action.revealDefinition"),
    "u": ("usages", "editor.action.goToReferences"),
    "n": ("rename", "editor.action.rename"),
    "o": ("symbol", "workbench.action.gotoSymbol"),
    "q": ("quick fix", "editor.action.quickFix"),
    "slash": ("comment", "editor.action.commentLine"),
    "j": ("prev tab", "workbench.action.previousEditor"),
    "l": ("next tab", "workbench.action.nextEditor"),
    "k": ("next problem", "editor.action.marker.nextInFiles"),
    "i": ("prev problem", "editor.action.marker.prevInFiles"),
    "m": ("problems", "workbench.actions.view.problems"),
    "s": ("split", "workbench.action.splitEditor"),
    "z": ("back", "workbench.action.navigateBack"),
    "x": ("forward", "workbench.action.navigateForward"),
}
CODE = ("right_command", {k: (label, k, CODE_MODS) for k, (label, _) in CODE_CMDS.items()})
LAYERS = {"MAC": MAC, "APP": APP, "CODE": CODE}

SHOW = {"spacebar": "space", "comma": ",", "slash": "/"}
VS_KEY = {"slash": "/"}
# Hand-made bindings carried over from before the reset.
KEPT = [
    {"key": "ctrl+1", "command": "-workbench.action.openEditorAtIndex1"},
    {"key": "ctrl+1", "command": "workbench.action.toggleMaximizedAuxiliaryBar"},
    {"key": "cmd+shift+a", "command": "workbench.action.openAgentsWindow", "when": "!isSessionsWindow"},
    {"key": "ctrl+alt+cmd+r", "command": "workbench.action.chat.agentHost.reloadAgentConfiguration", "args": "claude"},
]


def var(n):
    return {"set_variable": {"name": "layer", "value": n}}


def note(text):
    return {"set_notification_message": {"id": "layer", "text": text}}


def manipulators():
    triggers, keys, fallbacks = [], [], []
    for n, (name, (trigger, table)) in enumerate(LAYERS.items(), start=1):
        legend = name + ":  " + "   ".join(f"{SHOW.get(k, k)} {v[0]}" for k, v in table.items())
        arm = [var(n), note(legend)]
        t = {"type": "basic", "from": {"key_code": trigger, "modifiers": {"optional": ["any"]}}}
        # caps lock becomes a pure layer key; the right-hand modifiers still work when held
        t |= {"to": arm} if trigger == "caps_lock" else {"to": [{"key_code": trigger}], "to_if_alone": arm}
        triggers.append(t)
        cond = [{"type": "variable_if", "name": "layer", "value": n}]
        for k, (_, out, mods) in table.items():
            keys.append({"type": "basic", "conditions": cond, "from": {"key_code": k},
                         "to": [{"key_code": out, "modifiers": mods}, var(0), note("")]})
        fallbacks.append({"type": "basic", "conditions": cond, "from": {"any": "key_code"},
                          "to": [var(0), note("")]})
    return triggers + keys + fallbacks  # order matters: first match wins


# ---- Toucan2 (ZMK). Board: beekeeb Toucan2, 42 keys, 3x6 + 3 thumbs per side. ----
# Draft-only revision: layer IDs and behavior change; do not flash until explicitly approved.
ZMK_LAYERS = ["BASE", "SYM", "NAV", "MAC", "APP", "CODE"]
ALL_ZMK_LAYERS = ZMK_LAYERS + ["MIRROR"] + [n + "_M" for n in ZMK_LAYERS[1:]] + ["INPUT", "INPUT_M"]
# INPUT is reflected on both halves, independently of the transpose state.
# (left-side position, unshifted action, shifted action); reflected positions are derived.
INPUT_ACTIONS = [
    (1, "&to BASE", "&bt BT_SEL 0"), (2, "&to SYM", "&bt BT_SEL 1"),
    (3, "&to NAV", "&bt BT_SEL 2"), (4, "&to MAC", "&bt BT_SEL 3"),
    (5, "&to APP", "&bt BT_SEL 4"),
    (13, "&to CODE", "&flash_target 1"), (14, "&none", "&flash_target 0"),
    (15, "&none", "&studio_unlock"), (16, "&none", "&out OUT_USB"),
    (17, "&none", "&out OUT_BLE"), (25, "&none", "&bt BT_CLR"),
]
ZMK_MOD = {C: "LG", O: "LA", S: "LS", K: "LC"}
ZMK_KEY = {"spacebar": "SPACE", "tab": "TAB", "comma": "COMMA", "slash": "FSLH",
           "left_arrow": "LEFT", "right_arrow": "RIGHT", "up_arrow": "UP", "down_arrow": "DOWN",
           "grave_accent_and_tilde": "GRAVE", "open_bracket": "LBKT", "close_bracket": "RBKT"}
# Original QWERTY anchors for command-layer tables ("-" = not a table key).
# BASE is being reviewed independently; do not move other layers until their review.
GRID = """
    -  q  w  e  r  t      y  u  i      o       p          -
    -  a  s  d  f  g      h  j  k      l       semicolon  quote
    -  z  x  c  v  b      n  m  comma  period  slash      tab
                -  -  spacebar      -  -  -
"""
# Hand-written layers. Built around where it hurts, worst first: index sideways reach (the inner
# columns t g b / y h n), index presses, thumb spread, and the right hand more than the left.
# Inner thumbs are left-click (transpose on INPUT); middle thumbs right-click; outer thumbs Enter.
HAND = {
    "BASE": """
        &sl MAC    &kp Q  &kp W  &kp E  &kp R  &kp T      &kp Y  &kp U  &kp I      &kp O    &kp TAB       &sl CODE
        &sl APP    &kp A  &kp S  &kp D  &kp F  &kp G      &kp H  &kp J  &kp K      &kp L    &kp RET   &kp SQT
        &kp LSHFT  &kp Z  &kp X  &kp C  &kp V  &kp B      &kp N  &kp M  &kp P  &kp BSPC &kp DEL   &kp TAB
                          &lt NAV ESC  &mkp RCLK  &mkp LCLK      &mkp LCLK  &mkp RCLK  &sl SYM
    """,
    # right hand: arrows on the inverted T i/j/k/l, word moves beside up, line ends below, pages on
    # the pinky. left hand: sticky modifiers on the home row, Bluetooth on top, volume below.
    "NAV": """
        &bt BT_CLR      &bt BT_SEL 0  &bt BT_SEL 1  &bt BT_SEL 2  &bt BT_SEL 3  &bt BT_SEL 4      &none  &kp LA(LEFT)  &kp UP    &kp LA(RIGHT)  &kp PG_UP  &kp DEL
        &none           &sk LCTRL     &sk LALT      &sk LGUI      &kp LSHFT     &none             &none  &kp LEFT      &kp DOWN  &kp RIGHT      &kp PG_DN  &none
        &studio_unlock  &bootloader   &kp C_VOL_DN  &kp C_MUTE    &kp C_VOL_UP  &none             &none  &kp LG(LEFT)  &none     &kp LG(RIGHT)  &bootloader &none
                                                    &trans        &mkp RCLK     &mkp LCLK         &mkp LCLK &mkp RCLK  &trans
    """,
    # SYM: number pad shifted one column toward the split, with two operator columns.
    "SYM": """
        &mo INPUT  &kp EXCL  &kp AT    &kp LBRC  &kp RBRC  &kp TILDE      &kp N7  &kp N8  &kp N9  &kp STAR  &kp FSLH  &mo INPUT
        &kp LSHFT  &kp SQT   &kp DQT   &kp LPAR  &kp RPAR  &kp EQUAL      &kp N4  &kp N5  &kp N6  &kp N0    &kp DOT   &kp SPACE
        &kp SPACE  &kp BSLH  &kp GRAVE &kp LBKT  &kp RBKT  &kp AMPS       &kp N1  &kp N2  &kp N3  &kp PLUS  &kp MINUS &kp LSHFT
                                       &kp RET  &mkp RCLK  &mkp LCLK      &mkp LCLK  &mkp RCLK  &none
    """,

}
ZMK_HEAD = """\
// GENERATED by karabiner/build.py. Edit the tables there and rerun; do not edit this file.
// Changes made in ZMK Studio live on the keyboard only and hide this file until "Restore stock".
#include <behaviors.dtsi>
#include <dt-bindings/zmk/keys.h>
#include <dt-bindings/zmk/bt.h>
#include <dt-bindings/zmk/pointing.h>
#include <dt-bindings/zmk/outputs.h>

DEFINES

// Same cursor, scroll, zoom and swipe gestures on every layer. Do not replace the active layer
// while touching the trackpad, or turn cursor motion into scrolling on SYM/NAV.
&trackpad_listener {
    input-processors = <&zip_xy_scaler 100 100>, <&zip_scroll_scaler 1 20>,
                       <&zip_zoom_mapper>, <&swipe_button_mapper>;
    /delete-node/ scroller;
};

// Legacy sticky-layer timeout; INPUT itself uses momentary &mo, not &sl.
&sl { release-after-ms = <2000>; };
// lt: the NAV thumb is esc on a tap. "balanced" = NAV once another key goes down and up under it.
&lt { flavor = "balanced"; tapping-term-ms = <200>; };

/ {
  behaviors {
    space_tab: space_tab {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp SPACE>, <&kp TAB>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
MIRROR_SELECTORS
BASE_CONTROLS
    flash_target: flashdst {
      compatible = "zmk,behavior-target-bootloader";
      #binding-cells = <1>;
    };
INPUT_BEHAVIORS
  };
  conditional_layers {
    compatible = "zmk,conditional-layers";
MIRROR_CONDITIONS
  };
  keymap {
    compatible = "zmk,keymap";

LAYERS
  };
};
"""


def zmk_kp(key, mods):
    out = ZMK_KEY.get(key) or (key.upper() if key.isalpha() else "N" + key)
    for m in reversed(mods):
        out = f"{ZMK_MOD[m]}({out})"
    return "&kp " + out


def mirror_keys(keys):
    """Reflect each complete row, including the six thumb keys, across the split."""
    return sum([keys[a:b][::-1] for a, b in ((0, 12), (12, 24), (24, 36), (36, 42))], [])


def draft_layers():
    anchors = GRID.split()
    layers = {}
    for name in ZMK_LAYERS:
        if name in HAND:
            keys = [k.strip() for k in re.findall(r"&[^&]+", HAND[name])]
        else:
            table = LAYERS[name][1]
            keys = [zmk_kp(*table[k][1:]) if k in table else "&none" for k in anchors]
        assert len(keys) == 42, name
        # INPUT owns all connection and maintenance actions now.
        keys = ["&none" if k.startswith(("&bt ", "&bootloader", "&studio_unlock")) else k for k in keys]
        for pos in (0, 11):
            keys[pos] = "&mo INPUT"
        for pos in (12, 23):
            keys[pos] = "&kp LSHFT"
        for pos in (24, 35):
            keys[pos] = "&space_tab" if name == "BASE" else "&kp SPACE"
        # Both outer thumbs are Enter on every layer.
        keys[36:42] = ["&kp RET", "&mkp RCLK", "&mkp LCLK", "&mkp LCLK", "&mkp RCLK", "&kp RET"]
        if name == "BASE":
            # Shift uppercases letters, but must not turn Enter/Tab/etc. into host shortcuts.
            keys = ["&base_" + k[4:].lower() if k in
                    ("&kp TAB", "&kp RET", "&kp BSPC", "&kp DEL") else k for k in keys]
        layers[name] = keys
    layers["MIRROR"] = mirror_keys(layers["BASE"])
    for name in ZMK_LAYERS[1:]:
        layers[name + "_M"] = mirror_keys(layers[name])
    # Both INPUT orientations have the same geometry. Only layer-selection targets differ
    # internally, so selecting a layer retains the user's current transpose state.
    for name, prefix in (("INPUT", "input"), ("INPUT_M", "input_m")):
        inputs = ["&none"] * 42
        for pos in (0, 11): inputs[pos] = "&mo INPUT"
        for pos in (12, 23): inputs[pos] = "&kp LSHFT"
        for pos in (24, 35): inputs[pos] = "&kp SPACE"
        for pos in (36, 41): inputs[pos] = "&kp RET"
        for pos, _, _ in INPUT_ACTIONS:
            reflected = (pos // 12) * 12 + 11 - pos % 12
            inputs[pos] = inputs[reflected] = f"&{prefix}_{pos}"
        inputs[37:41] = ["&mkp RCLK", "&tog MIRROR", "&tog MIRROR", "&mkp RCLK"]
        layers[name] = inputs
    return layers


def zmk_keymap():
    layers = draft_layers()
    out = ""
    for name in ALL_ZMK_LAYERS:
        keys = layers[name]
        width = max(map(len, keys)) + 2
        rows = [keys[:12], keys[12:24], keys[24:36], keys[36:]]
        body = "\n".join("        " + (" " * (3 * width) if i == 3 else "") +
                         "".join(k.ljust(width) for k in row).rstrip() for i, row in enumerate(rows))
        label = "BASE mirrored" if name == "MIRROR" else name.replace("_M", " mirrored")
        out += (f'    {name.lower()} {{\n      display-name = "{label}";\n      bindings = <\n'
                f"{body}\n      >;\n    }};\n\n")
    defines = "\n".join(f"#define {n} {i}" for i, n in enumerate(ALL_ZMK_LAYERS))
    selectors = ""
    for name in ZMK_LAYERS:
        binding = "&to MIRROR" + (">, <&tog " + name if name != "BASE" else "")
        selectors += (f'    select_m_{name.lower()}: select_m_{name.lower()} {{\n'
                      '      compatible = "zmk,behavior-macro";\n      #binding-cells = <0>;\n'
                      f'      bindings = <{binding}>;\n      wait-ms = <0>;\n      tap-ms = <0>;\n    }};\n')
    conditions = ""
    for name in ZMK_LAYERS[1:] + ["INPUT"]:
        conditions += (f"    mirror_{name.lower()} {{ if-layers = <MIRROR {name}>; "
                       f"then-layer = <{name}_M>; }};\n")
    controls = ""
    for key in ("TAB", "RET", "BSPC", "DEL"):
        controls += (f'    base_{key.lower()}: base_{key.lower()} {{\n'
                     '      compatible = "zmk,behavior-mod-morph";\n      #binding-cells = <0>;\n'
                     f'      bindings = <&kp {key}>, <&kp {key}>;\n'
                     '      mods = <(MOD_LSFT|MOD_RSFT)>;\n    };\n')
    input_behaviors = ""
    for prefix in ("input", "input_m"):
        for pos, plain, shifted in INPUT_ACTIONS:
            if prefix == "input_m" and plain.startswith("&to "):
                plain = "&select_m_" + plain[4:].lower()
            node = f"{prefix}_{pos}"
            input_behaviors += (f'    {node}: {node} {{\n'
                                '      compatible = "zmk,behavior-mod-morph";\n      #binding-cells = <0>;\n'
                                f'      bindings = <{plain}>, <{shifted}>;\n'
                                '      mods = <(MOD_LSFT|MOD_RSFT)>;\n    };\n')
    return (ZMK_HEAD.replace("DEFINES", defines).replace("LAYERS\n", out)
            .replace("MIRROR_SELECTORS", selectors).replace("MIRROR_CONDITIONS", conditions)
            .replace("BASE_CONTROLS", controls).replace("INPUT_BEHAVIORS", input_behaviors))


def draw_layers():
    """keyboard/layers.svg: the printable picture, drawn from the generated keymap."""
    # keymap-drawer shows these labels instead of the raw chords (JSON is valid YAML)
    labels = {zmk_kp(out, mods): label for _, table in LAYERS.values() for label, out, mods in table.values()}
    labels["&studio_unlock"] = "Studio unlock"
    labels["&bootloader"] = "Flash half"
    labels["&mkp LCLK"] = "Left click"
    labels["&mkp RCLK"] = "Right click"
    labels["&sk LGUI"] = {"t": "Cmd", "h": "sticky"}
    labels["&kp LG(LEFT)"] = "Line start"
    labels["&kp LG(RIGHT)"] = "Line end"
    labels["&mo INPUT"] = {"t": "INPUT", "h": "hold"}
    labels["&space_tab"] = {"t": "Space", "s": "Tab"}
    labels["&kp SPACE"] = "Space"
    labels["&kp LSHFT"] = {"t": "Shift", "h": "hold"}
    labels["&tog MIRROR"] = {"t": "Transpose", "h": "toggle"}
    labels["&kp BSPC"] = "Backspace"
    labels["&kp RET"] = "Enter"
    for key, label in (("TAB", "Tab"), ("RET", "Enter"), ("BSPC", "Backspace"), ("DEL", "Delete")):
        labels["&base_" + key.lower()] = label
    labels["&none"] = "—"
    labels["&out OUT_USB"] = "USB"
    labels["&out OUT_BLE"] = "Bluetooth"
    labels["&bt BT_CLR"] = {"t": "Clear bond", "h": "pair anew"}
    for i in range(5): labels[f"&bt BT_SEL {i}"] = f"Device {i + 1}"
    for name in ZMK_LAYERS:
        labels["&to " + name] = {"t": name, "h": "select"}
        labels["&select_m_" + name.lower()] = {"t": name, "h": "select"}
    labels["&flash_target 1"] = "Flash RIGHT"
    labels["&flash_target 0"] = "Flash LEFT"
    for prefix in ("input", "input_m"):
        for pos, plain, shifted in INPUT_ACTIONS:
            plain_label = plain[4:] if plain.startswith("&to ") else "—"
            shifted_label = labels[shifted]
            if isinstance(shifted_label, dict):
                shifted_label = shifted_label["t"]
            labels[f"&{prefix}_{pos}"] = {"t": plain_label, "s": shifted_label}
    cfg = ROOT / "keyboard/keymap_drawer.yaml"
    cfg.write_text(json.dumps({"parse_config": {"raw_binding_map": labels}}, indent=1) + "\n")
    if not shutil.which("uvx"):
        return print("skipped keyboard/layers.svg: uvx not found (https://docs.astral.sh/uv/)")
    km = ["uvx", "--from", "keymap-drawer", "keymap", "-c", str(cfg)]
    parsed = subprocess.run(km + ["parse", "-z", str(ROOT / "keyboard/toucan.keymap")],
                            check=True, capture_output=True).stdout
    ortho = json.dumps({"split": True, "rows": 3, "columns": 6, "thumbs": 3})
    visible = ["BASE", "INPUT", "INPUT + SHIFT", "SYM", "NAV", "MAC", "APP", "CODE"]
    # Reorder only the drawing data, never the firmware's numeric layer IDs. Use the YAML
    # dependency already supplied by keymap-drawer rather than require a system installation.
    parsed = subprocess.run(
        ["uvx", "--from", "keymap-drawer", "python", "-c",
         "import sys,json,yaml; d=yaml.safe_load(sys.stdin); "
         "d['layers']['INPUT + SHIFT']=[({'t': k.get('s', k.get('t', '')), "
         "'h': k.get('h', '')} if isinstance(k,dict) else k) for k in d['layers']['INPUT']]; "
         "d['layers']['INPUT']=[({k:v for k,v in x.items() if k!='s'} if isinstance(x,dict) else x) "
         "for x in d['layers']['INPUT']]; "
         "d['layers']={k:d['layers'][k] for k in json.loads(sys.argv[1])}; print(json.dumps(d))",
         json.dumps(visible)], input=parsed, check=True, capture_output=True).stdout
    svg = subprocess.run(km + ["draw", "-", "--ortho-layout", ortho, "-s", *visible], input=parsed,
                         check=True, capture_output=True).stdout
    (ROOT / "keyboard/layers.svg").write_bytes(svg)
    for filename, names in (("base-input.svg", ["BASE", "INPUT", "INPUT + SHIFT"]),
                            ("sym.svg", ["SYM"]), ("input.svg", ["INPUT", "INPUT + SHIFT"])):
        focused = subprocess.run(km + ["draw", "-", "--ortho-layout", ortho, "-s", *names],
                                 input=parsed, check=True, capture_output=True).stdout
        (ROOT / "keyboard" / filename).write_bytes(focused)


def karabiner_profile(rule):
    """Put the rule in a 'Layers' profile of the live karabiner.json. 'Default' stays untouched, so
    the Karabiner menu bar icon is the off switch: pick Default and the Mac is plain again."""
    path = pathlib.Path.home() / ".config/karabiner/karabiner.json"
    kb = {"virtual_hid_keyboard": {"keyboard_type_v2": "ansi"}}
    cfg = json.loads(path.read_text()) if path.exists() else {"profiles": [{"name": "Default", "selected": True, **kb}]}
    layers = next((p for p in cfg["profiles"] if p["name"] == "Layers"), None)
    if layers is None:
        layers = {"name": "Layers", "selected": False, **kb}
        cfg["profiles"].append(layers)
    layers["complex_modifications"] = {**layers.get("complex_modifications", {}), "rules": [rule]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cfg, indent=4) + "\n")
    print(f"Karabiner profile 'Layers' updated in {path}")


def main():
    rule = {"description": "Sticky layers: right_option=MAC, caps_lock=APP, right_command=CODE",
            "manipulators": manipulators()}
    if sys.argv[1:] == ["karabiner-profile"]:
        return karabiner_profile(rule)
    out = {"title": "dotfiles layers (Toucan prototype)", "rules": [rule]}
    (ROOT / "karabiner/layers.json").write_text(json.dumps(out, indent=1) + "\n")
    binds = KEPT + [{"key": "ctrl+alt+cmd+" + VS_KEY.get(k, k), "command": cmd}
                    for k, (_, cmd) in CODE_CMDS.items()]
    (ROOT / "vscode/keybindings.json").write_text(json.dumps(binds, indent=4) + "\n")
    (ROOT / "keyboard/toucan.keymap").write_text(zmk_keymap())
    draw_layers()

    # self-check: one binding per CODE key, no clash with kept bindings, no key doubles as a trigger
    chords = [b["key"] for b in binds if not b["command"].startswith("-")]
    assert len(chords) == len(set(chords)), "duplicate chord"
    for name, (trigger, table) in LAYERS.items():
        assert trigger not in table, name
    print(f"ok: {len(rule['manipulators'])} manipulators, {len(binds)} VS Code bindings")


if __name__ == "__main__":
    main()
