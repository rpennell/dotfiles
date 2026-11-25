# Design: Toucan2 + macOS + VS Code

Status: **approved by Ryan 2026-11-25** ("everything approved"), including the *(my call)* items.
The board is verified against `beekeeb/zmk-keyboard-toucan`: ZMK, 42 keys, 3x6 + 3 thumbs.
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
      cmd  NAV/esc  spc    ent  SYM  bksp
```

### Decided while building (2026-11-25, not discussed; feel-test these first)

- **Shift** was missing from the sketch. It is a sticky tap on the bottom-left edge key, and again
  on NAV `f` (for shift+arrow selection). If the pinky tap hurts, move it to a thumb.
- **Esc** gave up that key: it is a tap of the NAV thumb (hold = NAV).
- **Ctrl, alt, cmd, shift** are sticky on the NAV home row (`a s d f`). `cmd` is also a sticky thumb.
- **SYM** has numbers on the home row, their shifted symbols directly above, brackets below.
- **NAV** right hand: columns are left/down/up/right; rows are line+page, arrows, word+document.
  Left hand also carries Bluetooth (top row) and volume (bottom row). No F-keys yet.
- **MAC/APP/CODE keys sit on the same letter as in the Karabiner test**, so a layer can only use
  keys that exist on BASE. Brackets do not, so APP prev/next tab moved to `h`/`l` and CODE
  back/forward to `z`/`x`.
- An armed sticky layer times out after 2 s (`&sl` in the keymap header).
- NAV and SYM must stay layers 1 and 2: the board's trackpad scrolls while either is held.

## Labels

Ryan finds unlabeled bindings confusing. Generate a picture of every layer from the keymap file
with `keymap-drawer` and keep the SVG in this repo; print it. The diagram is built from the same
file the firmware is, so it cannot drift.

## Built-in Mac keyboard: Karabiner prototype

Decided 2026-11-25 (supersedes "no Karabiner" from earlier the same day): **test the layers with
Karabiner-Elements first**, on this Mac and the work Mac, then port the verified layout to the
Toucan firmware. Karabiner is the test bench, not the end state.

`karabiner/build.py` holds the layer tables and generates `karabiner/layers.json`,
`vscode/keybindings.json` and `keyboard/toucan.keymap`, so the keys cannot drift between the three. Triggers on the laptop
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
- Settings Sync should be turned off once this repo is the source, or the two will fight.

## Git: `~/sources` and `~/repos`

Interpretation (approved 2026-11-25): each repo's work tree is `~/sources/<name>` and its git data is
`~/repos/<name>.git`; the work tree holds a one-line `.git` file. Git has no global switch for this,
so `git/config` adds `git get <url>` (clone that way) and `git adopt` (convert an existing repo).
This repo is already laid out that way. Nothing else has been migrated.
