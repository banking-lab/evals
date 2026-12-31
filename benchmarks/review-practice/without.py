"""Build the 'without' commit: BASE minus the skill review-specification and the text that names or describes it.
Usage: without.py BRAIN_CLONE COMMIT. Writes loose objects only."""
import os, subprocess, sys, tempfile
R, base = sys.argv[1:3]
who = dict(NAME='evals', EMAIL='evals@example.invalid', DATE='2026-12-31T00:00:00Z')
env = dict(os.environ, GIT_INDEX_FILE=tempfile.mktemp(), **{f'GIT_{r}_{k}': v for r in ('AUTHOR', 'COMMITTER') for k, v in who.items()})
def g(*a, i=None): return subprocess.run(['git', '-C', R, *a], input=i, capture_output=True, text=True, check=True, env=env).stdout
def edit(path, cuts):
    text = g('show', f'{base}:{path}')
    for old, new in cuts:
        assert text.count(old) == 1, (path, old[:60], text.count(old)); text = text.replace(old, new)
    blob = g('hash-object', '-w', '--stdin', i=text).strip(); g('update-index', '--cacheinfo', f'100644,{blob},{path}')
g('read-tree', base)
g('update-index', '--force-remove', '.agents/skills/review-specification/SKILL.md')
edit('scripts/research.py', [('extract-business-rules review-specification analyze-gaps', 'extract-business-rules analyze-gaps')])
edit('09-Research-Governance/Research-Methodology.md', [('[Review the specification](../.agents/skills/review-specification/SKILL.md) and [analyze gaps]', '[Analyze gaps]')])
log = '09-Research-Governance/Harness-Findings.md'
lines = [l for l in g('show', f'{base}:{log}').splitlines(True) if 'review-specification' in l]
assert len(lines) == 5, len(lines)
edit(log, [(l, '') for l in lines])
tree = g('write-tree').strip()
print(g('commit-tree', tree, '-p', base, '-m', 'Evaluation only: without review-specification').strip())
