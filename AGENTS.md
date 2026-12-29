# Working in evals

Read README.md and START.md. These instructions apply across agents. Keep experiment definitions, decisions and reproducible commands in the repository.

- Limit evaluation targets to explicitly supported Banking Lab repositories. Only banking-lab/brain at ../brain is enabled today. Use the checked adapter for skill access. Never redirect it to another repository or search the host for checkouts. Treat inputs as read-only. Pin source revisions. Never copy private brain material or secrets into Git.
- Keep fixtures separate from framework adapters. Keep answer keys, judge code and unredacted logs outside candidate reach. Use only synthetic public controls here.
- Run make check after setup and git diff --check. Report exactly which checks ran. A scripted control is never an agent result.
- Keep local outputs under runs/. Do not initiate paid model calls, publish artifacts or contact upstream projects without authorization.

## Choose a workflow

Read the relevant SKILL.md directly if your client does not discover it. The canonical files live in .agents/skills. The matching .claude/skills entries are relative symlinks. Keep client-specific files as pointers only.

| Request | Workflow |
|---|---|
| Add cases or a new benchmark | [Create a benchmark](.agents/skills/create-benchmark/SKILL.md) |
| Check a skill or measure its effect | [Evaluate a skill](.agents/skills/evaluate-skill/SKILL.md) |
| Design or interpret a matched comparison | [Compare agents](.agents/skills/compare-agents/SKILL.md) |
| Execute checks or a defined trial | [Run an experiment](.agents/skills/run-experiment/SKILL.md) |
| Challenge scoring logic | [Review a grader](.agents/skills/review-grader/SKILL.md) |
| Reconcile logs and report results | [Analyze results](.agents/skills/analyze-results/SKILL.md) |

Run commands from the repository root. Keep current capabilities and handoff notes in START.md. When grading logic changes, also run `make challenge`. Report limitations of the actual run and avoid implying that a documented experiment has been executed.
