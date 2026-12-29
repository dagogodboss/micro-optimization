#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Install the micro-optimisation Claude Code skill and specialist agents.

Usage:
  ./install.sh --global [--force]
  ./install.sh --project /path/to/project [--force]

Without --force, the installer refuses to overwrite an existing skill or agent.
EOF
}

ROOT="$(cd -- "$(dirname -- "$0")" && pwd)"
SCOPE=""
PROJECT_ROOT=""
FORCE="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --global)
      [[ -z "$SCOPE" ]] || { usage; exit 2; }
      SCOPE="global"
      shift
      ;;
    --project)
      [[ -z "$SCOPE" && $# -ge 2 ]] || { usage; exit 2; }
      SCOPE="project"
      PROJECT_ROOT="$2"
      shift 2
      ;;
    --force)
      FORCE="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage
      exit 2
      ;;
  esac
done

[[ -n "$SCOPE" ]] || { usage; exit 2; }

if [[ "$SCOPE" == "global" ]]; then
  [[ -n "$HOME" ]] || { echo "ERROR: HOME must be set." >&2; exit 1; }
  CLAUDE_HOME="$HOME/.claude"
else
  PROJECT_ROOT="$(cd -- "$PROJECT_ROOT" && pwd)"
  CLAUDE_HOME="$PROJECT_ROOT/.claude"
fi

SOURCE_SKILL="$ROOT/.claude/skills/micro-optimisation"
SOURCE_AGENTS="$ROOT/.claude/agents"
TARGET_SKILL="$CLAUDE_HOME/skills/micro-optimisation"
TARGET_AGENTS="$CLAUDE_HOME/agents"

[[ -f "$SOURCE_SKILL/SKILL.md" ]] || {
  echo "ERROR: source skill not found at $SOURCE_SKILL" >&2
  exit 1
}

if [[ "$SOURCE_SKILL" != "$TARGET_SKILL" && -e "$TARGET_SKILL" && "$FORCE" != "true" ]]; then
  echo "ERROR: $TARGET_SKILL already exists. Use --force to update it." >&2
  exit 1
fi

shopt -s nullglob
for source_file in "$SOURCE_AGENTS"/*.md; do
  [[ -f "$source_file" ]] || continue
  target_file="$TARGET_AGENTS/$(basename "$source_file")"
  if [[ "$source_file" != "$target_file" && -e "$target_file" && "$FORCE" != "true" ]]; then
    echo "ERROR: $target_file already exists. Use --force to update it." >&2
    exit 1
  fi
done

mkdir -p "$CLAUDE_HOME/skills" "$TARGET_AGENTS"

if [[ "$SOURCE_SKILL" != "$TARGET_SKILL" ]]; then
  mkdir -p "$TARGET_SKILL"
  cp -R "$SOURCE_SKILL/." "$TARGET_SKILL/"
  mkdir -p "$TARGET_SKILL/scripts"
  cp "$ROOT/scripts/"*.py "$TARGET_SKILL/scripts/"
  cp "$ROOT/SOURCES.md" "$TARGET_SKILL/"
fi

agent_count=0
for source_file in "$SOURCE_AGENTS"/*.md; do
  [[ -f "$source_file" ]] || continue
  target_file="$TARGET_AGENTS/$(basename "$source_file")"
  if [[ "$source_file" != "$target_file" ]]; then
    cp "$source_file" "$target_file"
  fi
  agent_count=$((agent_count + 1))
done

echo "Installed micro-optimisation skill to: $TARGET_SKILL"
echo "Installed $agent_count specialist agent profiles to: $TARGET_AGENTS"
echo "Invoke it in Claude Code with: /micro-optimisation"
