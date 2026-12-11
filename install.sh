#!/usr/bin/env bash
# Install the appstore-review skill for your AI coding tool.  安装到你的 AI 编程工具。
#   ./install.sh all                -> Claude Code + Codex + ~/.agents (one command for everything on this Mac)
#   ./install.sh claude             -> ~/.claude/skills/appstore-review
#   ./install.sh claude --project   -> ./.claude/skills/appstore-review (commit it to share with a team)
#   ./install.sh codex              -> ~/.codex/skills/appstore-review (+ prints an AGENTS.md snippet)
#   ./install.sh agents             -> ~/.agents/skills/appstore-review (Agent Skills folder used by several tools)
#   ./install.sh cursor [APP_REPO]  -> APP_REPO/.cursor/skills + .cursor/rules (default: current folder)
#   ./install.sh ci APP_REPO        -> APP_REPO/.appstore-review + .github/workflows/appstore-preflight.yml
#   add --link to symlink instead of copy (then "git pull" here updates it)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/skills/appstore-review"
TOOL=""
if [ $# -gt 0 ]; then TOOL="$1"; shift; fi
PROJECT=0
LINK=0
TARGET=""
for a in "$@"; do
  case "$a" in
    --project) PROJECT=1 ;;
    --link) LINK=1 ;;
    -*) echo "unknown option: $a" >&2; exit 2 ;;
    *) TARGET="$a" ;;
  esac
done

if ! command -v python3 >/dev/null 2>&1; then
  echo "Note: python3 was not found. The skill still works as instructions, but the checker scripts need Python 3.8+." >&2
  echo "提示：没有找到 python3。Skill 说明仍可用，但检查脚本需要 Python 3.8 以上（macOS 可运行 xcode-select --install）。" >&2
fi

place() {
  local dest="$1"
  mkdir -p "$(dirname "$dest")"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    rm -rf "$dest"
  fi
  if [ "$LINK" = 1 ]; then ln -s "$SRC" "$dest"; else cp -R "$SRC" "$dest"; fi
  echo "Installed / 已安装 -> $dest"
}

repo_dir() {
  local d="${TARGET:-$PWD}"
  if [ ! -d "$d" ]; then echo "Folder not found / 找不到文件夹: $d" >&2; exit 2; fi
  (cd "$d" && pwd)
}

done_msg() {
  echo
  echo "Done. Open your app project in the AI tool and ask: \"Check my app before I submit it to the Mac App Store\""
  echo "完成。在 AI 工具里打开你的 App 项目，直接说：「帮我检查这个 App 能不能过审」"
}

case "$TOOL" in
  all)
    place "$HOME/.claude/skills/appstore-review"
    place "$HOME/.codex/skills/appstore-review"
    place "$HOME/.agents/skills/appstore-review"
    done_msg ;;
  claude)
    if [ "$PROJECT" = 1 ]; then place "$PWD/.claude/skills/appstore-review"; else place "$HOME/.claude/skills/appstore-review"; fi
    done_msg ;;
  codex)
    place "$HOME/.codex/skills/appstore-review"
    echo
    echo "If your Codex version does not pick up skills, add this to AGENTS.md in your app repo:"
    sed "s#<SKILL_DIR>#$HOME/.codex/skills/appstore-review#g" "$HERE/integrations/codex/AGENTS.snippet.md"
    done_msg ;;
  agents)
    place "$HOME/.agents/skills/appstore-review"
    done_msg ;;
  cursor)
    R="$(repo_dir)"
    place "$R/.cursor/skills/appstore-review"
    mkdir -p "$R/.cursor/rules"
    cp "$HERE/integrations/cursor/appstore-review.mdc" "$R/.cursor/rules/appstore-review.mdc"
    echo "Installed / 已安装 -> $R/.cursor/rules/appstore-review.mdc"
    done_msg ;;
  ci)
    if [ -z "$TARGET" ]; then echo "Usage: ./install.sh ci /path/to/your-app-repo" >&2; exit 2; fi
    R="$(repo_dir)"
    rm -rf "$R/.appstore-review"
    mkdir -p "$R/.appstore-review" "$R/.github/workflows"
    cp -R "$SRC/scripts" "$SRC/data" "$R/.appstore-review/"
    cp "$SRC/templates/github-actions/appstore-preflight.yml" "$R/.github/workflows/appstore-preflight.yml"
    echo "Installed / 已安装 -> $R/.appstore-review and $R/.github/workflows/appstore-preflight.yml"
    echo "Commit both and push; every push will run the check.  提交这两个位置并推送，之后每次提交都会自动检查。" ;;
  *)
    sed -n '2,11p' "$0" | sed 's/^# \{0,1\}//'
    exit 2 ;;
esac
