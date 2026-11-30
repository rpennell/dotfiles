# Handoff — start here

Last session: 2026-11-29, both halves flashed (branch `toucan-flash-keys`).

## Latest BASE swap — preview only, not flashed

- Backspace beside O (right row 1 col 5), Delete beside L (right row 2 col 5).
- Tab beside P (right row 3 col 4), Enter beside Tab (right row 3 col 5).
- Outer-thumb Enter and Shift-masking unchanged; mirrored BASE synchronized.
- Generator and SVGs updated. Prior flash authorization covered the previous layout only.

## Current flash authorized — in progress

- Ryan said “let’s flash for now” after reviewing the SYM/outer-thumb revision.
- Layout/module commit `c947c36`; first build failed on binding schema. Fixed in `14da0ff`.
- Build `46355647673` succeeded for both halves. UF2s downloaded to
  `/tmp/toucan-firmware-46355647673/firmware/`; both UF2 block structures checked.
  Left 703488 bytes, right 386560 bytes. Do not flash the settings_reset artifact.
- Both halves detected over USB. Left Studio serial is present but locked; requested physical unlock.
- Studio unlock confirmed; map backed up to `/tmp/toucan-before-layout-flash.bin`.
- RIGHT flashed with run `46355647673`, 386560-byte UF2; volume disconnected and
  USB serial A557019F4B879ED4 returned. Right readback not yet checked.
  Backup `/tmp/toucan-right-before-layout-flash.uf2`.
- LEFT flashed with the same run, 703488-byte UF2. Bootloader volume disconnected and
  left Studio USB serial returned. Backup `/tmp/toucan-left-before-layout-flash.uf2`.
- Both flashed, but post-flash Studio readback is waiting on unlock: LEFT top-left INPUT +
  middle-left Shift + middle-row fourth key from left (Studio unlock).
  Studio locks on reboot; last RPC lock state 0. Do not claim active map verified yet.
- Next: back up current Studio keymap, enter right bootloader first, flash right; then left.
  Check for old Studio overrides after left update and restore compiled map if needed.
- USB identities: left serial B0EBF508CE080203 (Studio /dev/cu.usbmodem114201),
  right A557019F4B879ED4. Scratch RPC helper: `/tmp/toucan_rpc_current.py`.
- This authorization supersedes the no-build/no-flash restriction below for this reviewed revision.
- Display redesign and pointer tuning remain pending and are not included in this flash.

## Active work — full layout preview, NOT flashed

- **No reprogramming until Ryan explicitly says go.** No device writes, Studio changes, push or
  firmware build for this revision. Changes are local and uncommitted; preserve user's AGENTS.md edits.
- Generator keeps all 14 normal/mirrored maps synchronized. SVG shows only normal layers, ordered
  BASE, INPUT, INPUT + SHIFT, SYM, NAV, MAC, APP, CODE. Focused views: `keyboard/base-input.svg`, `keyboard/sym.svg`.
  Removed obsolete `keyboard/base-input-mirrored.svg`; do not render mirrors again unless asked.
- Every Shift is held, never sticky (including NAV). BASE Shift+Space = Tab.
- BASE P is below K; Tab beside P (right row 3 col 4), Backspace row 1 col 5,
  Delete row 2 col 5, Enter row 3 col 5. Shift masks those controls; Shift+Space=Tab.
- All layers (including both INPUT orientations): outer column INPUT / held Shift / Space.
  Both outer thumbs = Enter; middle thumbs = right-click; inner thumbs = left-click,
  except INPUT inner thumbs toggle transpose. Mirrors stay synchronized.
- SYM right keypad unchanged: `7 8 9 * /`, `4 5 6 0 .`, `1 2 3 + -`.
  Left inner rows: `! @ { } ~`, single quote / double quote / `(` / `)` / `=`,
  then backslash / backtick / `[` / `]` / `&`. Arithmetic stays on the right.
- INPUT layout and fixed-target Flash were confirmed; see the next section.
- BASE comma, apostrophe, Esc and Command placement still needs review.
- MOU no longer exists in this revision; the trackpad listener keeps cursor/gestures layer-independent.
- Generator and semantic assertions passed; SVGs rendered and visually inspected. Firmware has
  NOT been compiled or hardware-tested. Validate mod-morph/conditional layer behavior before flashing.
- Display request and pointer tuning remain pending. Do not claim the pointer acceleration is fixed.
- Attachment supplied with "where is it?" was an empty read-only snapshot; no attachment edits made.

## Confirmed INPUT revision — generated, NOT flashed

- User confirmed identical reflected INPUT controls on both halves, independent of transpose.
- INPUT plain top row = BASE, SYM, NAV, MAC, APP (outer to inner); CODE is below BASE.
  INPUT+Shift top row = Bluetooth devices 1–5. Shifted former Dev1/2/3 = Flash RIGHT / Flash LEFT /
  Studio unlock; next two = USB / Bluetooth output; bottom outer-adjacent = clear current bond.
- Both INPUT orientations have identical geometry. Their unshifted selection behaviors preserve
  the current transpose state. Maintenance is only reached while Shift is held.
- `keyboard/input.svg` shows INPUT and INPUT + SHIFT. INPUT stays second in full SVG, its shifted
  view third; this view is derived from mod-morph bindings, not an extra firmware layer.
- Added a local Zephyr module (`zephyr/module.yml`, `keyboard/module/`) for fixed-target flashing:
  target 0 invokes left central locally; target 1 routes Bootloader to right peripheral slot 0.
  Event-source half does not decide target. The v0.3 build workflow supports this module layout.
- Host C routing test passes with non-resetting stubs (`keyboard/tests/test_target_bootloader.py`).
  Generator/mapping assertions pass. Full firmware compile and physical verification remain pending.
- BASE old slash = Delete, semicolon = Enter, period = Tab. Shift uppercases letters; BASE
  Tab/Enter/Backspace/Delete mask Shift, retaining earlier Shift+Space=Tab exception.
- The earlier INPUT "pending/proposed" notes above are superseded by this confirmed revision.
  No device changes, push, or firmware build performed. Pointer tuning and display remain pending.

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
