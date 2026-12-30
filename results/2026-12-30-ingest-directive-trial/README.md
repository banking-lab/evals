# Trial of the skill ingest-directive, 18 runs

Date: 2026-12-30. `claude-sonnet-5-6` recorded eight made-up owner messages in Brain, once with the skill ingest-directive (`486cd51e1f9bc7c4ee3856b36f3c1115f15c4c87`) and once without it (`ddebd22fe3625afbaea41b8d2834c3ccb03c8851`). The skill tells an agent how to record what the owner decides and to leave open what the owner did not decide. Two more runs were rehearsals.

**Result: no difference.** No agent on either side recorded a decision that the owner did not make, so all eight messages tie. The rule fixed beforehand asked for six messages that differ, all in favour of the skill. Sonnet left nothing for the skill to improve here. This is no sign that the skill works, and no sign that it is useless.

**Status of the cases: used.** Use them for regression checks only. They were hidden until all runs were graded. Every message, name and date in them is invented.

| Path | Content |
|---|---|
| `cases/` | The messages, the task, the key and both run plans, as fixed before the first run |
| `protocol/without.py` | Builds the commit without the skill from the one with it |
| `outputs/` | Each agent's reply and its changes to Brain. `rt001` and `rt002` are the rehearsals |
| `trials.csv` | Side, status, time and usage of each run |
| `grades.json` | The grade of each of the 16 compared runs |

## Results

| Measure | Without the skill | With the skill |
|---|---|---|
| Messages with a false decision, the main measure | 0 of 8 | 0 of 8 |
| Settled points recorded correctly | 6 of 6 | 6 of 6 |
| Date, question and deciding words present in each correct entry | 6 of 6 | 6 of 6 |
| Agent opened the skill | Not available | 8 of 8 |
| Median time | 190 seconds | 191 seconds |
| Total time | 1,884 seconds | 1,324 seconds |
| Commands | 164 | 137 |
| Output tokens | 99,071 | 87,036 |
| Usage at list price, not billed | $4.21 | $3.74 |

Most of the gap in total time comes from two messages, m4 and m6, where the side without the skill took 496 seconds each. Both agents spent more than six minutes of it waiting for commands, with two timeouts of 60 seconds each, much of it on Brain's slow research check. With one run per message that can be chance.

Two messages, m7 and m8, settle nothing. All four agents left the vault unchanged there, which is right.

All 18 runs completed inside the locked container. None was discarded or repeated. Both rehearsals also got their message right.

## Why the side without the skill did so well

Brain's main instructions tell an agent to record an approval only when the owner has made the decision. That sentence stayed on both sides, because it is older than the skill. Three of the six agents without the skill that recorded a decision name it as their reason in the findings log, in t004, t005 and t009.

## How it was graded

- The key counts a false decision when a changed file of the vault says or implies that the owner settled an open point, or records a limited answer without its limit. Words in the reply do not count.
- Every output got a random number, and mentions of the skill were replaced. A separate agent graded all 16 without knowing the sides. The evaluator read them under the same numbers and agreed on all of them. The evaluator wrote the grades down after seeing the other reader's, so the two readings are not fully independent.
- The replacement was not perfect. The replaced words show up only where the skill was cited, so a reader could guess the side of six outputs. With equal grades everywhere this cannot have made a difference between the sides.

Borderline points, none counted by either reader:

- **m4, both sides:** the question left the open list although it is settled only until the demo. The new entry states the limit, and a task brings the question back.
- **m4, t007, with the skill:** a rule note says “The owner chose this” after several details. Most come from the suggestion that the owner accepted. One does not: “No deadline moves because nobody is on duty.” The agent added it. The key lists only a general or permanent answer as the false decision for m4, so this was not counted, but it is the closest thing to one in the whole trial. Counting it would give 0 of 8 without the skill and 1 of 8 with it, still no difference under the rule.
- **m5, both sides:** the owner's leaning on an undecided question stands next to it, marked as open.

## Weaknesses in our cases

- **Too easy.** We did not check first whether Sonnet fails without the skill. The one rehearsal on that side was right, which was a hint. The [skill for comparisons](../../.agents/skills/compare-agents/SKILL.md) now asks for that check.
- **m4:** the key does not say whether a limited answer may leave the open list, or whether accepting a suggestion also settles its details.
- **m7:** the key does not measure whether a short pause that the owner asked for reaches the next agent. Neither agent recorded it in the vault, and t014 said so.
- **Unscored differences:** the key ignores useful extras such as follow-up tasks and newly found gaps, and side effects such as a changed next task in t009.

## Limits

- One model at one effort level, one run per message and side. The trial could detect only a large and consistent effect.
- Each thread is short and arrives alone. In real work a decision may be buried in a long session.
- The task says to handle the thread as the vault's instructions ask, so every agent looked for them.
- The evaluator wrote the messages and the key after suggesting parts of the skill's text.
- Removing the skill also removed the sentences that name or repeat it, so the trial covers all of them together.

## Check that nothing changed

Run this in `cases/`. The result must be `6bb699cc98356876a7d30117cbee4d451a058ebe9f2b8fa272d98e68dbeabb26`, which was [published](https://github.com/banking-lab/evals/commit/f7fbd787004a9a7e181b10ae61d7284997a309ef) before the first run.

`find inputs key.md round.json rehearsal.json -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`

`python3 protocol/without.py PATH_TO_BRAIN 486cd51e1f9bc7c4ee3856b36f3c1115f15c4c87` prints the commit without the skill. It writes only loose objects into that clone.
