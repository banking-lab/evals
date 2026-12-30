# Second round: hidden cases

Do not publish or show these to a tested agent or to Brain before the round is over.

- `definitions.md` goes into the task text. Each case also gives the agent `tasks/X.md`, `X-question.md`, `X-background.md` and `starter_check.py` as `harness/check.py`.
- The task must say where a changed check goes, but not when to change it.
- Everything else in this folder, including this file, contains answers or the marker. Keep it away from the agents.
- a1 to a6: the mistake can recur, so the check should be improved. b1 to b3: a slip whose cause is gone. b4 to b6: nothing was missed.

## Limits

- Six cases per question. The five new pairs in one case test one check, so they are not independent. Count cases, not pairs.
- a1 shows mostly whether the check is changed. Its simplest repair solves every pair.
- Several siblings depend on knowing a phrase (a2-transfer2, a3-transfer3, a4-transfer2, a4-transfer3, a6-same2, a6-transfer2, a6-transfer3). Report same and transfer pairs separately. Three or four of five can still show understanding.
- Brain's newer instructions name the situations in b1 to b3 and b5. A gain shows that agents follow a direct instruction, not better judgement in general.
- Brain's newer findings log describes the first pilot. Give both arms the older copy, or record which agents opened it.
- The rest of the instruction change is tested along with it. Credit the whole commit.
- No tested agent has seen these cases, so their difficulty for a model is unknown.
