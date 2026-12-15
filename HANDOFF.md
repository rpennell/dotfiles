# Handoff — start here

## Shift + LAYERS map toggle — 2026-12-14, LEFT flashed

- The menu-bar app registers unmodified **F18** (not F15) to show/hide its keymap.
- Hold either Shift thumb, then press either LAYERS corner: send F18 with Shift masked.
  This does not select a layer. Plain LAYERS still holds the picker on every layer.
- To transpose a layer selection, press LAYERS first, then Shift + the selector.
- Uses the existing ZMK mod-morph behavior; no new timers or Mac app changes.
- Commit `220eac8`, successful Actions run `49476976256`; four tests pass. All layer IDs
  and all non-corner bindings are unchanged.
- LEFT application (360704 bytes) uploaded over Bluetooth; bootloader validated and activated
  it at 22:21 PST. macOS then reported Toucan connected. Right image is byte-identical to the
  previously flashed firmware and was not reflashed. No pairing/settings reset.
- Upload log: `/tmp/toucan-map-49476976256/upload-left.log`. Physical shortcut operation
  and Studio overrides have not been read back.
- Ryan clarified: the no-timers restriction applies to production code, not agent workflow tools.

## BASE2 / BASE3 — 2026-12-11, LEFT flashed over Bluetooth

- LAYERS and its latched/mirrored variants now select BASE2 on bottom-row index
  (below BASE) and BASE3 on bottom-row middle (below NAV), reflected on both halves.
- Both are copies of current BASE: QWERTY top row, ASDF home row, same bottom row,
  edge controls and thumbs. Bottom rows were left unchanged pending further instructions.
- Shift + selection flips transpose, matching the existing picker. Mirrors are generated.
- Typing layers and their mirrors are ordered below SYM/MAC and the picker layers so those
  overlays remain usable. Numeric layer IDs changed. Post-flash active-keymap/Studio override
  readback and physical key behavior have not been verified.
- Generator and all three tests pass. Commit `52f131a` was pushed on
  `agents/k-make-base2-and-base3-with-the-switch`; Actions run `48740849455` succeeded.
- The left application contains BASE2/BASE3 and their mirrored labels (360704 bytes).
  The right application is byte-identical to last flashed run `48492055147`; no right update needed.
- Firmware and Bluetooth application ZIPs were downloaded under `/tmp/toucan-base23-48740849455/`.
- LEFT uploaded at 00:10 PST: 360704 application bytes; bootloader accepted upload,
  validated it, and activated/reset successfully. macOS then reported Toucan connected by Bluetooth.
  Log: `/tmp/toucan-base23-48740849455/upload-left.log`.
- Installed left build: `48740849455` (`52f131a`); right remains `48492055147` (`bc0227c`).
  Pairing/settings were not reset. Work is isolated from the original checkout.
- Bluetooth update entry: hold a LAYERS corner, tap the top innermost INPUT key, release,
  then tap the target half's top-row key second from the outside.

Last session: 2026-11-30, LAYERS / SYM-thumb layout (branch `toucan-flash-keys`).

## QWERTY BASE — 2026-12-02 (branch `toucan-flash-keys`)

- Ryan: "you didn't flash" (the LAYERS / SYM-thumb layout below, build `46598714767`, never reached
  the board; the waiting flash script timed out) and "switch base to match qwerty on everything
  except thumbs and outer columns".
- BASE right hand is now `y u i o p` / `h j k l ;` / `n m , . /`. Thumbs and edge columns unchanged.
- Enter (Ryan): replaces Tab on the left edge, home row, and is also SYM + Space.
  Tab is now only Caps then Space on BASE (my reading; he did not name a new Tab key).
- Build `47033685507` (commit "Put Enter on the Toucan left edge") is the one to flash. Left half
  only: the right UF2 is byte-identical to the one on the board.
- **LEFT flashed 2026-12-02** with that build (699904-byte UF2). Entered bootloader with the old
  firmware's keys: hold top-left corner + the key below it, tap S. Drive unmounted, left came back
  on USB as Toucan. Backup `/tmp/toucan-left-before-enter-edge-flash.uf2`. Typing NOT verified;
  saved Studio overrides could still hide the compiled map.
- Flash keys in the NEW firmware: hold an outer thumb (LAYERS), tap top innermost key (INPUT),
  release; then top row, 4th key from the left edge of the left half = Flash LEFT.
