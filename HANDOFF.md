# Handoff — start here

Last session: 2026-11-25 (second session, run in `~/sources/dotfiles`).

## Done and checked
- Ryan approved `docs/design.md` and the handoff plan as a whole ("everything approved").
- Board verified from `github.com/beekeeb/zmk-keyboard-toucan` (commit 7154e01): **ZMK** v0.3,
  42 keys, 3x6 + 3 thumbs, ZMK Studio enabled, trackpad scrolls while layer 1 or 2 is held.
- `karabiner/build.py` now also generates `keyboard/toucan.keymap` (6 layers) and
  `keyboard/layers.svg`. keymap-drawer parses the keymap; the picture shows command names.
- `install.sh personal --prune` was run on this Mac: live `settings.json` is a symlink to the repo,
  extensions equal `shared.txt` + `personal.txt` (vscode-neovim and 15 others removed, ruff added).
  Rollback: `vscode/snapshot-2026-11-25/` and `settings.json.bak-dotfiles-*` beside the live file.

## Not verified
- **The firmware has never been built.** `keyboard/west.yml` + `.github/workflows/toucan.yml` are
  written from ZMK's reusable workflow but only run once the repo is on GitHub. Expect to fix the
  first run. Behaviour names (`&sl`, `&sk`, `&lt` flavor) are from memory of the ZMK docs.
- Nothing has been typed on the Toucan or through Karabiner. Key choices are untested by hand.
- "Toucan2": the public repo does not mention a v2. If the order page names another firmware repo,
  repoint `keyboard/west.yml`.
- `projectManager.git.baseFolders` accepting `~`: still unconfirmed.

## Only Ryan can do
1. VS Code: turn Settings Sync off (Command Palette > "Settings Sync: Turn Off"), then delete the
   "Dev Ops" and "React" profiles (gear > Profiles). No CLI exists for either.
2. Karabiner is installed but has never been opened (no `karabiner.json`). Open it, approve the
   driver + Input Monitoring, Complex Modifications > Add predefined rule > "Sticky layers".
   Test: caps lock then `s` saves; the label appears; right cmd then `p` opens a file in VS Code.
3. GitHub: private repo with the work account invited, or public? Which account? (`gh` is not
   installed here.) Pushing is what triggers the firmware build.
4. Where does it hurt, and in which movement? Still unanswered; decides the shift key (design doc,
   "Decided while building").
5. Which extensions does work need? `vscode/extensions/work.txt` does not exist; `install.sh work`
   installs the shared list only until it does.

## Next steps, in order
1. After answer 3: create the repo, push, fix the Actions build until it produces three `.uf2`
   files (left, right, settings_reset).
2. Flash both halves. Feel-test the list in `docs/design.md`; change tables in
   `karabiner/build.py`, rerun, push.
3. Work Mac: `git get <url>`, `./install.sh work`.
4. Optional: `git adopt` the other repos one at a time (`opal` has linked worktrees: prune the
   stale `/private/tmp` ones first, run `git worktree repair` after).
