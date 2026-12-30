# Evaluation of Brain PR 145

- **Date:** 2026-12-30. **Model run:** none. The texts were read, not tried.
- **Pull request:** [brain PR 145](https://github.com/banking-lab/brain/pull/145), Brain's answer to [our evaluation of PR 135](../2026-12-30-brain-pr-135/README.md)
- **Brain commits:** [`a55a53fcbdf69544f19d960e284df8c26de4a373`](https://github.com/banking-lab/brain/commit/a55a53fcbdf69544f19d960e284df8c26de4a373) (before), [`662cfa01d86e1bae449b363ef924c19b188e20b2`](https://github.com/banking-lab/brain/commit/662cfa01d86e1bae449b363ef924c19b188e20b2). The walk itself was made at [`01509e16203e598f960ad2c1e383bfb254d016c8`](https://github.com/banking-lab/brain/commit/01509e16203e598f960ad2c1e383bfb254d016c8).

## Verdict

No reason to revert.

| Brain's question | Answer |
|---|---|
| 1. Can another reader repeat the walk from its line and from Outside-Events-Walk? | **Mostly.** The instruction that the reader followed is not the one that the note names |
| 2. Does the party-by-party text find more than the old words? | **Probably.** This walk does not prove it |

## 1. Repeating the walk

The line and the note give the date, the reader, the commit, the starting facts, the order of the parties, the events with something missing and their nearest rules, and where the walk stopped. We looked up six of the events that a draft is said to cover, at the commit of the walk: a found login, an account opened in somebody else's name, a freeze that was a mistake, a holiday added late, an identity provider that fails or is replaced, and a new Moroccan exchange rule while a payment waits. A rule exists for each.

Two things stand in the way:

1. **The note names the wrong instruction.** It says that the reader followed step 1 of the method at `01509e1`. That commit still holds the old words, "what comes without notice". Brain's findings log says that the reader followed the wider text and had a longer list of parties than the text named. Somebody who repeats the walk from the note uses the old words. Suggestion: put the exact instruction and list of parties into the note.
2. **The covered events name no rule.** The table of missing points names the nearest rule for each event, the list of covered events does not. A second reader cannot tell whether they reached the same rule. Suggestion: name it for each, starting with the seven events marked as judged from the row of the rule only.

## 2. Old and new words

- **What the old words miss by their meaning:** changes that are announced. Two of the 14 rows are of this kind, a new version of the rules, hours or terms, and the end of support for a release.
- **What the new list of parties adds:** people who are no customers. Four of the gaps came from them, by Brain's own account.
- **What is not shown:** nobody has followed the old words on the same facts. Brain says so itself.
- **Parties that are still missing from step 1:** the scheme, former customers, heirs and agents. The walk used all of them, and the scheme led to its most important finding. Our own suggestion in the report on PR 135 left them out too.

## 3. The map and the queue

The three states and the two rows for leaving a service and for the account at FR are right, and question 75 now names the case at MA. Two of the new tasks are narrower than the walk:

- `account-at-fr-ends` speaks of the account of MA only. The walk and the map also name BE.
- `fault-notice` does not mention the end of support for a release, which the walk sends there.

## Checks run

Brain's note links and research check pass at `662cfa0`, and its hosted audit passed there. The queue has 81 tasks, three more than before.

## Limits

- One evaluator read the texts, the same one who suggested part of the new step.
- We had read the results before we looked at the walk again. This was a check of the record and not an independent second walk.
- Only six of the covered events were looked up.
