#!/bin/sh
# Re-create skills/undergrad-math-thesis-guide/ from a tag of this repository.
# Usage (from dsh-plugin/):  sh scripts/sync-skill.sh v2.6.1
# The bundled copy must always be exactly `git archive <tag>` minus __pycache__/.pyc.
set -eu
TAG="${1:?usage: sync-skill.sh <tag>}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$HERE/skills/undergrad-math-thesis-guide"
rm -rf "$DEST"
mkdir -p "$DEST"
git -C "$HERE/.." archive "$TAG" | tar -x -C "$DEST" --exclude='__pycache__' --exclude='*.pyc' --exclude='dsh-plugin'
echo "synced $DEST from $TAG"