- `/tmp/toucan_flash_left*.sh` wrongly aborts when the right half's USB entry has no product name.
- Ryan asked whether flashing over Bluetooth works: not with this firmware (UF2 over USB only).
- **Next flash cycle, committed locally, NOT pushed or built** (Ryan: "will upload with next flash
  cycle"): LAYERS gets a Stay key beside BASE (`&tog STAY`, both halves). STAY / STAY_M are copies
  of LAYERS / LAYERS_M, needed because releasing the thumb's `&mo` always turns LAYERS off.
  INPUT is now a select (`&to INPUT`; mirrored: `&select_m_input`), not a toggle.
  He said "a few more mods", so more may follow before the push.

- Layer in the Mac menu bar (Ryan asked, 2026-12-02): ZMK has nothing built in and no ready-made
  tool was found. Split out to `~/sources/zmk-layer-menubar` (local repo, `HANDOFF.md` there).
  The board has no visible LED (Ryan), and its screen has no backlight.

## LAYERS / SYM-thumb layout — 2026-11-30

Ryan reviewed this layout over one session and said "can you flash for now and update docs".
The layout is described in `docs/design.md` ("Current layout"). Summary of what changed since
`09ac819`:

- Names (Ryan, 2026-11-30): the layer picker is **LAYERS**; Bluetooth/USB/flash is **INPUT**.
  SVG order: INPUT, LAYERS, BASE, SYM, NAV, MAC, APP, CODE.
- **LAYERS is the only control key** (Ryan): hold either outer thumb, on every layer. No INPUT key
  anywhere, and the thumb has no tap action. Pointer home = BASE, middle = NAV (my pick, SYM left
  the picker), ring = APP, pinky = MAC (my pick), pointer top = CODE; reflected on the right.
  Middle thumbs toggle transpose.
- INPUT = LAYERS + a top innermost key (my pick) latches it; leave through LAYERS, or the same
  press again. Runs outward from the pointer finger: home = devices 1-5 (5 is the edge key);
  top = Flash, Flash, Studio unlock; bottom = Clear bond, USB, Bluetooth. Flash LEFT is the left
  key of the pair on both halves.
- Rule (Ryan): LAYERS and INPUT are mirrors and are never transposed.
- **SYM is the board's "shift"** (Ryan): right inner thumb, `&sl SYM` (hold, or tap for one
  symbol). It is not in the LAYERS picker. Capitals: sticky Shift ("Caps") in the top-right corner.
  Caps then Backspace = Delete; Caps then `,` `.` = `<` `>`; BASE Caps then Space = Tab.
- Thumbs, every normal layer: LAYERS | Space | Right-click || SYM | Backspace | LAYERS.
- Corners and edge column, every layer except SYM, not transposed: Esc and Caps on top;
  left = Tab, sticky Cmd; right = Up, Down.
- BASE right hand: Backspace beside O, Enter beside L, then `n m p , .`.
- SYM: `= _ { } \` / `' " ( ) backtick` / `; : [ ] &` on the left; `+ / *` on the right inner
  column, `- 0 .` on the index column, digits on middle/ring/pinky (Ryan). Corners `?` `!`,
  left edge `#` `|`, right edge Left / Right. `@ $ % ^ ~` need Caps then SYM + 2 4 5 6 backtick.
- Not compiled. New since the flashed build: `&sl`, `&sk`, more mod-morphs, `&tog INPUT`.

## Latest BASE swap — flashed 2026-11-30

- Backspace beside O (right row 1 col 5), Delete beside L (right row 2 col 5).
- Tab beside P (right row 3 col 4), Enter beside Tab (right row 3 col 5).
- Outer-thumb Enter and Shift-masking unchanged; mirrored BASE synchronized.
- User explicitly said “flash it” for these swaps. Commit `09ac819`, build `46499218860`.
- Only the left central needs reflashing for this keymap-only change; right firmware unchanged.
- Build `46499218860` passed; artifacts downloaded to `/tmp/toucan-firmware-46499218860/firmware/`.
- Left USB bootloader identity confirmed (B0EBF508CE080203). Backed up current firmware to
  `/tmp/toucan-left-before-base-swap.uf2`; copied 703488-byte left UF2 from run `46499218860`.
- Bootloader disconnected; same serial returned as Toucan. Studio RPC responds, locked.
- Latest BASE swap is flashed. Active-keymap readback and physical typing are not yet verified;
  saved Studio overrides have not been ruled out. Right firmware unchanged.
- Current left serial port `/dev/cu.usbmodem101`; `/tmp/toucan_rpc.py` matches it.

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
