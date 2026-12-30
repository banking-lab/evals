#!/bin/sh
# Read committed Brain objects for the trial runner. Never reads the working tree.
#   brain.sh check COMMIT    accepts a commit only if it belongs to the pinned history
#   brain.sh read            reads object IDs from standard input and prints them in batch format
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/../.." && pwd -P)
. "$root/scripts/brain.sh"
case "${1:-}" in
  check)
    commit=${2:-}
    case "$commit" in *[!0-9a-f]*) fail "Use a full lowercase commit ID." ;; esac
    [ "${#commit}" -eq 40 ] || fail "Use a full lowercase commit ID."
    [ "$(brain_git cat-file -t "$commit" 2>/dev/null)" = commit ] ||
      fail "Commit $commit is not in ../brain. Run: git -C ../brain fetch origin $commit"
    brain_git -c core.commitGraph=false merge-base --is-ancestor "$brain_anchor" "$commit" 2>/dev/null ||
      fail "Revision must include the pinned banking-lab/brain history." ;;
  read) brain_git cat-file --batch ;;
  *) fail "Use check or read." ;;
esac
