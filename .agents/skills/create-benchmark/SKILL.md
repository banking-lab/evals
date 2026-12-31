---
name: create-benchmark
description: Build or extend a reproducible Banking Lab benchmark with synthetic cases and independent expected outcomes.
---

# Create benchmark

Read [AGENTS.md](../../../AGENTS.md) first.

Choose the behavior and failure mode using [methodology](../../../docs/Evaluation-Methodology.md). Give the benchmark a stable directory under benchmarks/ and state the decision it informs.

Use [the small control set](../../../benchmarks/spec-review/cases.json) as a format example for exact labels only. Pair every defect with a clean counterpart. Change one fact at a time and assign unique IDs. Write expected observations from the source rule before seeing candidate output.

For a trial with a model follow [Make a case hard but fair](../../../docs/Evaluation-Methodology.md#make-a-case-hard-but-fair), including its four checks before any run.

Document how to stage the input without the target. Supply a runnable check for the new cases and run it explicitly. Existing controls only exercise spec-review. Report the benchmark path, control verdicts and remaining blind spots.
