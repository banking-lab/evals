# Banking Lab evaluations

This repository checks the structure of Banking Lab skills and tests the grading logic for specification review. Both checks run locally without a bank, model credentials or paid calls. Live Claude Code and Codex comparisons are still planned.

## Project scope

Both [brain](https://github.com/banking-lab/brain) and evals are public. This project evaluates Banking Lab only. Public specifications may be visible to agents, so use fresh held-out tasks and separate answer keys for blind trials.

## First run

Use Git, make and uv. The only supported repository target is banking-lab/brain. For NVIDIA checks, place a full standalone clone at `../brain`. Without brain access, run `make setup`, then `make docs controls challenge` for the self-contained checks. Run from the evals directory.

```sh
make setup
make check
```

Setup installs the locked packages into separate Python 3.13 environments. Run it again when a lockfile changes. The combined check stops at the first failed command. Run a specific command below to isolate a failure.

| Command | Expected result |
|---|---|
| `make skill` | NVIDIA checks review-specification at a pinned brain commit and prints a local report directory. Warnings can accompany a pass. |
| `BRAIN_REF=HEAD SKILL=verify-sources make skill` | Check another skill at the current committed brain revision. Replace verify-sources with any committed skill directory name. |
| `make controls` | Inspect prints four correct grades for known answers and one correct grade for the always-agree reviewer. |
| `make challenge` | Eight altered copies of the Inspect fixture must be rejected. Synthetic checkers and altered cases challenge the draft scorer, and broken copies challenge the check of [tool findings](docs/Upstream/README.md). Made-up runs challenge the [grader for draft reviews](docs/Review-Trials.md). |
| `make benchmark` | Two pinned Brain draft checkers must match their recorded results, including known misses and false alarms. |
| `make candidate` | The same, plus the lifecycle checker and its later revision. |
| `make trials` | Scripted hostile agents challenge the [isolated trial runner](docs/Frameworks/Trial-Runner.md). Needs local Docker and the Brain clone. |
| `make live` | A scripted model tries to leave the [locked model connection](docs/Frameworks/Trial-Runner.md#run-a-model-on-a-subscription). Needs local Docker and npm. |
| `make pilot` | Scripted agents try to game the [pilot grader](docs/Pilot-Grading.md). Needs local Docker. |
| `make docs` | Verify shared instructions, skill pointers and local Markdown links, and that every [finding on a tool](docs/Upstream/README.md) is complete and listed. |

NVIDIA reports stay in runs/nvidia and Inspect logs in runs/inspect. Git ignores both. A schema pass says nothing about whether the skill improves a review.

## Work with an agent

Open this repository and ask, for example, “Read AGENTS.md and START.md, then check review-specification and design a paired experiment to measure its effect.” The [workflow table](AGENTS.md#choose-a-workflow) links to the seven portable skills. [START.md](START.md) records what works today.

## Guides

- [Evaluation log](docs/Evaluation-Log.md) lists every evaluation, its result and what Brain changed.
- [Architecture](docs/Architecture.md) explains what each repository owns.
- [Evaluation methodology](docs/Evaluation-Methodology.md) explains how to choose cases.
- [Experiment protocol](docs/Experiment-Protocol.md) defines a paired comparison and its prerequisites.
- [Pilot grading](docs/Pilot-Grading.md) explains which pilot measures code can grade and which it cannot.
- [Trials of draft reviews](docs/Review-Trials.md) explains the grader for planted contradictions, the first trial and the plan for a harder one.
- [Grading standards](docs/Grading-Standards.md) distinguish failure, uncertainty and invalid runs.
- Installed tools include [NVIDIA SkillEvaluator](docs/Frameworks/NVIDIA-SkillEvaluator.md) and [Inspect AI](docs/Frameworks/Inspect-AI.md).
- The [trial runner](docs/Frameworks/Trial-Runner.md) isolates scripted agents in containers.
- [Findings on open-source tools](docs/Upstream/README.md) lists what we found in them, ready to test and report.
- [Promptfoo](docs/Frameworks/Promptfoo.md) is a possible future integration. [Harbor](docs/Frameworks/Harbor.md) was tried and not adopted for our trials.

## Continuous checks

On pull requests and main pushes, [GitHub Actions](.github/workflows/offline.yml) runs setup, checks, the grader challenge, the trial runner checks and the [draft review benchmark](benchmarks/draft-review/README.md) on a standard Linux runner with read-only repository access. You can also run it manually after merge. Dependency installation needs network access. The controls require no model keys or paid inference. CI uses a pinned public brain snapshot so a moving branch cannot silently change the cases.
