---
name: run-experiment
description: Run Banking Lab offline checks or execute an existing authorized experiment from its manifest.
---

# Run experiment

Read [AGENTS.md](../../../AGENTS.md) first.

Read the [experiment protocol](../../../docs/Experiment-Protocol.md) and identify the requested run type. For a local setup check use make setup and make check from the repository root. To isolate a failing check use make skill or make controls. Capture exit status and new artifacts, including any partial failure.

For behavioral work confirm that a real adapter and approved manifest exist. Validate isolation and budgets before dispatch. Add a pending entry to the [evaluation log](../../../docs/Evaluation-Log.md#add-an-entry) before the first trial. Preserve every failed attempt, rerun only under the declared retry policy, and stop at the declared limits. Report executed commands, revisions, results and anything that did not run.
