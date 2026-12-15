# Design: Toucan2 + macOS + VS Code

Status: **approved by Ryan 2026-11-25** ("everything approved"), including the *(my call)* items.
The board is a **Toucan2**: firmware repo `beekeeb/zmk-keyboard-toucan2` (not `…-toucan`, which is
the older trackpad and must not be flashed on it). ZMK, 42 keys, 3x6 + 3 thumbs.
Nothing has been typed on the real board yet; "Decided while building" below lists what to feel-test.

## Shift + LAYERS — 2026-12-14

Hold either Shift thumb, then press either LAYERS corner to toggle the Mac menu-bar
app's keymap overlay. The keyboard sends unmodified F18; the app already handles it.
Plain LAYERS still opens the picker. For a transposed selection, press LAYERS first,
then Shift + the layer selector. No timers or app changes are needed.
Left flashed over Bluetooth from build `49476976256` (`220eac8`) on 2026-12-14;
bootloader validation and reconnection confirmed. Physical shortcut use remains unverified.

## BASE2 / BASE3 preview — 2026-12-10

BASE2 and BASE3 keep BASE's QWERTY top row and ASDF home row. Their bottom rows,
edge controls and thumbs also copy BASE for now (implementation assumption, not a
new bottom-row design). See [BASE previews](../keyboard/base-input.svg).

On LAYERS, bottom-row index selects BASE2 (below BASE); bottom-row middle selects
BASE3 (below NAV). Both halves have reflected selectors, including the latched
picker. Plain selection preserves transpose; Shift + selection flips it.

Both new layers have mirrored versions. All typing layers sit below the symbol,
command and picker layers in ZMK priority order. This changes numeric layer IDs;
saved Studio overrides/external layer-ID mappings need checking before flashing.
This revision built successfully in Actions run `48740849455` (commit `52f131a`);
the left half was uploaded over Bluetooth on 2026-12-11, validated by the bootloader,
and reconnected. Physical keys/Studio overrides have not been read back. The right
application is unchanged.

## Current layout — 2026-11-30 (supersedes everything below where they conflict)

Picture of every layer: [layers.svg](../keyboard/layers.svg), in the order INPUT, LAYERS, BASE,
SYM, NAV, MAC, APP, CODE. Edit the tables in `karabiner/build.py`, never the generated files.

```text
BASE
Esc   q w e r t     y u i o p   Caps
Enter a s d f g     h j k l ;   Up
Cmd   z x c v b     n m , . /   Down
  LAYERS Space RClick   SYM Bksp LAYERS
(plain QWERTY inside the edge columns; Enter replaced Tab on the left edge and is also
 SYM + Space; Tab = Caps then Space. Ryan, 2026-12-02)

SYM (hold the SYM thumb, or tap it for one symbol)
?   =  _  {  }  \     +  -  7 8 9  !
#   '  "  (  )  `     /  0  4 5 6  Left
|   ;  :  [  ]  &     *  .  1 2 3  Right

LAYERS (hold either outer thumb; left half shown, right half is its reflection)
—    —    —    —    CODE  INPUT
—    MAC  APP  NAV  BASE  Stay
     middle thumbs: transpose
     Stay toggles the picker on with no thumb held; pick a layer, or Stay again, to leave

