#!/usr/bin/env python3
"""Layer tables -> karabiner/layers.json + vscode/keybindings.json.  Run: python3 karabiner/build.py

Prototype of the Toucan layers on a built-in Mac keyboard. Layers are sticky: tap the trigger,
press ONE key, back to normal. Any key not in the layer cancels it (and is swallowed).
Key names are Karabiner's; VS_KEY translates the few that VS Code spells differently.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
C, O, S, K = "left_command", "left_option", "left_shift", "left_control"
CODE_MODS = [K, O, C]  # reserved chord: nothing in macOS or VS Code uses ctrl+alt+cmd+letter

# layer -> (trigger key, {key: (label, key_to_send, modifiers)})
MAC = ("right_option", {
    "spacebar": ("Spotlight", "spacebar", [C]),
    "tab": ("last app", "tab", [C]),
    "h": ("desktop left", "left_arrow", [K]),
    "l": ("desktop right", "right_arrow", [K]),
    "k": ("Mission Control", "up_arrow", [K]),
    "j": ("app windows", "down_arrow", [K]),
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
    "open_bracket": ("prev tab", "open_bracket", [C, S]),
    "close_bracket": ("next tab", "close_bracket", [C, S]),
})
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
    "i": ("quick fix", "editor.action.quickFix"),
    "slash": ("comment", "editor.action.commentLine"),
    "h": ("prev tab", "workbench.action.previousEditor"),
    "l": ("next tab", "workbench.action.nextEditor"),
    "j": ("next problem", "editor.action.marker.nextInFiles"),
    "k": ("prev problem", "editor.action.marker.prevInFiles"),
    "m": ("problems", "workbench.actions.view.problems"),
    "s": ("split", "workbench.action.splitEditor"),
    "open_bracket": ("back", "workbench.action.navigateBack"),
    "close_bracket": ("forward", "workbench.action.navigateForward"),
}
CODE = ("right_command", {k: (label, k, CODE_MODS) for k, (label, _) in CODE_CMDS.items()})
LAYERS = {"MAC": MAC, "APP": APP, "CODE": CODE}

SHOW = {"spacebar": "space", "comma": ",", "slash": "/", "open_bracket": "[", "close_bracket": "]"}
VS_KEY = {"slash": "/", "open_bracket": "[", "close_bracket": "]"}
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


def main():
    rule = {"description": "Sticky layers: right_option=MAC, caps_lock=APP, right_command=CODE",
            "manipulators": manipulators()}
    out = {"title": "dotfiles layers (Toucan prototype)", "rules": [rule]}
    (ROOT / "karabiner/layers.json").write_text(json.dumps(out, indent=1) + "\n")
    binds = KEPT + [{"key": "ctrl+alt+cmd+" + VS_KEY.get(k, k), "command": cmd}
                    for k, (_, cmd) in CODE_CMDS.items()]
    (ROOT / "vscode/keybindings.json").write_text(json.dumps(binds, indent=4) + "\n")

    # self-check: one binding per CODE key, no clash with kept bindings, no key doubles as a trigger
    chords = [b["key"] for b in binds if not b["command"].startswith("-")]
    assert len(chords) == len(set(chords)), "duplicate chord"
    for name, (trigger, table) in LAYERS.items():
        assert trigger not in table, name
    print(f"ok: {len(rule['manipulators'])} manipulators, {len(binds)} VS Code bindings")


if __name__ == "__main__":
    main()
