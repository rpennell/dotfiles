# Workstation conventions (all agents, all projects)

Symlinked to `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. Source: `~/sources/dotfiles/agents/global.md`.

- **Code lives in `~/sources/<name>`, git data in `~/repos/<name>.git`.** In such a repo `.git` is a
  one-line FILE (`gitdir: …`), not a directory. That is intended; git commands work as usual.
  Never "fix" it, and never copy a work tree expecting history to come along.
  Not every repo is migrated yet: check `cat .git` vs `ls .git` before assuming.
- New clone: `git get <url>`. Move an existing repo: `git adopt` (then `git worktree repair` if it
  has linked worktrees). Both are aliases from `~/sources/dotfiles/git/config`.
- **Keyboard, macOS shortcut and VS Code config is owned by `~/sources/dotfiles`.** Change the
  files there, not the live copies under `~/Library`. Read its `AGENTS.md` first.
- That repo is shared with a work account: nothing personal, no secrets, no homelab hostnames.
