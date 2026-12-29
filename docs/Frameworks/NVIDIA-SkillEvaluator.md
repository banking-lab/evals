# NVIDIA SkillEvaluator

Use the installed Tier 1 schema check to inspect a single skill. Run from the evals root after `make setup`.

```sh
make skill
git -C ../brain ls-tree -r --name-only HEAD .agents/skills | grep '/SKILL.md$'
BRAIN_REF=HEAD SKILL=verify-sources make skill
```

The default is review-specification at the revision pinned in [check.sh](../../frameworks/nvidia/check.sh). HEAD means the selected brain checkout’s current commit. To use another checkout set BRAIN to its absolute path. For reproducibility rerun with BRAIN_REF set to the printed commit. A missing file means the selected revision lacks that skill or the checkout lacks that history. Uncommitted changes are excluded.

Open skillevaluator-tier1.html in the printed report directory. The JSON file beside it is the machine-readable record. Report failed checks separately from advisory warnings. Only SKILL.md is staged. Linked files, execution, model judgments and publication eligibility are outside this check.

For a skill-effectiveness question use the [paired plan](../Experiment-Protocol.md). [NVIDIA’s behavioral experiments](https://docs.nvidia.com/skills/skillevaluator/tier3-experiments) are a future integration. Do not stage answer keys or allow the baseline to discover the treatment through a parent directory.
