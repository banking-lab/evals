# Banking Lab evaluations

Measure how agents research, build and operate Banking Lab. The first benchmark concerns specification review. It works before a bank exists.

## Run locally

Use Git, make, uv and a sibling checkout of the private brain. From this repository run

```sh
make setup
make check
```

Setup installs locked dependencies into a separate Python 3.13 environment under each framework. The checks use no API key, real model or running bank. The two checks are independent.

| Command | What it measures | Local output |
|---|---|---|
| `make skill` | [NVIDIA SkillEvaluator](https://docs.nvidia.com/skills/skillevaluator/) Tier 1 schema checks on the committed review-specification SKILL.md only | runs/nvidia under the brain revision |
| `make controls` | [Inspect AI](https://inspect.aisi.org.uk/scorers) exact scoring of two scripted reviewers on four synthetic examples | runs/inspect |
| `make check` | Both checks, stopping on a failure | Both locations |

The skill check defaults to brain commit 4c17017e672965f95253c5103e728252fe9d2852. Set BRAIN to another clone path or run `BRAIN_REF=HEAD make skill` to check its latest commit. Uncommitted edits are excluded. Only the skill text enters a temporary folder. This does not exercise its linked documents, follow its instructions or measure effectiveness.

## What a pass means

[Four synthetic cases](benchmarks/spec-review/cases.json) cover an inclusive boundary, duplicate posting, an unsupported conclusion and a correct draft. The known answers must score 4/4. A reviewer that accepts every draft must score 1/4 and pass only the correct draft. The runner verifies case IDs and individual verdicts. These public controls check the scorer plumbing. They are unsuitable for ranking models.

## First proposed experiment

Does the review skill help an agent find the exact defect without raising false alarms?

1. Prepare new synthetic drafts with one controlled change each and matched clean examples. Keep targets and mutation descriptions outside the candidate workspace.
2. Freeze the model, task, tools, reference documents, budgets and repetitions. Expose the same references to both groups. Explicitly select the skill in one group and withhold the skill and its instructions in the other. Check for leakage via startup files and parent directories.
3. Require a defect location and supporting evidence. Check each finding against independent expectations. Record misses, false alarms on clean drafts, incomplete evidence, time and cost separately.
4. Verify isolation, review the trial manifest and agree on spending before real trials. Start with one framework for paired trials. Compare results across frameworks only after establishing equivalent inputs and scoring.

Future implementation benchmarks can give a builder an approved specification and score the resulting artifact using independent tests. For banking operations the independent judge verifies financial effects. This repository owns the experiments and comparison reports.

Add Promptfoo when testing a regression across prompt or harness versions. Add Harbor when tasks require disposable environments. Install upstream projects as dependencies. Keep any upstream contribution clones outside this repository.
