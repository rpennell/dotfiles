# Handoff — start here

Last session: 2026-11-29, both halves flashed (branch `toucan-flash-keys`).

## Flashing completed — 2026-11-29
- macOS reported Toucan connected by Bluetooth and USB. Studio serial RPC works.
- Actions run **46341038537**, commit **74d4d68**, built both halves using our custom keymap.
- **Left flashed:** 685568-byte UF2; readback matched all 342784 application bytes exactly.
- **Right flashed:** 387584-byte UF2; bootloader volume disconnected and the same right-half USB
  identity returned. Right flash readback and post-update typing/trackpad feel-test remain unchecked.
- Studio readback verified BASE/SYM/NAV/MAC/MOU/APP/CODE and both permanent NAV Flash bindings.
- Permanent controls: hold leftmost left thumb (NAV/Esc); tap left Z to flash left, right / to flash
  right. Connect the target half over USB, keep both powered, and flash right first for future updates.
  See `docs/design.md` and the generated `keyboard/layers.svg`.
- No reset button was used. Left entered bootloader with a temporary BASE Tab binding; right did
  so with a temporary BASE J binding after earlier right / and top-right attempts had no effect.
  The reason for those earlier attempts failing was not established. J and top-right CODE were
  restored and read back; no temporary Flash overrides remain. Permanent NAV combinations still
  need a deliberate physical test; their presence in the active keymap is verified.
- Studio unlock in the new layout: hold leftmost left thumb, tap left bottom-left corner (Shift,
  immediately left of Z), release. Z is Flash, not unlock.
- Artifacts: `/tmp/toucan-firmware-46341038537/firmware/`; pre-flash backups:
  `/tmp/toucan-left-before-flash.uf2`, `/tmp/toucan-right-before-flash.uf2` (temporary files).
- Do not download the newest run indiscriminately: run 46338443325 omitted our keymap and built stock.
- No settings reset was flashed; existing pairing was not intentionally cleared.

## Earlier handoff (superseded by progress above)

## Done and checked
- Ryan approved `docs/design.md` and the handoff plan as a whole ("everything approved").
- Board is a **Toucan2**: `github.com/beekeeb/zmk-keyboard-toucan2` (commit 6882c95), ZMK v0.3,
  42 keys, Azoteq trackpad. The first build here used the Toucan1 repo by mistake and was never
  flashed. Docs: docs.beekeeb.com/toucan2-keyboard. Reset button: on the XIAO module beside USB-C.
- `karabiner/build.py` now also generates `keyboard/toucan.keymap` (6 layers) and
  `keyboard/layers.svg`. keymap-drawer parses the keymap; the picture shows command names.
- `install.sh personal --prune` was run on this Mac: live `settings.json` is a symlink to the repo,
  extensions equal `shared.txt` + `personal.txt` (vscode-neovim and 15 others removed, ruff added).
  Rollback: `vscode/snapshot-2026-11-25/` and `settings.json.bak-dotfiles-*` beside the live file.

## Not verified
- The firmware **builds** on GitHub Actions (private repo `rpennell/dotfiles`, three `.uf2` files),
  but it has never been flashed. Behaviour on the board is untested.
- Nothing has been typed on the Toucan or through Karabiner. Key choices are untested by hand.
- `projectManager.git.baseFolders` accepting `~`: still unconfirmed.

## Only Ryan can do
1. VS Code: delete the "Dev Ops" and "React" profiles (gear > Profiles). Settings Sync is off.
2. Test the layers on the laptop: Karabiner menu bar icon > profile **Layers** (approve the driver
   and Input Monitoring if asked). Caps lock then `s` saves; right cmd then `p` opens a file in
   VS Code. Back to a plain Mac: same menu > **Default**. After changing a table:
   `python3 karabiner/build.py && ./install.sh personal`.
3. Decide how the work Mac gets this repo. Work can log in to its GHE only, not github.com.
   A github.com repo cannot be linked to a GHE account. Options: make the GitHub repo public and
   clone it at work over https with no login (read-only there), or push a copy to GHE from home
   if GHE is reachable. Until then it is private on github.com.
4. Decide on Colemak-DH or similar (design doc, "What to unload").

## Next steps, in order
1. Download the build: `gh run download -R rpennell/dotfiles -D ~/Downloads/toucan-firmware`.
2. Flash both halves. Feel-test the list in `docs/design.md`; change tables in
   `karabiner/build.py`, rerun, push.
3. Work Mac: `git get <url>`, `./install.sh work`.
4. Optional: `git adopt` the other repos one at a time (`opal` has linked worktrees: prune the
   stale `/private/tmp` ones first, run `git worktree repair` after).
