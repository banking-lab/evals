# NVIDIA SkillEvaluator

Use the installed Tier 1 schema check to inspect a single skill. Run from the evals root after `make setup`.

```sh
make skill
BRAIN_REF=HEAD SKILL=verify-sources make skill
```

The default is review-specification at the revision pinned in [check.sh](../../frameworks/nvidia/check.sh). Use a full standalone clone at `../brain` with the standard GitHub HTTPS or SSH origin for banking-lab/brain. Path overrides, symlinks and linked worktrees are refused. BRAIN_REF accepts HEAD or a full lowercase commit ID containing the pinned revision in its history. For reproducibility rerun with BRAIN_REF set to the printed commit. A missing file means the selected revision lacks that skill. A shallow clone or a missing commit is refused with the command that fetches it. Uncommitted changes are excluded.

Open skillevaluator-tier1.html in the printed report directory. The JSON file beside it is the machine-readable record. Report failed checks separately from advisory warnings. Only SKILL.md is staged. Linked files, execution, model judgments and publication eligibility are outside this check.

For a skill-effectiveness question use the [paired plan](../Experiment-Protocol.md). [NVIDIA’s behavioral experiments](https://docs.nvidia.com/skills/skillevaluator/tier3-experiments) are a future integration. Do not stage answer keys or allow the baseline to discover the treatment through a parent directory.
