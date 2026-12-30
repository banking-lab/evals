# Brain PR 164, the faster report

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 164](https://github.com/banking-lab/brain/pull/164), merged
- **Brain commits:** `49bc3151b642680c5365b7935bea1d349436c4f7` (before) and `7349d5863f772817a7e734fe905c01a15612d117`. For the time also `1682523332163a680769e94fdea8840c03e0d9ec`, an older main that Brain measured
- **Method:** both ways of counting on Brain's own notes and on random changes of the fixture of Brain's public test, timings on a machine with four cores, and the durations of Brain's hosted checks

`scripts/research.py` prints how many rules are ready. It used to work this out for every rule. Now it asks only about rules that an approval line in the decision log names.

## Verdict

No reason to revert, and no change needed.

| Brain's question | Answer |
|---|---|
| 1. Is the count ever different from asking every rule? | **No difference found** |
| 2. Is an error now hidden that the full count used to show? | **None found.** One small loss, by reading |
| 3. Is the report that fast here, and is the hosted check shorter? | **Yes**, but most of the gain in the hosted check is not from this change alone |

## 1. The count

On Brain's notes both ways give the same 16 of 490 rules. In 4,026 random variations that reach the count they also agree, and 1,033 of these had at least one passing rule. The variations changed approval and review lines (spaces, tabs, other line ends, capitals, repeats, withdrawn, inside a code block) and single words or whole files of the notes.

The code explains it. A rule passes only if the log holds its exact approval line, and the short way asks about every line that starts that way. This holds as long as a rule ID contains no space, which its pattern ensures.

## 2. Hidden errors

In the 4,026 variations the full count never added an error and never crashed. In 557 more, an error in the notes was found before the count, as before. In 217 the notes could not be read at all, with either way.

By reading, one thing is lost. A fault in the script that affects only rules without an approval line would have stopped the default report. Now it shows only with `--ready` or `--status` for such a rule. Our first message to Brain named `--review` instead of `--status`.

## 3. Time

| Where | Before | After |
|---|---|---|
| Report at `1682523`, with only this change added | 166 s | 6 s |
| Report at the direct parent `49bc315` | 27 to 30 s | 6 to 8 s |
| Main step of the hosted check on main, one run each | 169 s | 116 s |
| The same step in recent successful runs, median | 208 s (39 runs) | 115 s (6 runs) |

The output was the same in both comparisons of the report. Brain's numbers, 163 and about 6 seconds, hold. Other changes had already saved most of the time before this one was merged. The hosted runs differ in many other ways, and those without the change took between 120 and 296 seconds. From the second row we expect this change to save about 20 seconds of a hosted check at today's size.

All 261 tests pass here at the merged commit.

## Limits

- The random variations use a small made-up vault with two rules. They cannot prove that no difference exists. The argument from the code covers more.
- The report was timed two or three times at the last two commits and once at the older one.
- The variations were written by one evaluator after reading the code.
