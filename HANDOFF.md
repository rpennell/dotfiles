# Handoff — start here

Last session: 2026-11-25 (run from the `opal` repo; start the next one in `~/sources/dotfiles`).

## Done
- Repo created: work tree `~/sources/dotfiles`, git data `~/repos/dotfiles.git`. Local only, no remote.
- Live VS Code config copied to `vscode/snapshot-2026-11-25/` (settings, keybindings, extension list).
- `git/config` written, tested (`git get`, `git adopt`), and included from `~/.gitconfig`.
- `agents/global.md` symlinked to `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` (neither existed).
- `docs/design.md` written as a proposal. `vscode/settings.json` + extension lists drafted.

## Karabiner prototype (2026-11-25, untested)
- `karabiner/build.py` generates `karabiner/layers.json` (linked into
  `~/.config/karabiner/assets/complex_modifications/`) and `vscode/keybindings.json`.
- **Live `keybindings.json` is now a symlink to the repo file** (26 bindings: 4 kept + 22 CODE keys).
- Ryan still has to: `brew install --cask karabiner-elements`, approve the driver + Input
  Monitoring, then Complex Modifications > Add predefined rule > enable "Sticky layers".
- Never run on real hardware. First things to check: the on-screen label appears
  (`set_notification_message`), an unmapped key cancels the layer, right_command/right_option still
  work when held. Then get Ryan's verdict on key choices before porting to ZMK.

## NOT done (nothing live was changed except the two bullets above)
- VS Code is untouched: old settings, Neovim extension and old profiles are all still active.
- No Toucan keymap file, no install script. VS Code settings/extensions/profiles not reset.
- No GitHub repo. No existing repo migrated to `~/repos`.

## Ask Ryan first (unanswered)
0. **Did the Karabiner test work** (caps lock then `s` saves; label appears)? Is the Toucan2 **ZMK or QMK**?
   He wrote "z/qmk"; the keymap format depends on it.
1. **Where does it hurt, and in which movement?** Asked twice, not answered. Decides thumb vs edge
   layer keys and whether sticky modifiers are enough.
2. **Approve `docs/design.md`** — especially the items marked *(my call)*: SYM layer, sticky edge
   keys, no home-row mods, plain `cmd` thumb key on BASE.
3. **Git split:** is "work tree in `~/sources`, `.git` data in `~/repos`" what he meant? The other
   reading is bare repos in `~/repos` with `git worktree` checkouts in `~/sources`.
4. **GitHub:** private repo on his personal account with the work account invited, or public?
   Which account name is the work one?
5. **Work profile:** which extensions and languages does work need? `vscode/extensions/work.txt`
   does not exist yet.
6. Python formatter: ruff or black? (Currently configured to one that is not installed.)

## Verify before writing the keymap
- "Toucan2": the public Beekeeb repo (`github.com/beekeeb/zmk-keyboard-toucan`) is ZMK, 42 keys,
  trackpad + display. It does not mention a v2. Confirm the exact board and firmware repo from the
  order page, then read its default `.keymap` for the real key count per thumb cluster and which
  half has the trackpad. The sketch in the design doc assumes 3x6+3.
- ZMK behaviours planned: `&sl` (sticky layer), `&sk` (sticky mod), `&mo` on thumbs. Check names
  against current ZMK docs.
- `keymap-drawer` for the printable layer picture: confirm it parses this board's layout.
- `projectManager.git.baseFolders` accepting `~`: confirm in the extension's README.

## Next steps, in order
1. Get answers 0-3. Fix whatever the Karabiner test shows. Update `docs/design.md`.
2. Fork the board's ZMK config into `keyboard/` (or as a submodule); write the six layers.
3. DONE via `karabiner/build.py` (22 CODE keys). Was: write `vscode/keybindings.json` for the CODE layer: one `ctrl+alt+cmd+<key>` per command, about
   20 commands to start (file switch, terminal, sidebar, go to definition, rename, problems, git).
4. Write `install.sh`: symlink settings + keybindings into the Default profile, create Personal and
   Work profiles inheriting them, install extensions per list. Idempotent, backs up first.
5. Run it on this Mac (this is the VS Code reset: confirm with Ryan right before; turn Settings
   Sync off; uninstall vscode-neovim; delete "Dev Ops" and "React" profiles).
6. Generate the layer SVG; commit.
7. Create the GitHub repo and push (needs answer 4). Clone on the work Mac with `git get`.
8. Optional: `git adopt` the other repos one at a time
   (`opal` has linked worktrees: run `git worktree repair` after, and prune the stale `/private/tmp` ones first).
