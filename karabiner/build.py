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
ALL_ZMK_LAYERS = (ZMK_LAYERS + ["MIRROR"] + [n + "_M" for n in ZMK_LAYERS[1:]]
                  + ["INPUT", "STAY", "STAY_M", "LAYERS", "LAYERS_M", "SWITCH", "DESK", "WIN"])
# LAYERS (hold either top corner, on every layer; Ryan, 2026-12-02) is the only control key. INPUT
# is reached from it: LAYERS + a top innermost key selects INPUT; leave through LAYERS again. Both are
# mirrors of themselves and are NEVER transposed (Ryan, 2026-11-30).
# Positions are for the left half; the right half is the reflection.
# STAY is LAYERS latched (Ryan, 2026-12-02): the key beside BASE selects it, so the picker stays up
# with no corner held. It is a copy of LAYERS because releasing the corner always turns LAYERS off.
# INPUT is selected like any other layer, not toggled; leave it through LAYERS.
STAY_KEY = 17  # inner column, beside BASE
# LAYERS: (position, layer). Shift + a pick flips transpose; a plain pick keeps it (Ryan, 2026-12-02).
LAYER_KEYS = [(16, "BASE"), (15, "NAV"), (14, "APP"), (13, "MAC"),
              (4, "CODE")]  # pointer home outward; CODE above BASE. SYM is the thumb, not a pick.
# INPUT starts on the pointer finger and runs outward.
INPUT_KEYS = {4: "&flash_target 1", 3: "&flash_target 0", 2: "&studio_unlock", 1: "&ota_reset",
              16: "&bt BT_SEL 0", 15: "&bt BT_SEL 1", 14: "&bt BT_SEL 2", 13: "&bt BT_SEL 3",
              12: "&bt BT_SEL 4", 28: "&bt BT_CLR", 27: "&out OUT_USB", 26: "&out OUT_BLE"}
