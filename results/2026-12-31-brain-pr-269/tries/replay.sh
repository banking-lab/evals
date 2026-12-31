# replay.sh CLONE SCRIPTS COMMIT ...: judge past merges with the scripts in the folder SCRIPTS, an absolute path, and count the new messages
cd "$1"; S=$2; shift 2
for c in "$@"; do git reset -q --hard $c; git clean -qfdx
r=$(PYTHONPATH=$S python3 -B -c "import pathlib, shift_left; shift_left.check_diff('$c^', root=pathlib.Path.cwd())" 2>&1); e=$?
n=$(printf '%s\n' "$r" | grep -c 'now counts as approved'); s=$(printf '%s\n' "$r" | grep -c 'Source check\|no longer says'); a=$(git diff $c^ $c -- 07-Decisions/Decision-Log.md | grep -c '^+- Owner approved [A-Z0-9-]* [0-9a-f]\{64\}$')
echo "$c exit $e starts $n source-checks $s new-approval-lines $a failed-messages $(printf '%s\n' "$r" | grep -c 'not checked') | $(git log -1 --format=%s | cut -c1-60) | $([ $e != 0 ] && printf '%s' "$r" | tail -1 | cut -c1-110)"; done
