#!/bin/sh
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd -P)
. "$root/scripts/brain.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
compare() {
  brain_git cat-file blob "$1:scripts/review.py" > "$tmp/review.py"
  python3 -I -B "$root/scripts/score_drafts.py" "$tmp/review.py" "$1" "$2" "$3"
}
compare caa380ffda85226bc67cb1116f41c0337855f5ad 69a029bf3782fd5ce291a67e1cd17563b3e93ca3a4d9ff24c0b0fa70e224809b ''
compare 6e380948ff8f0dacdb2a2840d15026468ce7e4b5 2d679519667c0112989e5307c9ff6f85d94498cf63b40309251ad8e7f950413e hold,race,authority,books
if [ "${1:-}" = candidate ]; then
  compare 272888fdc533693a9e98f22c70f10d4f8238e0c5 f2424b42fc8c0cbfd6607616c072411567f5f620d02d71061dae2ffa9923eb86 hold,race,authority,books,freeze,mandate
fi
