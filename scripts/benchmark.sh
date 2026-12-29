#!/bin/sh
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd -P)
. "$root/scripts/brain.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
compare() {
  brain_git cat-file blob "$1:scripts/review.py" > "$tmp/review.py"
  python3 -I -B "$root/scripts/score_drafts.py" "$tmp/review.py" "$1"
}
compare caa380ffda85226bc67cb1116f41c0337855f5ad
compare 6e380948ff8f0dacdb2a2840d15026468ce7e4b5
if [ "${1:-}" = candidate ]; then
  compare 272888fdc533693a9e98f22c70f10d4f8238e0c5
  compare 26310bebb0fa1c62e1d7be4c22792340167914b5
fi
