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

## Make a case hard but fair

Three trials of Brain skills found nothing to compare, because the agent made almost no mistake without the skill. The cases of the first two asked for one thing, in the words of the rule, and gave one yes or no each. A case has to be hard for the right reason.

| Makes a case hard and keeps it fair | Makes it hard and unfair |
|---|---|
| The answer stands in another note than the one that the topic suggests | The answer stands nowhere, or only the side with the skill can see it |
| The case says it in other words than the rule | The case can be read in two ways |
| One task holds several independent points, and nothing says how many | The task hides what the agent has to hand in |
| Some parts look wrong and are right | The key punishes a reasonable reading |
| The place to search is as large as in real work | Time or turns run out before a careful agent can finish |

Check fairness before any run, without the agent that will be tested:

1. Write the approved sentence that decides each point into the key. A program tests that every arm sees it, and that the case does not name the rule.
2. Give an independent reader the clause and that sentence, mixed with parts that only look wrong, and no key. If the reader cannot decide from these words, correct the case or the quote.
3. Ask the same reader what else is wrong in the case, because an unplanned mistake spoils the count.
4. Let a script without understanding do the task. What it scores is worth nothing.

The third trial followed this table and these checks, and [Sonnet still found 12 of 12](../results/2026-12-31-review-specification-trial/README.md). It chose the right notes, mostly by their file names, and read them. So the table makes a case less trivial, not hard. Size may matter more: a long change with one mistake, or a mistake that a real review missed. We have not tested that.

These checks show that a case is fair and that a word search does not solve it. Only a few runs without the skill show whether it is hard for the agent. Decide beforehand when to stop, and never pick cases for the comparison because the agent failed on them.

## Ask whether the plan can show anything

Calculate this before you write cases. `python3 frameworks/trials/findings.py power DRAFTS POINTS REPEATS WITHOUT WITH` gives the share of imagined trials in which a real improvement would pass our rule, a chance of at most 5%.

| Plan | Runs | From 30% to 60% found | From 30% to 80% found |
|---|---:|---:|---:|
| 10 cases with one yes or no each | 20 | 8% | 32% |
| 12 drafts with three points each | 24 | 60% | 98% |

The first row is what we had planned for manage-product. It would have missed most real improvements, even with harder cases. Several points in one draft cost no extra run. The draft stays the unit of comparison, because its points are not independent. The calculation assumes that points differ in difficulty and that nothing else ties the points of one draft together, so read it as a rough guide.
