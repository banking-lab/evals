# Usage: git_name.sh BRAIN_CLONE. Does a test that needs a Git name fail in validate.py, for a person whose Git knows one?
# Then: does the history scan find a made-up key that a later commit removed, and does the hosted check run that scan?
set -e; D=$(mktemp -d); H=$(mktemp -d); git clone -qs "$1" $D/c; cd $D/c; git checkout -q --detach 08fdbc132b8dadc8308f1696a97beba8372259b7
printf '[user]\n\tname = Someone\n\temail = s@x\n' > $H/.gitconfig
for f in scripts/test_*.py; do : > $f; done
cat > scripts/test_name.py <<'P'
import subprocess, tempfile, unittest
class T(unittest.TestCase):
    def test_commit(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True); subprocess.run(["git", "-C", d, "commit", "-q", "--allow-empty", "-m", "x"], check=True)
P
git add -A
for v in 77cde3e7^ 77cde3e7; do git show $v:scripts/validate.py > scripts/validate.py; git add -A; HOME=$H python3 -B scripts/validate.py >$H/out 2>&1 && echo "$v: passed" || { echo "$v: failed"; grep -iE "identity|ident name|auto-detect" $H/out | head -2; tail -4 $H/out; }; done
echo "secret added and removed on a branch:"; git checkout -q -b t 2>/dev/null; K="gl""pat-a1B2c3D4e5F6g7H8i9J0"; echo $K > a.txt; git add -A; git -c user.name=x -c user.email=x@x commit -qm a; git rm -qf a.txt; git -c user.name=x -c user.email=x@x commit -qm b; git update-ref refs/remotes/origin/main 08fdbc132
python3 -B -c "import sys;sys.path.insert(0,'scripts');import validate;validate.scan_history('HEAD');print('history clean')" 2>&1 | tail -1
grep -n "validate.py" .github/workflows/research.yml
