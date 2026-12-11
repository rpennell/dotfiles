#!/bin/sh
# Wire this repo into a Mac. Safe to rerun.   ./install.sh personal|work [--prune]
#   links    VS Code settings + keybindings, agent notes, git aliases
#   merges   claude/settings.json into ~/.claude/settings.json; installs claude/plugins.txt
#   writes   the Karabiner "Layers" profile (only if Karabiner is installed)
#   installs vscode/extensions/shared.txt + <role>.txt into VS Code's Default profile
#   --prune  also uninstalls every extension that is on neither list
# A replaced file is kept next to the link as <name>.bak-dotfiles-<timestamp>.
set -eu

role=${1:-}
case $role in personal|work) ;; *) echo "usage: $0 personal|work [--prune]" >&2; exit 2 ;; esac
repo=$(cd "$(dirname "$0")" && pwd)
stamp=$(date +%Y%m%d-%H%M%S)

link() { # link <file in repo> <live path>
    [ "$(readlink "$2" 2>/dev/null)" = "$repo/$1" ] && return
    mkdir -p "$(dirname "$2")"
    if [ -e "$2" ] || [ -L "$2" ]; then mv "$2" "$2.bak-dotfiles-$stamp"; fi
    ln -s "$repo/$1" "$2"
    echo "linked $2"
}

# Optional personal-Mac helper. Build it separately; never install it on work Macs.
if [ "$role" = personal ] && [ -x "$HOME/sources/zmk-layer-menubar/.build/zmk-layer-menubar" ]; then
    link launchagents/local.zmk-layer-menubar.plist "$HOME/Library/LaunchAgents/local.zmk-layer-menubar.plist"
fi

user="$HOME/Library/Application Support/Code/User"
link vscode/settings.json "$user/settings.json"
link vscode/keybindings.json "$user/keybindings.json"
link agents/global.md "$HOME/.claude/CLAUDE.md"
link agents/global.md "$HOME/.codex/AGENTS.md"
# Claude Code: merge claude/settings.json into the live user settings (Claude rewrites that file
# itself, so it is merged, not linked). Keys in the repo file win; everything else is kept.
# CLAUDE_CODE_DISABLE_BACKGROUND_TASKS is a BUGFIX WORKAROUND for microsoft/vscode#349644 and
# #348900: the VS Code agent panel discards replies and "finished" events that arrive after a
# background task ends. Remove it from claude/settings.json once both close.
python3 - "$HOME/.claude/settings.json" "$repo/claude/settings.json" <<'PY'
import json, os, sys
p, want = sys.argv[1], json.load(open(sys.argv[2]))
d = json.load(open(p)) if os.path.exists(p) else {}
new = {**d, **want, "env": {**d.get("env", {}), **want["env"]}}
if new != d:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(new, open(p, "w"), indent=2)
    print("merged claude/settings.json into", p)
PY
# Claude Code plugins from claude/plugins.txt. Each one is third-party code that runs hooks.
if command -v claude >/dev/null; then
    plugins=$(claude plugin list 2>/dev/null || true)
    grep -v '^#' "$repo/claude/plugins.txt" | grep . | while read -r id src; do
        echo "$plugins" | grep -qF "$id" && continue
        claude plugin marketplace add "$src" </dev/null || true # already added is fine
        claude plugin install "$id" </dev/null || echo "plugin install failed: $id" >&2
    done
else
    echo "claude not found: plugins skipped" >&2
fi
# Karabiner test bench: the layers live in their own profile; "Default" stays a plain Mac.
[ -d /Applications/Karabiner-Elements.app ] && python3 "$repo/karabiner/build.py" karabiner-profile
git config --global --get-all include.path | grep -qxF "~/sources/dotfiles/git/config" ||
    git config --global --add include.path "~/sources/dotfiles/git/config"

code=$(command -v code || echo "/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code")
[ -x "$code" ] || { echo "VS Code not found: extensions skipped" >&2; exit 1; }
lower() { tr '[:upper:]' '[:lower:]' | sort -u; }
want=$(cat "$repo/vscode/extensions/shared.txt" "$repo/vscode/extensions/$role.txt" 2>/dev/null | grep -v '^#' | grep . | lower)
have=$("$code" --list-extensions | lower)
for ext in $want; do
    echo "$have" | grep -qxF "$ext" || "$code" --install-extension "$ext"
done
retry=
for ext in $have; do
    echo "$want" | grep -qxF "$ext" && continue
    if [ "${2:-}" != --prune ]; then echo "not on a list (use --prune to remove): $ext"; continue; fi
    "$code" --uninstall-extension "$ext" || retry="$retry $ext" # refused while a dependent is still installed
done
for ext in $retry; do "$code" --uninstall-extension "$ext"; done
echo "done: $role"
