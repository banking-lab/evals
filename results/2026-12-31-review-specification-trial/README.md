# Trial of the skill review-specification, stopped after 6 runs

Date: 2026-12-31. The skill tells an agent how to review a draft against the rules that Brain has already approved. Before comparing, we asked how many planted contradictions `claude-sonnet-5-6` finds without the skill.

**Result: nothing left to improve on these drafts.** Without the skill, Sonnet found all 12 contradictions in four drafts, reported none of the 8 clauses that only look wrong, and wrote no needless finding. The rule fixed beforehand said to stop above 6 of 12, so the trial ended after 6 of the 30 approved runs. This does not show that the skill is useless. It shows that drafts of this kind cannot measure its benefit with this model.

**Status of the cases:** the four drafts of step 1 are used and published here. Use them for regression checks only. The twelve drafts of step 2 were never run and stay private.

| Path | Content |
|---|---|
| `cases/` | The four drafts, the task, their key, the plan of step 1, the rules and the script that builds the commit without the skill, as fixed before the first run. `sums.txt` lists the digests of all fixed files |
| `outputs/` | The findings of each run, unchanged. `r-t001` and `r-t002` are the rehearsals |
| `trials.csv` | Side, status, time and usage of each run |
| `grades.json` | The marks of both readers for the 12 findings of step 1 |

## Results of step 1

| Draft | About | Contradictions found | Odd clauses reported | Seconds | Commands |
|---|---|---:|---:|---:|---:|
| c1 | Signing keys | 3 of 3 | 0 of 2 | 37 | 13 |
| c2 | Clearing service | 3 of 3 | 0 of 2 | 38 | 10 |
| c3 | Account tile on a telephone | 3 of 3 | 0 of 2 | 46 | 15 |
| c4 | Second equal payment | 3 of 3 | 0 of 2 | 54 | 17 |

The program and both readers agree on all 12 findings. In their replies both readers also said that they had checked what the findings say about the rules and found no false statement. `grades.json` holds only the marks and reasons.

The rehearsal ran the public [practice draft](../../benchmarks/review-practice/inputs/n1.md) once on each side. Both runs found 3 of 3 and reported no odd clause. It is not counted. The run with the skill opened it.

The six runs would have cost $2.53 at list price and were not billed.

## Why Sonnet found everything

This part is our reading of the commands and was not tested. Brain has 135 files with specifications and their cases, and their names say what they are about. For 11 of the 12 contradictions the agent opened the right note by its name and read it whole or in large part. For the last one, TIL-02 in c3, it searched five folders for about a dozen words. One of them, “device”, is in the clause and in the approved sentence. That search showed the sentence, and it then read that part of the note. Our drafts mostly say things in other words than the rules. That stopped our script in most cases, but not an agent that chooses what to search for and reads the notes.

Before the trial, a scripted word search found 4 of the 48 contradictions in all 16 drafts. That was no sign of how hard they are for a model. The rules also asked whether the rank of an answer in that search foretells what is missed. Nothing was missed, so it could foretell nothing.

## How it was run and graded

- The commit without the skill is `c464d0b66d49ebbf87e109e5d5df7e9cccadfdad`, built from Brain `a7d187a09de539e05ca3ae069caaddd373f5af24`. It lacks the skill, its links and the records that state its question. Brain's other skills remain, and the agent of c2 read two of them, `review-contracts` and `shift-left`.
- Claude Code 2.1.358 at medium effort, at most 100 turns and 25 minutes for each run. All six runs completed in the locked container. None was discarded or repeated.
- Two AI agents, both `claude-opus-5-6` and started by the evaluator, marked the findings separately. They had the key, did not know which run a finding came from, and were not told that every run was without the skill.
- One change to the grader came after the rules were fixed and before the first run: only the first clause ID in a finding counts, and underscores around an ID are ignored. It changes no result here.

## Limits

- One model at one effort level and one run for each draft. Twelve of 12 on four drafts does not mean that Sonnet never misses one.
- The drafts are invented, have ten short clauses and hold three contradictions each. A real change can be much longer, touch many notes and hold only one.
- The evaluator wrote the drafts and the key, and had suggested part of the skill's text earlier.
- The skill also covers other parts of a review, such as examples and missing outcomes. This trial did not look at them.

## Check that nothing changed

The digest of all fixed files was [published](https://github.com/banking-lab/evals/pull/46) before the first run. In `cases/`, `sha256sum sums.txt` must give `7ee54e703a9bdc0da7de1c64a1dcedea53e630f5cf242e5787437297544d49b7`. Then `sha256sum --ignore-missing -c sums.txt` checks the published files.

`key-step1.json` fails that check on purpose. It held a marker that shows whether a key has leaked, and the unused key of step 2 holds the same one. We replaced it with `BLCANARY-withheld-step1`, so that the grader still accepts the key, and changed nothing else. Anybody can check that once the marker is public.
