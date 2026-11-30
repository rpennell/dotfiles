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
# The board's toucan.dtsi fixes two things: the trackpad scrolls while layer 1 or 2 is held (so SYM
# and NAV), and a finger on the trackpad holds layer 4 (so MOU, the mouse buttons, must be 4th).
ZMK_LAYERS = ["BASE", "SYM", "NAV", "MAC", "MOU", "APP", "CODE"]
ZMK_MOD = {C: "LG", O: "LA", S: "LS", K: "LC"}
ZMK_KEY = {"spacebar": "SPACE", "tab": "TAB", "comma": "COMMA", "slash": "FSLH",
           "left_arrow": "LEFT", "right_arrow": "RIGHT", "up_arrow": "UP", "down_arrow": "DOWN",
           "grave_accent_and_tilde": "GRAVE", "open_bracket": "LBKT", "close_bracket": "RBKT"}
# Which Karabiner key each of the 42 positions is on BASE ("-" = not a table key).
GRID = """
    -  q  w  e  r  t      y  u  i      o       p          -
    -  a  s  d  f  g      h  j  k      l       semicolon  quote
    -  z  x  c  v  b      n  m  comma  period  slash      tab
                -  -  spacebar      -  -  -
"""
# Hand-written layers. Built around where it hurts, worst first: index sideways reach (the inner
# columns t g b / y h n), index presses, thumb spread, and the right hand more than the left.
# So: nothing new goes on an inner column, each thumb's most-used key is its middle (resting) key,
# the one held thumb key (NAV) is the left tucked one, and SYM is a tap, not a hold.
HAND = {
    "BASE": """
        &sl MAC    &kp Q  &kp W  &kp E  &kp R  &kp T      &kp Y  &kp U  &kp I      &kp O    &kp P     &sl CODE
        &sl APP    &kp A  &kp S  &kp D  &kp F  &kp G      &kp H  &kp J  &kp K      &kp L    &kp SEMI  &kp SQT
        &sk LSHFT  &kp Z  &kp X  &kp C  &kp V  &kp B      &kp N  &kp M  &kp COMMA  &kp DOT  &kp FSLH  &kp TAB
                          &lt NAV ESC  &kp SPACE  &sk LGUI      &kp RET  &kp BSPC  &sl SYM
    """,
    # right hand: arrows on the inverted T i/j/k/l, word moves beside up, line ends below, pages on
    # the pinky. left hand: sticky modifiers on the home row, Bluetooth on top, volume below.
    "NAV": """
        &bt BT_CLR      &bt BT_SEL 0  &bt BT_SEL 1  &bt BT_SEL 2  &bt BT_SEL 3  &bt BT_SEL 4      &none  &kp LA(LEFT)  &kp UP    &kp LA(RIGHT)  &kp PG_UP  &kp DEL
        &none           &sk LCTRL     &sk LALT      &sk LGUI      &sk LSHFT     &none             &none  &kp LEFT      &kp DOWN  &kp RIGHT      &kp PG_DN  &none
        &studio_unlock  &bootloader   &kp C_VOL_DN  &kp C_MUTE    &kp C_VOL_UP  &none             &none  &kp LG(LEFT)  &none     &kp LG(RIGHT)  &bootloader &none
                                                    &trans        &trans        &trans            &trans &trans        &trans
    """,
    # left hand: programming symbols, pairs side by side, most used on the home row.
    # right hand: number pad (0 under the pinky, . below it) plus the four leftover symbols.
    # SYM is sticky: tap it then one key, or hold it for a run of digits.
    # Not here because BASE + shift already types them: < > ? : "
    "SYM": """
        &kp TILDE  &kp EXCL  &kp AT    &kp LBRC  &kp RBRC  &kp CARET      &none  &kp N7  &kp N8  &kp N9  &kp HASH  &kp GRAVE
        &kp UNDER  &kp MINUS &kp EQUAL &kp LPAR  &kp RPAR  &kp STAR       &none  &kp N4  &kp N5  &kp N6  &kp N0    &kp DLLR
        &kp PIPE   &kp BSLH  &kp PLUS  &kp LBKT  &kp RBKT  &kp AMPS       &none  &kp N1  &kp N2  &kp N3  &kp DOT   &kp PRCNT
                                       &trans    &trans    &trans         &trans &trans  &trans
    """,
    # stock Toucan2 layer: active while a finger is on the trackpad; the thumbs are mouse buttons.
    "MOU": """
        &trans  &trans  &trans  &trans  &trans  &trans      &trans  &trans  &trans  &trans  &trans  &trans
        &trans  &trans  &trans  &trans  &trans  &trans      &trans  &trans  &trans  &trans  &trans  &trans
        &trans  &trans  &trans  &trans  &trans  &trans      &trans  &trans  &trans  &trans  &trans  &trans
                        &mkp MCLK  &mkp LCLK  &mkp RCLK      &mkp LCLK  &mkp RCLK  &mkp MCLK
    """,
}
ZMK_HEAD = """\
// GENERATED by karabiner/build.py. Edit the tables there and rerun; do not edit this file.
// Changes made in ZMK Studio live on the keyboard only and hide this file until "Restore stock".
#include <behaviors.dtsi>
#include <dt-bindings/zmk/keys.h>
#include <dt-bindings/zmk/bt.h>
#include <dt-bindings/zmk/pointing.h>

DEFINES

// Tuning knobs. sl: how long an armed MAC/APP/CODE/SYM layer waits for its one key.
&sl { release-after-ms = <2000>; };
// lt: the NAV thumb is esc on a tap. "balanced" = NAV once another key goes down and up under it.
&lt { flavor = "balanced"; tapping-term-ms = <200>; };

/ {
  keymap {
    compatible = "zmk,keymap";

LAYERS
    extra_1 { status = "reserved"; };
  };
};
"""


