# Design: Toucan2 + macOS + VS Code

Status: **proposal, not approved.** Written 2026-11-25 in one pass at Ryan's request. Items marked
*(my call)* were never discussed. Items marked *(unverified)* need checking against the real board.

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

Sketch (3x6 + 3 thumbs per side *(unverified)*; trackpad side *(unverified)*):

```
 MAC  q  w  e  r  t        y  u  i  o  p  CODE
 APP  a  s  d  f  g        h  j  k  l  ;  '
 esc  z  x  c  v  b        n  m  ,  .  /  tab
          cmd  NAV  spc    ent  SYM  bksp
```

Open: whether BASE keeps a plain `cmd` thumb key (drawn above) for the long tail of shortcuts, or
Cmd is reachable only through layers for strictness.

## Labels

Ryan finds unlabeled bindings confusing. Generate a picture of every layer from the keymap file
with `keymap-drawer` and keep the SVG in this repo; print it. The diagram is built from the same
file the firmware is, so it cannot drift.

## Built-in Mac keyboard: Karabiner prototype

Decided 2026-11-25 (supersedes "no Karabiner" from earlier the same day): **test the layers with
Karabiner-Elements first**, on this Mac and the work Mac, then port the verified layout to the
Toucan firmware. Karabiner is the test bench, not the end state.

`karabiner/build.py` holds the layer tables and generates `karabiner/layers.json` and
`vscode/keybindings.json`, so the CODE keys cannot drift between the two. Triggers on the laptop
*(my call)*: `right_option` tap = MAC, `caps_lock` = APP, `right_command` tap = CODE. Layers are
sticky (tap, one key, done); an on-screen label lists the layer's keys while it is armed.

## VS Code

- `vscode/settings.json` is the clean baseline (strict JSON so scripts can read it).
- Profiles **Personal** and **Work** inherit settings and keybindings from the Default profile and
  differ only in extensions (`vscode/extensions/*.txt`). One settings file, no merge step.
  The old "Dev Ops" and "React" profiles are empty apart from extension lists; delete after cutover.
- Kept from today: Copilot fully off, telemetry off, agent-host settings, Solarized, panel right.
- Dropped as dead or masking:
  - `[python] defaultFormatter = ms-python.black-formatter` — extension not installed, so Python
    format-on-save has silently done nothing. Pick ruff or black and install it.
  - `editor.accessibilitySupport: off`, `editor.renderWhitespace: none`,
    `terminal.integrated.inheritEnv: false` — back to defaults.
  - `vscode-neovim.*`, `codeium.*`, `roo-cline.*`, `AREPL.*`, `acp.agents`, Windows terminal
    profile, `settingsSync.ignoredExtensions` — extensions gone.
  - Go and Jupyter blocks — move to the Personal side or workspace settings if still wanted.
- Extensions dropped: vscode-neovim, material-theme, the old test-explorer adapters,
  `vscode-docker` (replaced by `vscode-containers`), jupyter-keymap, the two extension packs.
- Settings Sync should be turned off once this repo is the source, or the two will fight.

## Git: `~/sources` and `~/repos`

Interpretation *(my call, confirm)*: each repo's work tree is `~/sources/<name>` and its git data is
`~/repos/<name>.git`; the work tree holds a one-line `.git` file. Git has no global switch for this,
so `git/config` adds `git get <url>` (clone that way) and `git adopt` (convert an existing repo).
This repo is already laid out that way. Nothing else has been migrated.
