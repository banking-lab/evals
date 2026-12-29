# Evaluation methodology

Choose a decision before choosing a framework. For example, should review-specification be enabled by default for a first review of a draft?

| Question | Evidence | Limit |
|---|---|---|
| Can the framework read the skill? | NVIDIA schema report | No agent behavior observed |
| Does the scorer distinguish these answers? | Inspect per-case controls | Only the tested outputs are covered |
| Does the skill help? | Matched behavioral trials | Applies to the measured tasks and settings |

## First proposed benchmark

Create new fictional drafts with boundary errors, repeated postings or missing evidence. Pair each with a correct draft of similar length. Give both arms the same reference rules. Use neutral IDs that reveal no expected outcome. Keep public worked examples out of the comparison set.

Require the reviewer to identify the disputed clause, supporting rule and consequence. A correct label with invented evidence is insufficient. Decide how to grade equivalent wording before running. Include a case where the correct conclusion is uncertainty.

Compare detection on defective drafts and false alarms on clean drafts separately. A reviewer who flags every draft can have perfect detection and still waste time. See the [protocol](Experiment-Protocol.md) and [grading standards](Grading-Standards.md).
