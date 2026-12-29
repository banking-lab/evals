#!/bin/sh
# Read committed Brain objects for the trial runner. Never reads the working tree.
#   brain.sh list COMMIT    prints the commit's tree ID, then its files as raw ls-tree records
#   brain.sh blobs          reads object IDs from standard input and prints them in batch format
set -eu
fail() { echo "$1" >&2; exit 2; }
root=$(CDPATH= cd -P "$(dirname "$0")/../.." && pwd -P)
. "$root/scripts/brain.sh"
case "${1:-}" in
  list)
    commit=${2:-}
    case "$commit" in *[!0-9a-f]*) fail "Use a full lowercase commit ID." ;; esac
    [ "${#commit}" -eq 40 ] || fail "Use a full lowercase commit ID."
    [ "$(brain_git cat-file -t "$commit" 2>/dev/null)" = commit ] ||
      fail "Commit $commit is not in ../brain. Fetch it first."
    brain_git merge-base --is-ancestor "$brain_anchor" "$commit" 2>/dev/null ||
      fail "Revision must include the pinned banking-lab/brain history."
    brain_git rev-parse --verify --end-of-options "$commit^{tree}"
    brain_git ls-tree -r -z --full-tree "$commit" ;;
  blobs) brain_git cat-file --batch ;;
  *) fail "Use list or blobs." ;;
esac
