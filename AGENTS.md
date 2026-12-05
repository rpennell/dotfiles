# dotfiles — Ryan's keyboard, macOS and VS Code setup

Read `HANDOFF.md` (current state, next steps) and `docs/design.md` (the why) before changing anything.

## Rules
- **Shared with Ryan's work account.** No secrets, no personal data, no homelab hostnames or IPs,
  no absolute `/Users/rpennell` paths in config (use `~`).
- **Main goal is less finger pain.** Reject any binding that needs a pinky hold, a held chord or a
  stretch, even if it is "standard".
- **Scope by layer:** MAC sends only system shortcuts, APP only cross-app standard shortcuts, CODE
  only `ctrl+alt+cmd+<key>`. Do not mix scopes on one layer.
- **Must work with nothing installed on the Mac** beyond VS Code. Karabiner is a test bench for the layers only (Ryan, 2026-11-25); the end state is Toucan firmware.
- Add bindings; do not remove VS Code's defaults (fallback on a plain keyboard).
- Config files here are the source; live copies are symlinks. Never edit under `~/Library`.
- `vscode/settings.json` stays strict JSON (no comments, no trailing commas).
- This repo's `.git` is a file pointing at `~/repos/dotfiles.git`. Intended.
- Ryan has ADHD mode on: answers lead with the next action, numbered steps, short.

## Layout
```
docs/design.md          design + rejected approaches
HANDOFF.md              state, open questions, next steps
agents/global.md        -> ~/.claude/CLAUDE.md, ~/.codex/AGENTS.md
claude/                 settings.json merged into ~/.claude/settings.json; plugins.txt installed by install.sh
git/config              included from ~/.gitconfig (git get / git adopt)
karabiner/build.py      layer tables -> layers.json, vscode/keybindings.json, keyboard/toucan.keymap
                        and keyboard/layers.svg (edit here, rerun; never edit the generated files)
keyboard/               Toucan ZMK config: generated keymap, west.yml, build.yaml, layer picture
.github/workflows/      builds the Toucan firmware on push (needs the repo on GitHub)
install.sh              ./install.sh personal|work [--prune]: links + VS Code extensions
vscode/settings.json    clean baseline, live via symlink
vscode/extensions/      shared / personal / work lists
vscode/snapshot-*/      pre-reset copy of the live config (rollback source)
```