INPUT (LAYERS + top innermost key selects it, like any layer; leave through LAYERS; left half shown)
—      —      Unlock  Flash L  Flash R  —
Dev 5  Dev 4  Dev 3   Dev 2    Dev 1    —
—      —      BT      USB      Clear    —
```

Rules Ryan set on 2026-11-30:

- **LAYERS is the only control key**: both outer thumbs, on every layer, hold only (no tap action).
  There is no INPUT key. BASE is pointer home, CODE pointer top.
- **LAYERS and INPUT are mirrors of themselves and are never transposed.** Transpose reflects the
  other layers; corners and edge columns stay put (SYM reflects completely).
- **INPUT runs outward from the pointer finger.** The one break in its symmetry: on both halves the
  Flash LEFT key is to the left of Flash RIGHT, matching where the halves sit.
- **SYM is this board's "shift".** Symbols outnumber capitals in code, so the thumb gives symbols
  and capitals get a separate Caps key (sticky Shift: tap, then a letter; holding also works).
- No mouse clicks on the thumbs except right-click on the left inner thumb. Ryan barely used them.
- Index column on SYM is `- 0 .`; digits are on middle, ring and pinky.

Consequences worth knowing:

- Real Shift only exists as Caps. Caps then Backspace = Delete; Caps then `,` `.` = `<` `>`;
  Caps then Space = Tab (BASE). `@ $ % ^ ~` are Caps, then SYM + `2 4 5 6` or backtick.
- All four arrows are on the right edge: Up / Down plain, Left / Right with SYM.
- SYM is not in the LAYERS picker; it cannot be latched.
- Still QWERTY, so `t g b / y h n` keep the pointer finger reaching sideways. Biggest lever left.

Open (Ryan: "the interop between base and sym still needs some work"): whether SYM belongs on the
inner or the middle thumb, direct keys for `< >`, a home for apostrophe on BASE, and `!` sitting in
the far corner of SYM.

## Earlier revision — historical

Ryan requested a layer-by-layer review after the first successful flash. Update the generator and
SVG after each agreed mapping change, but **do not flash, apply Studio changes, or change the live
keyboard until Ryan explicitly gives the go-ahead**. No push/build is needed for these previews.
This section supersedes conflicting thumb/trackpad decisions in the earlier design below.

### Confirmed INPUT and shifted controls

[INPUT preview](../keyboard/input.svg): both halves always show identical, reflected controls,
regardless of transpose. User confirmed the fixed right/left flash targets.

| Position on left (reflected on right) | INPUT alone | INPUT + held Shift |
|---|---|---|
| Top row, inner five keys (outer to inner) | BASE, SYM, NAV, MAC, APP | Devices 1–5 |
| Middle row, first inner key | CODE | Flash RIGHT half |
| Middle row, second inner key | Unassigned | Flash LEFT half |
| Middle row, third inner key | Unassigned | Studio unlock |
| Middle row, fourth/fifth inner keys | Unassigned | USB / Bluetooth output |
| Bottom row, first inner key | Unassigned | Clear current Bluetooth bond / pair anew |

INPUT + either inner thumb still toggles transpose. Layer selection retains that mode; menu
positions do not move. The Shift view is drawn directly from the same mod-morph definitions.
It is rendered after INPUT, not as a mirrored layer or additional firmware layer.

Fixed-target bootloader behavior runs on the left central: left routes locally; right routes to
split peripheral slot zero. The repository is now a Zephyr module so the v0.3 build workflow can
load this handler. A host-side test compiles the actual handler against non-resetting stubs and
verifies both event-source halves, invalid targets and transport-error propagation. That passed;
firmware compilation and physical tests are still required before flashing.

Latest BASE draft (after flash): Backspace beside O (right row 1 col 5), Delete beside L
(row 2 col 5), Tab beside P (row 3 col 4), Enter immediately right of Tab (row 3 col 5).
These swap Tab/Backspace and Enter/Delete; outer-thumb Enter is unchanged. Held Shift uppercases letters (not Caps Lock).
Tab/Enter/Backspace/Delete mask Shift; existing Shift+Space=Tab remains the explicit exception.
Other modifier bits remain unchanged. Nothing is flashed.

### Current preview — BASE, INPUT, SYM revision

[All visible layers](../keyboard/layers.svg) render in this order: BASE, INPUT, INPUT + SHIFT, SYM, NAV, MAC, APP,
CODE. Mirrored layers remain generated automatically for all key changes but are not rendered.
Focused views: [BASE + INPUT](../keyboard/base-input.svg), [SYM](../keyboard/sym.svg).

- Shift is always **held**, never sticky, including the NAV modifier position. BASE Shift+Space
  remains Tab. INPUT remains held; transpose remains a persistent toggle.
- Outer columns on both halves, every layer: **INPUT / held Shift / Space**, top to bottom.
  Both outer thumbs are **Enter**, including INPUT. BASE Enter masks Shift as before.
- SYM keeps the right keypad; the left removes duplicated arithmetic in favor of quotes:

```text
INPUT  !  @  {  }  ~       7 8 9 * / INPUT
Shift  '  "  (  )  =       4 5 6 0 . Shift
Space  \  `  [  ]  &       1 2 3 + - Space
       Enter RClick LClick   LClick RClick Enter
```

- Inner thumbs = left-click and middle thumbs = right-click, except INPUT inner thumbs transpose.
  Mirrored layers are generated from these assignments; INPUT stays symmetric.
- INPUT controls are confirmed as described above. Display and pointer tuning remain pending.
- Preview generation, physical-position assertions, mirror synchronization and SVG order checked.
  Firmware is not built, hardware-tested, or flashed. Older decisions below are historical where
  they conflict with this section.

### Fixed pointing controls (requested)

