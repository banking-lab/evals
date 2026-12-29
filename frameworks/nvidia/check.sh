#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
brain=${BRAIN:-"$root/../brain"}
ref=${BRAIN_REF:-4c17017e672965f95253c5103e728252fe9d2852}
revision=$(git -C "$brain" rev-parse --verify "$ref^{commit}")
skill=.agents/skills/review-specification
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/$skill"
git -C "$brain" show "$revision:$skill/SKILL.md" > "$tmp/$skill/SKILL.md"
echo "Static check of $skill at $revision"
mkdir -p "$root/runs/nvidia/$revision"
cd "$root/runs/nvidia/$revision"
"$root/frameworks/nvidia/.venv/bin/skillevaluator" tier1 "$tmp/$skill" --checks schema --no-llm
