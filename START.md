# Session handoff

Read [AGENTS.md](AGENTS.md) and [README.md](README.md). Use the workflow table in AGENTS.md to choose the relevant skill. For clients without automatic instruction discovery, start with this request.

> Read AGENTS.md and START.md. Evaluate the committed verify-sources skill at the current brain HEAD. Report the exact revision, warnings, report location and what remains unmeasured.

## 2026-12-30

The [evaluation log](docs/Evaluation-Log.md) lists past and pending evaluations.

Repository evaluations are limited to Banking Lab. Only the fixed brain adapter is enabled. Without that sibling clone, use the self-contained checks in README.md.

NVIDIA schema checks and Inspect scripted controls run locally. The seven skills are workflows for the evaluator. They do not belong in the candidate workspace. Promptfoo is a design note only. Harbor was tried and not adopted. The [comparison](results/2026-12-30-open-source-runners/README.md) suggested Inspect AI for the containers of the trial runner. We [built and tested that](results/2026-12-30-inspect-runner/README.md). It fails three hostile checks that ours passes, saves little code and is slower, so the advice is to keep our own runner. The owner has not decided yet.

[Findings on the open-source tools](docs/Upstream/README.md) wait there for the owner to test and report. A scheduled task of the evals project follows the track-upstream skill every Monday and rechecks them.

Next proposed work is a [paired specification review experiment](docs/Experiment-Protocol.md). Consult the sibling brain’s Agent-Evaluation note for trial constraints. The [trial runner](docs/Frameworks/Trial-Runner.md) isolates and grades scripted agents. Run `make trials` with local Docker. It can give each arm its own pinned Brain commit. The [pilot grader](docs/Pilot-Grading.md) reruns an agent's improved check on hidden sibling drafts. Its practice cases are public and cannot be used in the pilot. Four of the six [protected cases](docs/Pilot-Grading.md#protected-cases) have been used and are public in [results](results/README.md). Two remain hidden. Later rounds need new cases. The [model connection](docs/Frameworks/Trial-Runner.md#run-a-model-on-a-subscription) locks an agent to one tool and records every command outside the container. It worked in a [single trial](docs/Evaluation-Log.md#single-locked-trial) with Haiku. Every run needs the owner's token and approval. Six [setup trials](docs/Pilot-Grading.md#setup-trials-with-real-models) with real models have run on a public case, without the runner. They give no result about Brain. A [first pilot](docs/Pilot-Grading.md#first-pilot) of 24 trials then compared two Brain versions across three models. It ran once per combination and is a signal at most. A [second round](docs/Pilot-Grading.md#second-round) of 48 Haiku trials on twelve new cases found no reliable effect of Brain's direct instruction. Those cases are now used and public in [results](results/2026-12-30-second-round/README.md).

Run `make benchmark` for the two pinned historical checkers, or `make candidate` with brain PR 13 and PR 15 available in the sibling history. See [draft review](benchmarks/draft-review/README.md) for the metrics and limits. Update the pins after a reviewed change to brain.

CI runs `make candidate`, including both historical checkers, the lifecycle checker and its merged revision 26310beb. These are prompt regression checks only. The [draft review benchmark](benchmarks/draft-review/README.md) now includes paraphrases and unrelated uses of cue words, checks every text against every prompt and reports absent prompts separately. A question asked about every draft earns no detections. The lifecycle checker and its revision both detect 1 of 13 paraphrases and misfire on 10 of 12 unrelated texts. The revision also asks four questions about every draft, at 309 words instead of 146 for a neutral draft. These counterexamples are public, so judge any fix on fresh texts too. Keep private cases and paid trials out of this work.