- Cursor motion and existing scroll, zoom and swipe gestures must work consistently on every layer.
- On **both halves**, inner thumb = left-click; middle thumb = right-click, on every normal layer. INPUT
  is the newly requested exception (see below).
- Both outer thumbs are Enter on every layer. Edge columns are INPUT / Shift / Space.
- Draft keymap overrides the upstream trackpad listener: retain scaling, scroll, zoom and swipe
  processors, remove SYM/NAV cursor-to-scroll conversion and touch-triggered MOU activation.
  Keep layer IDs unchanged for now; MOU remains present but is no longer touch-activated.
- GUI / LGUI means the Mac Command modifier. Diagram labels should say Cmd, not GUI.

### BASE revision and pointer feedback

- P goes directly below K. Backspace is BASE right row 1, column 5 (global position 10),
  immediately left of the planned INPUT key at column 6. The earlier comma placeholder at that
  position is displaced; its new BASE position is still to be chosen. Other layers are unchanged.
- Pointer fine control versus large travel is currently nearly impossible to balance (Ryan).
  Investigate device-side scaling/filtering and host acceleration before proposing tuning.
  No acceleration change is selected or applied yet; firmware-side behavior should remain portable.

### INPUT hub and transpose — next draft, clarification pending

- Universal INPUT buttons: top-left corner of the left half and top-right corner of the right half,
  on every layer. INPUT is momentary/non-sticky: hold to use, release to leave. This specific user
  request supersedes the earlier sticky edge-layer triggers; do not add other held edge chords.
- INPUT is the hub for choosing layers, Bluetooth profiles/output, pairing, and flashing.
- Normal layers keep inner-thumb left-click and middle-thumb right-click. INPUT is the sole
  exception: INPUT + either inner thumb selects a sticky/persistent left-right transpose mode.
- Transpose mirrors buttons across the split, not just individual letters. User's example:
  `wertyuio` becomes `oiuytrew`. Confirm toggle-back semantics, mirroring thumb assignments, and
  preserving the symmetric INPUT/Space/Shift anchors before implementing the mirrored maps.
- Below each INPUT button: Space then Shift, as requested. On BASE, Shift + Space sends Tab.
  Shift should retain the existing sticky behavior unless changed during review.
- **Resolved placement:** Backspace = right row 1, column 5, beside INPUT (row 1, column 6).
  It does not occupy the rightmost column. Space below INPUT therefore has no collision.
- P below K and the corrected Backspace position are in the preview. Comma needs a new position.
- Layer-selection and Bluetooth/flash positions inside INPUT are not selected yet.

Pointer investigation (read-only): upstream Toucan2 right overlay sets `sensitivity = <100>` and
`filter-settings = <0x0B>` (dynamic IIR + MAV + ALP). The listener uses XY scaling 100/100.
The local Mac reports mouse scaling 2.5; no explicit global trackpad scaling value was found.
These observations do not establish the cause of the poor fine/large-movement transition.
Driver dynamic filtering and host acceleration must be distinguished before choosing a tuning change.
Do not alter live macOS settings or claim the pointer is fixed without a controlled feel-test.

