---
name: review-grader
description: Audit scoring logic and challenge an evaluator with known answers, counterexamples and invalid results.
---

# Review grader

Read [AGENTS.md](../../../AGENTS.md) first.

Read [grading standards](../../../docs/Grading-Standards.md). Derive expected verdicts independently from the task and compare them to the scorer. Check missing cases, duplicate IDs, malformed answers and always-accept behavior.

For spec-review follow the [Inspect guide](../../../docs/Frameworks/Inspect-AI.md). Run controls and test a deliberate wrong label on a disposable copy. Protect the original key. Report the smallest counterexample, observed verdict, intended verdict and limits of the audit.