# The one exception to the reflection: on both halves the Flash LEFT key is left of Flash RIGHT.
INPUT_RIGHT = {7: "&flash_target 0", 8: "&flash_target 1"}
LT = "&mo LAYERS"  # both top corners, every layer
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
# Thumbs: both outer (tucked) sticky Shift, on every layer; middle (resting, assumed) Space left,
# Backspace right; inner left-click left, SYM right. SYM is the "shift" of this board (Ryan,
# 2026-11-30): hold it, or tap it for one symbol. Real Shift is on the other hand's thumb, so
# Shift then SYM + key gives the shifted symbols (Shift then Backspace = Delete; then , . = < >).
# Corners: LAYERS (hold). Edge column (Ryan, 2026-12-02): Up / Down on the left (Left / Right with
# Shift on BASE and SYM); Enter (Esc with Shift, the only Esc) and sticky Cmd on the right.
# BASE is plain QWERTY inside the edge columns. Enter is also SYM + Space. Tab is Shift then Space.
HAND = {
    "BASE": """
        &sl MAC    &kp Q  &kp W  &kp E  &kp R  &kp T      &kp Y  &kp U  &kp I      &kp O    &kp P     &sl CODE
        &sl APP    &kp A  &kp S  &kp D  &kp F  &kp G      &kp H  &kp J  &kp K      &kp L    &dqt_sqt  &kp SQT
        &kp LSHFT  &kp Z  &kp X  &kp C  &kp V  &kp B      &kp N  &kp M  &comma_semi  &dot_qmark  &kp MINUS  &kp TAB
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
    # SYM (Ryan, 2026-12-02): left = programmer symbols, right = math and boolean logic, and Shift
    # gives each key a partner. His, right half: digits on index/middle/ring and only with Shift;
    # plain 8 4 5 6 = Up Left Down Right; inner column + / -, 0, * / /; pinky ^ , . with Shift < = >.
    # His, left half: [ ] on top with Shift { }. Every other key and pair is my pick, most used on
    # the home row and ring/middle, rarest on the inner column.
    # Corners, edges and thumbs are placeholders set in draft_layers().
    # Third pass (Ryan): ( ) with Shift < >; ring home ; with Shift :; pinky home " with Shift ';
    # the 0 key is ! plain. The plain ' on ring bottom is my pick.
    # Free from the host, no morph: Shift + [ ] = { }, ; = :, ` = ~, \ = |, ' = ", - = _.
    "SYM": """
        &none  &kp HASH  &kp UNDER    &kp LBKT   &kp RBKT     &kp BSLH       &plus_minus  &amp_7   &up_8    &pipe_9   &caret_lt  &none
        &none  &dqt_sqt  &kp SEMI     &lpar_lt   &rpar_gt     &kp GRAVE      &excl_zero   &left_4  &down_5  &right_6  &comma_eq  &none
        &none  &kp DLLR  &kp SQT      &kp MINUS  &qmark_excl  &kp AT         &star_slash  &excl_1  &eq_2    &pct_3    &dot_gt    &none
                                       &none  &none  &none      &none  &none  &none
    """,

}
# SYM keys with a Shift partner: node -> (key, key with Shift, the two labels).
PUNCT_PAIRS = {"comma_semi": ("COMMA", "SEMI", ",", ";"), "dot_qmark": ("DOT", "QMARK", ".", "?"),
             "plus_minus": ("PLUS", "MINUS", "+", "-"), "excl_zero": ("EXCL", "N0", "!", "0"),
             "star_slash": ("STAR", "FSLH", "*", "/"),
             "amp_7": ("AMPS", "N7", "&", "7"), "up_8": ("UP", "N8", "Up", "8"), "pipe_9": ("PIPE", "N9", "|", "9"),
             "left_4": ("LEFT", "N4", "Left", "4"), "down_5": ("DOWN", "N5", "Down", "5"),
             "right_6": ("RIGHT", "N6", "Right", "6"),
             "excl_1": ("EXCL", "N1", "!", "1"), "eq_2": ("EQUAL", "N2", "=", "2"), "pct_3": ("PRCNT", "N3", "%", "3"),
             "caret_lt": ("CARET", "LT", "^", "<"), "comma_eq": ("COMMA", "EQUAL", ",", "="),
             "dot_gt": ("DOT", "GT", ".", ">"),
             "dqt_sqt": ("DQT", "SQT", '"', "'"),
             "lpar_lt": ("LPAR", "LT", "(", "<"), "rpar_gt": ("RPAR", "GT", ")", ">"), "qmark_excl": ("QMARK", "EXCL", "?", "!")}
ZMK_HEAD = """\
// GENERATED by karabiner/build.py. Edit the tables there and rerun; do not edit this file.
// Changes made in ZMK Studio live on the keyboard only and hide this file until "Restore stock".
#include <behaviors.dtsi>
#include <dt-bindings/zmk/keys.h>
#include <dt-bindings/zmk/bt.h>
#include <dt-bindings/zmk/pointing.h>
#include <dt-bindings/zmk/outputs.h>

DEFINES

/ {
    precision_pointer: precision_pointer {
        compatible = "toucan,precision-pointer";
        #input-processor-cells = <0>;
    };
};

// Same cursor, scroll, zoom and swipe gestures on every layer. Do not replace the active layer
// while touching the trackpad, or turn cursor motion into scrolling on SYM/NAV.
&trackpad_listener {
    input-processors = <&precision_pointer>, <&zip_scroll_scaler 1 20>,
                       <&zip_zoom_mapper>, <&swipe_button_mapper>;
    /delete-node/ scroller;
};

// Sticky SYM thumb: tap, one symbol, back. Disarms after 2 s. Hold it for a run of digits.
&sl { release-after-ms = <2000>; ignore-modifiers; };

/ {
  behaviors {
    space_tab: space_tab {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp SPACE>, <&kp TAB>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
    bspc_del: bspc_del {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp BSPC>, <&kp DEL>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
    up_left: up_left {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp UP>, <&kp LEFT>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
    down_right: down_right {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp DOWN>, <&kp RIGHT>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
    ret_esc: ret_esc {
      compatible = "zmk,behavior-mod-morph";
      #binding-cells = <0>;
      bindings = <&kp RET>, <&kp ESC>;
      mods = <(MOD_LSFT|MOD_RSFT)>;
    };
    app_begin: app_begin {
      compatible = "zmk,behavior-macro";
      #binding-cells = <0>;
      bindings = <&macro_press &kp LGUI>, <&macro_tap &kp TAB &tog SWITCH>;
    };
    app_done: app_done {
      compatible = "zmk,behavior-macro";
      #binding-cells = <0>;
      bindings = <&macro_release &kp LGUI>, <&macro_tap &tog SWITCH>;
    };
MIRROR_SELECTORS
    // Reset on the half that received the keypress; 0xA8 requests Adafruit BLE DFU.
    ota_reset: otadfu {
      compatible = "zmk,behavior-reset";
      #binding-cells = <0>;
      type = <0xA8>;
      display-name = "Bluetooth DFU";
    };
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


def pin_edges(name, keys):
    """Edge columns: same physical keys on every typing layer, never transposed."""
    keys[12], keys[24] = ("&up_left", "&down_right") if name in ("BASE", "SYM") else ("&kp UP", "&kp DOWN")
    keys[23] = "&ret_esc"
    keys[35] = "&tog MAC" if name in ("BASE", "SYM", "MAC") else "&sk LGUI"
    return keys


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
        # Same thumbs on every layer; tapping sticky SYM from MIRROR lands on SYM_M by itself.
        keys[37:41] = [{"BASE": "&space_tab", "SYM": "&kp RET"}.get(name, "&kp SPACE"), "&mkp LCLK",
                       "&to BASE" if name == "SYM" else "&sl SYM", "&bspc_del"]
        if name == "MAC":
            for anchor, binding in {
                "h": "&kp LG(SPACE)", "j": "&tog DESK", "k": "&app_begin",
                "l": "&tog WIN", "semicolon": "&kp LC(UP)",  # BASE quote position
                "u": "&kp LC(RIGHT)", "i": "&kp LG(TAB)", "o": "&kp LG(GRAVE)",
            }.items():
                keys[anchors.index(anchor)] = binding
        layers[name] = pin_edges(name, keys)
    for name in ZMK_LAYERS:
        # The edge column stays put when the rest is transposed.
        keys = mirror_keys(layers[name])
        if name == "SYM":
            keys[38] = "&to MIRROR"  # leave SYM without clearing transpose
        layers["MIRROR" if name == "BASE" else name + "_M"] = pin_edges(name, keys)
    def both(keys, pos, binding):
        keys[pos] = keys[(pos // 12) * 12 + 11 - pos % 12] = binding

    # LAYERS and its mirrored twin look the same; the twin's selectors keep transpose on.
    for name, m in (("LAYERS", ""), ("LAYERS_M", "m_"), ("STAY", ""), ("STAY_M", "m_")):
        keys = ["&none"] * 42
        for pos, layer in LAYER_KEYS:
            both(keys, pos, f"&pick_{m}{layer.lower()}")
        keys[5] = keys[6] = "&select_m_input" if m else "&to INPUT"
        both(keys, STAY_KEY, "&select_m_stay" if m else "&to STAY")
        layers[name] = keys
    layers["INPUT"] = ["&none"] * 42
    for pos, binding in INPUT_KEYS.items():
        both(layers["INPUT"], pos, binding)
    for pos, binding in INPUT_RIGHT.items():
        layers["INPUT"][pos] = binding
    for keys in layers.values():  # every layer: LAYERS on both top corners, Shift on both outer thumbs
        keys[0] = keys[11] = LT
        keys[36] = "&kp LSHFT"
        keys[41] = "&kp RSHFT"
    # Thumb directions stay physical, even when the letter keys are mirrored.
    for name in ("MAC", "MAC_M"):
        layers[name][37], layers[name][40] = "&kp LEFT", "&kp RIGHT"

    # Capture other keys while switching, especially while firmware holds Command.
    for name, key, finish, left, right in (
        ("SWITCH", "k", "&app_done", "&kp LEFT", "&kp RIGHT"),
        ("WIN", "l", "&tog WIN", "&kp LG(LS(GRAVE))", "&kp LG(GRAVE)"),
        ("DESK", "j", "&tog DESK", "&kp LC(LEFT)", "&kp LC(RIGHT)"),
    ):
        keys = ["&none"] * 42
        both(keys, anchors.index(key), finish)
        keys[37], keys[40] = left, right
        keys[36], keys[41] = "&kp LSHFT", "&kp RSHFT"
        layers[name] = keys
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
        if name in ("STAY", "STAY_M", "LAYERS", "LAYERS_M"):
            label = "LAYER"
        else:
            label = "BASE mirrored" if name == "MIRROR" else name.replace("_M", " mirrored")
        out += (f'    {name.lower()} {{\n      display-name = "{label}";\n      bindings = <\n'
                f"{body}\n      >;\n    }};\n\n")
    defines = "\n".join(f"#define {n} {i}" for i, n in enumerate(ALL_ZMK_LAYERS))
    selectors = ""
    for name in ZMK_LAYERS + ["INPUT", "STAY"]:
        binding = "&to MIRROR" + (">, <&tog " + name if name != "BASE" else "")
        selectors += (f'    select_m_{name.lower()}: select_m_{name.lower()} {{\n'
                      '      compatible = "zmk,behavior-macro";\n      #binding-cells = <0>;\n'
                      f'      bindings = <{binding}>;\n      wait-ms = <0>;\n      tap-ms = <0>;\n    }};\n')
    conditions = ""
    for name in ZMK_LAYERS[1:] + ["STAY", "LAYERS"]:
        conditions += (f"    mirror_{name.lower()} {{ if-layers = <MIRROR {name}>; "
                       f"then-layer = <{name}_M>; }};\n")
    morphs = [(node, f"&kp {k}", f"&kp {shifted}") for node, (k, shifted, *_) in PUNCT_PAIRS.items()]
    for _, layer in LAYER_KEYS:
        to, to_m = f"&to {layer}", f"&select_m_{layer.lower()}"
        morphs += [(f"pick_{layer.lower()}", to, to_m), (f"pick_m_{layer.lower()}", to_m, to)]
    input_behaviors = ""
    for node, plain, shifted in morphs:
        input_behaviors += (f'    {node}: {node} {{\n'
                            '      compatible = "zmk,behavior-mod-morph";\n      #binding-cells = <0>;\n'
                            f'      bindings = <{plain}>, <{shifted}>;\n'
                            '      mods = <(MOD_LSFT|MOD_RSFT)>;\n    };\n')
    return (ZMK_HEAD.replace("DEFINES", defines).replace("LAYERS\n", out)
            .replace("MIRROR_SELECTORS", selectors).replace("MIRROR_CONDITIONS", conditions)
            .replace("INPUT_BEHAVIORS", input_behaviors))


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
    labels["&to INPUT"] = labels["&select_m_input"] = {"t": "INPUT", "h": "select"}
    labels["&to MIRROR"] = {"t": "BASE", "h": "select"}
    labels["&to STAY"] = labels["&select_m_stay"] = {"t": "LAYER", "h": "select"}
    labels["&app_begin"] = "Apps"
    labels["&app_done"] = "Choose app"
    labels["&tog DESK"] = "Desktops"
    labels["&tog WIN"] = "Windows"
    labels["&kp LG(LS(GRAVE))"] = "Prev window"
    labels[LT] = {"t": "LAYER", "h": "hold"}
    labels["&up_left"] = {"t": "Up", "s": "Left"}
    labels["&down_right"] = {"t": "Down", "s": "Right"}
    labels["&ret_esc"] = {"t": "Enter", "s": "Esc"}
    for node, (_, _, plain, shifted) in PUNCT_PAIRS.items():
        labels["&" + node] = {"t": plain, "s": shifted}
    labels["&kp GRAVE"] = {"t": "`", "s": "~"}
    labels["&kp BSLH"] = {"t": "\\", "s": "|"}
    labels["&kp LBKT"], labels["&kp RBKT"] = {"t": "[", "s": "{"}, {"t": "]", "s": "}"}
    labels["&kp MINUS"], labels["&kp SQT"] = {"t": "-", "s": "_"}, {"t": "'", "s": '"'}
    labels["&kp SEMI"] = {"t": ";", "s": ":"}
    labels["&trans"] = ""
    labels["&space_tab"] = {"t": "Space", "s": "Tab"}
    labels["&kp SPACE"] = "Space"
    labels["&kp LSHFT"] = {"t": "Shift", "h": "hold"}
    labels["&tog MIRROR"] = {"t": "Transpose", "h": "toggle"}
    labels["&kp BSPC"] = "Backspace"
    labels["&kp RET"] = "Enter"
    labels["&sl SYM"] = {"t": "SYM", "h": "tap or hold"}
    labels["&kp RSHFT"] = labels["&kp LSHFT"]
    labels["&tog MAC"] = {"t": "MAC", "h": "toggle"}
    for key, label in (("TAB", "Tab"), ("RET", "Enter"), ("BSPC", "Backspace"), ("DEL", "Delete")):
        labels["&base_" + key.lower()] = label
    labels["&bspc_del"] = {"t": "Backspace", "s": "Delete"}
    labels["&none"] = "—"
    labels["&out OUT_USB"] = "USB"
    labels["&out OUT_BLE"] = "Bluetooth"
    labels["&bt BT_CLR"] = {"t": "Clear bond", "h": "pair anew"}
    for i in range(5): labels[f"&bt BT_SEL {i}"] = f"Device {i + 1}"
    for name in ZMK_LAYERS:
        labels["&to " + name] = {"t": name, "h": "select"}
        labels["&select_m_" + name.lower()] = {"t": name, "h": "select"}
    labels["&ota_reset"] = "BLE Flash half"
    labels["&flash_target 1"] = "Flash RIGHT"
    labels["&flash_target 0"] = "Flash LEFT"
    for _, layer in LAYER_KEYS:
        labels[f"&pick_{layer.lower()}"] = labels[f"&pick_m_{layer.lower()}"] = {"t": layer, "s": "transpose"}
    cfg = ROOT / "keyboard/keymap_drawer.yaml"
    cfg.write_text(json.dumps({"parse_config": {"raw_binding_map": labels}}, indent=1) + "\n")
    if not shutil.which("uvx"):
        return print("skipped keyboard/layers.svg: uvx not found (https://docs.astral.sh/uv/)")
    km = ["uvx", "--from", "keymap-drawer", "keymap", "-c", str(cfg)]
    parsed = subprocess.run(km + ["parse", "-z", str(ROOT / "keyboard/toucan.keymap")],
                            check=True, capture_output=True).stdout
    ortho = json.dumps({"split": True, "rows": 3, "columns": 6, "thumbs": 3})
    visible = ["INPUT", "LAYER", "BASE", "SYM", "NAV", "MAC", "SWITCH", "DESK", "WIN", "APP", "CODE"]
    # Reorder only the drawing data, never the firmware's numeric layer IDs. Use the YAML
    # dependency already supplied by keymap-drawer rather than require a system installation.
    parsed = subprocess.run(
        ["uvx", "--from", "keymap-drawer", "python", "-c",
         "import sys,json,yaml; d=yaml.safe_load(sys.stdin); "
         "d['layers']={k:d['layers'][k] for k in json.loads(sys.argv[1])}; print(json.dumps(d))",
         json.dumps(visible)], input=parsed, check=True, capture_output=True).stdout
    svg = subprocess.run(km + ["draw", "-", "--ortho-layout", ortho, "-s", *visible], input=parsed,
                         check=True, capture_output=True).stdout
    (ROOT / "keyboard/layers.svg").write_bytes(svg)
    for filename, names in (("base-input.svg", ["INPUT", "LAYER", "BASE"]),
                            ("sym.svg", ["SYM"]), ("input.svg", ["INPUT", "LAYER"])):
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
