# Experiment protocol

## Offline checks available today

From the repository root run `make setup` and `make check`. The [NVIDIA](Frameworks/NVIDIA-SkillEvaluator.md) and [Inspect](Frameworks/Inspect-AI.md) guides explain each result. These checks require no model credentials.

## Behavioral trials under development

The [trial runner](Frameworks/Trial-Runner.md) covers fresh workspaces, a frozen roster and reconciliation. Its connection to a real model has worked in a [single trial](Evaluation-Log.md#single-locked-trial). Use this checklist to prepare a plan. A completed plan alone does not authorize a run.

1. Record the question, unit of comparison, benchmark revision, source commits, fixture digests, adapter and grader versions, model settings, tool permissions and prompt versions.
2. Freeze a roster with one row per case, arm and repeat. Record the order, seed support, time and spend limits, retries, exclusions and stopping rule. Agree on cost and data access before dispatch.
3. Create fresh, isolated workspaces from explicitly selected files. Verify that parent instructions, symlinks, caches, logs, credentials and other trials cannot reveal answers. Check that both arms see the same reference documents. Only the treatment receives the selected skill. Confirm whether it actually loaded.
4. Run the controls before and after the batch. Record every attempt, including cancellations, timeouts, retries and missing artifacts. Keep evidence separate from writable candidate files.
5. Reconcile verdicts using [grading standards](Grading-Standards.md). Withhold comparisons if isolation failed, controls disagree or a planned case is unexplained.

## Example plan for one skill

The [first trial of draft reviews](Review-Trials.md#the-plan) is a worked plan. This smaller example shows the parts of one. Before you use its numbers, [calculate what they can show](Evaluation-Methodology.md#ask-whether-the-plan-can-show-anything).

Use one agent and model. Start with three pairs of clean and defective drafts. Run each of the six drafts with and without the skill, twice each, for 24 planned trials. Alternate which arm runs first. Each arm gets a fresh session. Match by draft revision and repeat. Compare the two arms within the same agent before introducing another agent.

A trial record should include run ID, case ID, arm, repeat, attempt, start and end times, outcome, evidence references, usage and reason for exclusion if any. Keep the manifest and outputs under an access-controlled local run directory. Share only reviewed summaries.