Sources: [pinned board overlay](https://github.com/beekeeb/zmk-keyboard-toucan2/blob/6882c95bec5be89988e90feb621f78a7511e9ed7/boards/shields/toucan/toucan_right.overlay),
[driver property definitions](https://github.com/beekeeb/zmk_driver_azoteq/blob/main/dts/bindings/input/azoteq,tps43-common.yaml).

### Display (requested; implementation pending)

Preserve the display's existing visual character and layer name. Show the active output with a
human-readable device name, a small battery percentage, and a distinct connection-status area.
Input switching and pairing must not replace the layer name or be conflated with each other.
Bluetooth slot names (1–5), USB name, and whether to show both batteries remain to be decided.
Use generic placeholders until named by Ryan; do not add personal device details to this shared repo.

Proposed information hierarchy, not a finalized pixel layout:

```
[device name] · BT 1     82%
           BASE
    [existing artwork]
[Connected / Switching / Pairing / Disconnected]
```

The current upstream display renders USB/BLE and numbered profile markers, so named output/status
needs a custom widget change, not just a key binding. Show pairing only when the firmware actually
reports an unpaired advertising profile; selecting a paired slot is switching/connecting instead.
Changing USB vs Bluetooth output must update the displayed active output, not merely the selected slot.

## Why

1. **Fingers stop hurting** (main goal). Softer switches are going in; the layout must not add
   awkward reaches or long holds.
2. **No ambiguity about scope.** Today `cmd+s` is an app action and `cmd+space` is a system action
   on the same modifier. Ryan wants the *layer* to say what a key affects: a "Mac control" layer,
   then "app control" layers (VS Code first).
3. **Portable.** Same behaviour on the work Mac, which has no BetterTouchTool and may block installs.

Anti-goals: anything that needs a helper app to function; removing standard shortcuts (they stay as
a fallback on a plain keyboard); a layout only readable from source code.

## Approach

**Scope is carried by what a layer sends**, so almost nothing is configured on the Mac.

| Layer | Sends | Host config needed |
|---|---|---|
| BASE | QWERTY letters | none |
| SYM | numbers + symbols (42 keys has no number row) *(my call)* | none |
| NAV | arrows, word/line moves, page keys | none |
| MAC | only native macOS system shortcuts (Spotlight, app switch, Mission Control, screenshots, lock) | none |
| APP | only the standard shortcuts every Mac app shares (save, find, close, new tab, undo, copy/paste) | none |
| CODE | a reserved chord `ctrl+alt+cmd+<key>` that nothing else uses | `vscode/keybindings.json` |

Result: the only host-side file is VS Code's `keybindings.json`, which maps each
`ctrl+alt+cmd+<key>` to one command. Position on the CODE layer is chosen for comfort and mnemonics,
not for whatever VS Code's default happens to be.

Rejected:
- **Auto-switch layers by focused app.** The keyboard cannot see the focused app; this needs host
  software, which fails the portability goal.
- **One layer per app.** Too many layers to remember; most apps only need the shared APP concepts.
- **Rebinding inside macOS / BetterTouchTool.** Not available at work.

## Layer selection (pain-driven) *(my call)*

- **Thumb hold** for SYM and NAV: used constantly, thumbs are the strong digit.
- **Edge keys are tap-once ("sticky")** for MAC, APP, CODE: tap the edge key, release, press one
  key, back to BASE. No pinky holds. ZMK: `&sl <layer>`.
- Modifiers are sticky too (`&sk`), so no chord is ever held with a stretched hand.
- No home-row mods to start with: they misfire while learning and add tension. Revisit later.

BASE as built (`keyboard/toucan.keymap`; every layer is drawn in `keyboard/layers.svg`):

```
 MAC  q  w  e  r  t        y  u  i  o  p  CODE
 APP  a  s  d  f  g        h  j  k  l  ;  '
 sft  z  x  c  v  b        n  m  ,  .  /  tab
      NAV/esc  spc  cmd    ent  bksp  SYM
```

### What to unload (Ryan, 2026-11-25), worst first

1. Index finger reaching sideways: the inner columns `t g b` / `y h n`.
2. Index finger presses in general.
3. Thumb spread away from the index finger.
4. Middle/ring spread (occasional). Right hand before left throughout. Pinkies are fine for taps.

Consequences in the keymap:
- **Directions are the inverted T `i j k l`** on NAV, MAC and CODE, never `h`. No layer puts
  anything new on an inner column; NAV leaves `y h n` empty.
- **Thumbs:** the middle key of each cluster is the resting one *(assumed, feel-test)*, so it gets
  the most-used key: space left, backspace right. The only held thumb key is NAV, on the left
  tucked key. **SYM is sticky** (tap, one symbol), so the right thumb never holds; hold it only for
  a run of digits.
- **Not done, biggest remaining lever:** QWERTY itself puts `t h n` (very common) on the inner
  columns. A layout such as Colemak-DH removes most of that reach at the cost of weeks of
  relearning. Ryan's decision; nothing here assumes it.
- Still on an inner column because the letter is the mnemonic: APP `t n y`, CODE `t g b n`.
  Move them by comfort if they hurt.

### Decided while building (2026-11-25, not discussed; feel-test these)

- **Shift** was missing from the sketch. It is a sticky tap on the bottom-left edge key, and again
  on NAV `f` (for shift+arrow selection).
- **Esc** gave up that key: it is a tap of the NAV thumb (hold = NAV).
- **Ctrl, alt, cmd, shift** are sticky on the NAV home row (`a s d f`). `cmd` is also a sticky thumb.
- **SYM** (layer 2 as Ryan counts, right after QWERTY): programming symbols on the left hand,
  a number pad on the right (Ryan, 2026-11-25). Which hand gets which is *(my call)*: digits went
  to the hand that hurts more because symbols are typed more often in code.
- **NAV** right hand: arrows on `i j k l`, word left/right on `u o`, line start/end on `m .`,
  page up/down on `p ;`. Left hand also carries Bluetooth (top) and volume (bottom). No F-keys yet.
- **MAC/APP/CODE keys sit on the same letter as in the Karabiner test**, so a layer can only use
  keys that exist on BASE. Brackets do not, so APP prev/next tab are `j`/`l` and CODE
  back/forward are `z`/`x`.
- An armed sticky layer times out after 2 s (`&sl` in the keymap header).
- Layer numbers are fixed by the board: the trackpad scrolls while layer 1 or 2 is held (SYM, NAV)
  and a finger on the trackpad holds layer 4, so layer 4 is the stock **MOU** layer (thumbs are
  mouse buttons while you touch the trackpad).

## Labels

Ryan finds unlabeled bindings confusing. Generate a picture of every layer from the keymap file
with `keymap-drawer` and keep the SVG in this repo; print it. The diagram is built from the same
file the firmware is, so it cannot drift.

## Built-in Mac keyboard: Karabiner prototype

Decided 2026-11-25 (supersedes "no Karabiner" from earlier the same day): **test the layers with
Karabiner-Elements first**, on this Mac and the work Mac, then port the verified layout to the
Toucan firmware. Karabiner is the test bench, not the end state.

`karabiner/build.py` holds the layer tables and generates `karabiner/layers.json`,
`vscode/keybindings.json` and `keyboard/toucan.keymap`, so the keys cannot drift between the three. The rule lives in its own Karabiner profile, **Layers**; the **Default** profile is a plain Mac,
so the menu bar icon is the off switch (`install.sh` writes the profile). Triggers on the laptop
*(my call)*: `right_option` tap = MAC, `caps_lock` = APP, `right_command` tap = CODE. Layers are
sticky (tap, one key, done); an on-screen label lists the layer's keys while it is armed.

## VS Code

- `vscode/settings.json` is the clean baseline (strict JSON so scripts can read it).
- No Personal/Work profiles: the two differ only in extensions and each Mac needs only one, so
  `./install.sh personal|work` installs `shared.txt` + that list into the Default profile.
  One settings file, no merge step. (The CLI cannot create a profile that inherits settings.)
  The old "Dev Ops" and "React" profiles are empty apart from extension lists; delete them.
- Kept from today: Copilot fully off, telemetry off, agent-host settings, Solarized, panel right.
- Dropped as dead or masking:
  - `[python] defaultFormatter = ms-python.black-formatter` — extension not installed, so Python
    format-on-save had silently done nothing. Now ruff (`charliermarsh.ruff`) *(my call)*.
  - `editor.accessibilitySupport: off`, `editor.renderWhitespace: none`,
    `terminal.integrated.inheritEnv: false` — back to defaults.
  - `vscode-neovim.*`, `codeium.*`, `roo-cline.*`, `AREPL.*`, `acp.agents`, Windows terminal
    profile, `settingsSync.ignoredExtensions` — extensions gone.
  - Go and Jupyter blocks — move to the Personal side or workspace settings if still wanted.
- Extensions dropped: vscode-neovim, material-theme, the old test-explorer adapters,
  `vscode-docker` (replaced by `vscode-containers`), jupyter-keymap, the two extension packs.
- Settings Sync stays off: it writes the cloud copy of settings into the same live file this repo
  symlinks, so the repo would change without a commit (and it cannot reach the work account anyway).
- Per language: Go formats with `golang.go`, Rust with rust-analyzer, Python with ruff; all three
  use VS Code's built-in Test Explorer (rust-analyzer's is switched on in settings). `.ndjson` /
  `.jsonl` and `.env` are built into VS Code, no extension. Work adds Kubernetes, YAML, 1Password.

## Git: `~/sources` and `~/repos`

Interpretation (approved 2026-11-25): each repo's work tree is `~/sources/<name>` and its git data is
`~/repos/<name>.git`; the work tree holds a one-line `.git` file. Git has no global switch for this,
so `git/config` adds `git get <url>` (clone that way) and `git adopt` (convert an existing repo).
This repo is already laid out that way. Nothing else has been migrated.

## Flashing without the reset button

- Connect the half being flashed to the Mac with a USB data cable. Keep both halves powered.
- Hold the **left half’s leftmost thumb key** (NAV/Esc). For the **left half**, tap **Z**
  (bottom row, second key from the left); for the **right half**, tap **/**
  (bottom row, second key from the right). Release both keys.
- These NAV bindings use `&bootloader`, which acts on the half where Z or / was pressed.
  The selected half mounts as `XIAO-BOOT`; copy its matching left/right UF2 there.
- Flash the right half first when updating both, so the left half can still send the bootloader
  command to the right half. No Bluetooth/settings reset is needed for a normal update.
