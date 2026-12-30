#!/bin/sh
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/../.." && pwd -P)
. "$root/scripts/brain.sh"
anchor=$brain_anchor
ref=${BRAIN_REF:-$anchor}
if [ "$ref" != HEAD ]; then
  case "$ref" in *[!0-9a-f]*) fail "Use HEAD or a full lowercase commit ID." ;; esac
  [ "${#ref}" -eq 40 ] || fail "Use HEAD or a full lowercase commit ID."
fi
revision=$(brain_git rev-parse --verify --quiet --end-of-options "$ref^{commit}") ||
  fail "Commit $ref is not in ../brain. Run: git -C ../brain fetch origin $ref"
brain_git merge-base --is-ancestor "$anchor" "$revision" 2>/dev/null ||
  fail "Revision must include the pinned banking-lab/brain history."
name=${SKILL:-review-specification}
case "$name" in
  -*|*[!a-z0-9-]*) echo "Invalid skill name: $name" >&2; exit 2 ;;
esac
skill=.agents/skills/$name
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/$skill"
brain_git cat-file blob "$revision:$skill/SKILL.md" > "$tmp/$skill/SKILL.md"
echo "Static check of $skill at $revision"
base="$root/runs/nvidia/$revision/$name"
mkdir -p "$base"
output=$(mktemp -d "$base/run.XXXXXXXX")
echo "Report directory: $output/reports"
cd "$output"
"$root/frameworks/nvidia/.venv/bin/skillevaluator" tier1 "$tmp/$skill" --checks schema --no-llm