def zmk_kp(key, mods):
    out = ZMK_KEY.get(key) or (key.upper() if key.isalpha() else "N" + key)
    for m in reversed(mods):
        out = f"{ZMK_MOD[m]}({out})"
    return "&kp " + out


def zmk_keymap():
    rows = [r.split() for r in GRID.strip().splitlines()]
    assert [len(r) for r in rows] == [12, 12, 12, 6], "GRID is not 3x12 + 6"
    out = ""
    for name in ZMK_LAYERS:
        if name in HAND:
            body = HAND[name].rstrip().strip("\n")
            assert body.count("&") == 42, f"{name}: not 42 bindings"
        else:
            table = LAYERS[name][1]
            missing = set(table) - {k for r in rows for k in r}
            assert not missing, f"{name}: {missing} not on the Toucan BASE layer"
            cells = [[zmk_kp(*table[k][1:]) if k in table else "&none" for k in r] for r in rows]
            width = max(len(c) for r in cells for c in r) + 2
            lines = ["".join(c.ljust(width) for c in r).rstrip() for r in cells]
            lines[3] = " " * (3 * width) + lines[3]
            legend = "  ".join(f"{SHOW.get(k, k)}={v[0]}" for k, v in table.items())
            body = "\n".join(" " * 8 + line for line in [f"// {legend}"] + lines)
        out += (f'    {name.lower()} {{\n      display-name = "{name}";\n      bindings = <\n'
                f"{body}\n      >;\n    }};\n\n")
    defines = "\n".join(f"#define {n} {i}" for i, n in enumerate(ZMK_LAYERS))
    return ZMK_HEAD.replace("DEFINES", defines).replace("LAYERS\n", out)


def draw_layers():
    """keyboard/layers.svg: the printable picture, drawn from the generated keymap."""
    # keymap-drawer shows these labels instead of the raw chords (JSON is valid YAML)
    labels = {zmk_kp(out, mods): label for _, table in LAYERS.values() for label, out, mods in table.values()}
    labels["&studio_unlock"] = "Studio unlock"
    labels["&bootloader"] = "Flash half"
    cfg = ROOT / "keyboard/keymap_drawer.yaml"
    cfg.write_text(json.dumps({"parse_config": {"raw_binding_map": labels}}, indent=1) + "\n")
    if not shutil.which("uvx"):
        return print("skipped keyboard/layers.svg: uvx not found (https://docs.astral.sh/uv/)")
    km = ["uvx", "--from", "keymap-drawer", "keymap", "-c", str(cfg)]
    parsed = subprocess.run(km + ["parse", "-z", str(ROOT / "keyboard/toucan.keymap")],
                            check=True, capture_output=True).stdout
    ortho = json.dumps({"split": True, "rows": 3, "columns": 6, "thumbs": 3})
    svg = subprocess.run(km + ["draw", "-", "--ortho-layout", ortho], input=parsed,
                         check=True, capture_output=True).stdout
    (ROOT / "keyboard/layers.svg").write_bytes(svg)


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
