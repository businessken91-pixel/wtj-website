#!/usr/bin/env bash
# Installs these skills for Claude Code.
# Usage:
#   ./install.sh          -> personal skills (~/.claude/skills), available in every project
#   ./install.sh --project -> project skills (./.claude/skills), committed with the repo
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ "${1:-}" = "--project" ]; then DEST="$(pwd)/.claude/skills"; else DEST="$HOME/.claude/skills"; fi
mkdir -p "$DEST"
for s in context-engineering-prp agentic-backend vibecoding-toolbox; do
  rm -rf "${DEST:?}/$s"
  cp -R "$SRC/$s" "$DEST/$s"
  echo "installed: $DEST/$s"
done
echo
echo "Done. Restart Claude Code, then run /skills to confirm they're listed."
