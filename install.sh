#!/bin/sh
# Wire this repo into a Mac. Safe to rerun.   ./install.sh personal|work [--prune]
#   links    VS Code settings + keybindings, agent notes, git aliases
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

user="$HOME/Library/Application Support/Code/User"
link vscode/settings.json "$user/settings.json"
link vscode/keybindings.json "$user/keybindings.json"
link agents/global.md "$HOME/.claude/CLAUDE.md"
link agents/global.md "$HOME/.codex/AGENTS.md"
# BUGFIX WORKAROUND for microsoft/vscode#349644 and #348900: the VS Code agent panel discards
# replies and "finished" events that arrive after a background task ends. VS Code has no setting
# to pass env to the Claude agent, so this goes in Claude's own settings. Remove once both close.
python3 - "$HOME/.claude/settings.json" <<'PY'
import json, os, sys
p = sys.argv[1]
d = json.load(open(p)) if os.path.exists(p) else {}
if d.setdefault("env", {}).get("CLAUDE_CODE_DISABLE_BACKGROUND_TASKS") != "1":
    d["env"]["CLAUDE_CODE_DISABLE_BACKGROUND_TASKS"] = "1"
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w"), indent=2)
    print("set CLAUDE_CODE_DISABLE_BACKGROUND_TASKS in", p)
PY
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
