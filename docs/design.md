# Design: Toucan2 + macOS + VS Code

Status: **approved by Ryan 2026-11-25** ("everything approved"), including the *(my call)* items.
The board is a **Toucan2**: firmware repo `beekeeb/zmk-keyboard-toucan2` (not `…-toucan`, which is
the older trackpad and must not be flashed on it). ZMK, 42 keys, 3x6 + 3 thumbs.
Nothing has been typed on the real board yet; "Decided while building" below lists what to feel-test.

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
