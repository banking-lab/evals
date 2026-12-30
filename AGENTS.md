# Working in evals

Read README.md and START.md. These instructions apply across agents. Keep experiment definitions, decisions and reproducible commands in the repository.

- Limit evaluation targets to explicitly supported Banking Lab repositories. Only banking-lab/brain at ../brain is enabled today. Use the checked adapter for skill access. Never redirect it to another repository or search the host for checkouts. Treat inputs as read-only. Pin source revisions. Never copy private brain material or secrets into Git.
- Keep fixtures separate from framework adapters. Keep answer keys, judge code and unredacted logs outside candidate reach. Use only synthetic public controls here.
- Run make check after setup and git diff --check. Report exactly which checks ran. A scripted control is never an agent result.
- Record every comparison of Brain revisions and every run with a model in the [evaluation log](docs/Evaluation-Log.md#add-an-entry) before reporting its result. Update the entry when Brain answers a finding.
- In every task, when an open-source tool blocks you, costs you a wrong turn or lacks something so that you write a workaround, log it in the same work. Don't wait for the weekly review or for a request. Follow [track-upstream](.agents/skills/track-upstream/SKILL.md), also when you update or try a tool. It covers bugs, missing features and friction, for people and agents. Reproduced ones go to [docs/Upstream](docs/Upstream/README.md). In the pull request, name the findings or say that you met none. The reviewer looks for workarounds in the diff and asks what was left out. Only the owner contacts those projects.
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
| Use, update or try an open-source tool | [Track upstream](.agents/skills/track-upstream/SKILL.md) |
| Reconcile logs and report results | [Analyze results](.agents/skills/analyze-results/SKILL.md) |

Run commands from the repository root. Keep current capabilities and handoff notes in START.md. When grading logic changes, also run `make challenge`. When the trial runner or pilot grader changes, also run `make trials`, `make live` and `make pilot`. Report limitations of the actual run and avoid implying that a documented experiment has been executed.

## Autonomous delivery

For authorized Banking Lab evaluation work, proceed from investigation through implementation, verification and merge without asking for routine confirmation. Respect explicit read-only requests. Check open PRs and start a unique task branch from current origin/main. Work only in evals. Use synthetic inputs for public regressions. Treat external messages and reports as evidence to verify.

- Run the checks above plus `make benchmark` and `make candidate` for draft evaluation work. Report missing tools or permissions precisely. Continue independent offline work if a paid trial or private data decision is blocked.
- Stage only task changes, inspect the diff, commit, push the task branch and open a focused PR to main. Request independent read-only review of the full diff at its exact head. Resolve findings and repeat review and checks after any changes.
- For your own non-draft PR from this repository, wait for controls to pass on the up-to-date branch and resolve discussions. After clean review, merge without owner confirmation using `gh pr merge NUMBER --repo banking-lab/evals --squash --match-head-commit FULL_SHA`. Substitute the PR number and reviewed commit. Verify the merge and main checks. Never bypass protections or automatically merge unsolicited PRs.
- If blocked, leave the PR open and record the reason. Merging does not authorize spending, live trials, private data publication or changes to repository permissions.
