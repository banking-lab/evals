#!/bin/sh
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/../.." && pwd -P)
[ -z "${BRAIN+x}" ] || fail "BRAIN overrides are disabled. Only banking-lab/brain is supported."
brain="$root/../brain"
[ -d "$brain/.git" ] && [ ! -L "$brain" ] && [ ! -L "$brain/.git" ] ||
  fail "Expected a standalone banking-lab/brain clone at ../brain."

# Ignore caller Git redirections, URL rewrites, replace refs and lazy fetching.
brain_git() {
  env -i PATH="$PATH" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null \
    GIT_NO_REPLACE_OBJECTS=1 GIT_NO_LAZY_FETCH=1 git -C "$brain" "$@"
}
case "$(brain_git config --local --get-all remote.origin.url)" in
  https://github.com/banking-lab/brain|https://github.com/banking-lab/brain.git|\
  git@github.com:banking-lab/brain|git@github.com:banking-lab/brain.git|\
  ssh://git@github.com/banking-lab/brain|ssh://git@github.com/banking-lab/brain.git) ;;
  *) fail "Expected origin banking-lab/brain." ;;
esac
anchor=4c17017e672965f95253c5103e728252fe9d2852
ref=${BRAIN_REF:-$anchor}
if [ "$ref" != HEAD ]; then
  case "$ref" in *[!0-9a-f]*) fail "Use HEAD or a full lowercase commit ID." ;; esac
  [ "${#ref}" -eq 40 ] || fail "Use HEAD or a full lowercase commit ID."
fi
revision=$(brain_git rev-parse --verify --end-of-options "$ref^{commit}")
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
