#!/usr/bin/env bash
# Install the appstore-review skill for your AI coding tool.
#   ./install.sh claude            -> ~/.claude/skills/appstore-review
#   ./install.sh claude --project  -> ./.claude/skills/appstore-review (commit it to share with a team)
#   ./install.sh codex             -> ~/.codex/skills/appstore-review (+ prints an AGENTS.md snippet)
#   ./install.sh agents            -> ~/.agents/skills/appstore-review (Agent Skills folder used by several tools)
#   ./install.sh cursor            -> ./.cursor/skills/appstore-review + ./.cursor/rules/appstore-review.mdc (run in your app repo)
#   add --link to symlink instead of copy (then "git pull" updates it)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/skills/appstore-review"
TOOL=""
if [ $# -gt 0 ]; then TOOL="$1"; shift; fi
PROJECT=0
LINK=0
for a in "$@"; do
  case "$a" in
    --project) PROJECT=1 ;;
    --link) LINK=1 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

place() {
  local dest="$1"
  mkdir -p "$(dirname "$dest")"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    echo "Replacing existing $dest"
    rm -rf "$dest"
  fi
  if [ "$LINK" = 1 ]; then ln -s "$SRC" "$dest"; else cp -R "$SRC" "$dest"; fi
  echo "Installed -> $dest"
}

case "$TOOL" in
  claude)
    if [ "$PROJECT" = 1 ]; then place "$PWD/.claude/skills/appstore-review"; else place "$HOME/.claude/skills/appstore-review"; fi
    echo "Restart Claude Code, then ask: \"Check my app before I submit it to the Mac App Store\"." ;;
  codex)
    place "$HOME/.codex/skills/appstore-review"
    echo
    echo "If your Codex version does not pick up skills, add this to AGENTS.md in your app repo:"
    sed "s#<SKILL_DIR>#$HOME/.codex/skills/appstore-review#g" "$HERE/integrations/codex/AGENTS.snippet.md" ;;
  agents)
    place "$HOME/.agents/skills/appstore-review" ;;
  cursor)
    place "$PWD/.cursor/skills/appstore-review"
    mkdir -p "$PWD/.cursor/rules"
    cp "$HERE/integrations/cursor/appstore-review.mdc" "$PWD/.cursor/rules/appstore-review.mdc"
    echo "Installed -> $PWD/.cursor/rules/appstore-review.mdc" ;;
  *)
    sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
    exit 2 ;;
esac
