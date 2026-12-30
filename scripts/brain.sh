# Shared scope guard. Callers set root and define fail.
[ -z "${BRAIN+x}" ] || fail "BRAIN overrides are disabled. Only banking-lab/brain is supported."
brain="$root/../brain"
# Every usable revision descends from this commit.
brain_anchor=4c17017e672965f95253c5103e728252fe9d2852
[ -d "$brain/.git" ] && [ ! -L "$brain" ] && [ ! -L "$brain/.git" ] ||
  fail "Expected a standalone banking-lab/brain clone at ../brain."

# Ignore caller Git redirections, URL rewrites, replace refs, grafts and lazy fetching.
brain_git() {
  env -i PATH="$PATH" GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null \
    GIT_NO_REPLACE_OBJECTS=1 GIT_NO_LAZY_FETCH=1 \
    GIT_GRAFT_FILE=/dev/null git -c advice.graftFileDeprecated=false -C "$brain" "$@"
}
case "$(brain_git config --local --get-all remote.origin.url)" in
  https://github.com/banking-lab/brain|https://github.com/banking-lab/brain.git|\
  git@github.com:banking-lab/brain|git@github.com:banking-lab/brain.git|\
  ssh://git@github.com/banking-lab/brain|ssh://git@github.com/banking-lab/brain.git) ;;
  *) fail "Expected origin banking-lab/brain." ;;
esac
# A shortened history can lack the pinned commits or their link to newer ones.
[ "$(brain_git rev-parse --is-shallow-repository)" = false ] ||
  fail "../brain lacks its full history. Run: git -C ../brain fetch --unshallow origin"
