# judge each merge with its own scripts against its parent
cd $1; shift
for c in "$@"; do git reset -q --hard $c; git clean -qfdx; r=$(python3 -B scripts/shift_left.py delivery $c^ 2>&1); e=$?; n=$(printf '%s\n' "$r"|grep -c 'owner approval\|stops counting'); 
echo "$c exit $e approval-warnings $n | $(python3 -B scripts/release.py 2>&1 | grep -o 'in full: .* approved, ' ) | $(git log -1 --format=%s | cut -c1-70) | $([ $e != 0 ] && printf '%s' "$r" | tail -1 | cut -c1-200)"; done
