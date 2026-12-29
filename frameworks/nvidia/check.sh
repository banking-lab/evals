#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
brain=${BRAIN:-"$root/../brain"}
ref=${BRAIN_REF:-4c17017e672965f95253c5103e728252fe9d2852}
revision=$(git -C "$brain" rev-parse --verify --end-of-options "$ref^{commit}")
name=${SKILL:-review-specification}
case "$name" in
  -*|*[!a-z0-9-]*) echo "Invalid skill name: $name" >&2; exit 2 ;;
esac
skill=.agents/skills/$name
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/$skill"
git -C "$brain" show "$revision:$skill/SKILL.md" > "$tmp/$skill/SKILL.md"
echo "Static check of $skill at $revision"
base="$root/runs/nvidia/$revision/$name"
mkdir -p "$base"
output=$(mktemp -d "$base/run.XXXXXXXX")
echo "Report directory: $output/reports"
cd "$output"
"$root/frameworks/nvidia/.venv/bin/skillevaluator" tier1 "$tmp/$skill" --checks schema --no-llm
