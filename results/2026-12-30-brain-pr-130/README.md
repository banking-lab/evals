# Evaluation of Brain PR 130

- **Date:** 2026-12-30. **Model run:** none. The sentence was read and followed by hand, not measured.
- **Pull request:** [brain PR 130](https://github.com/banking-lab/brain/pull/130). We evaluated the sentence that it adds to the skill review-specification, not its rules for restored copies.
- **Brain commits:** [`505c4f4256cf5c9ab454fc42f8c8b7587685c6a1`](https://github.com/banking-lab/brain/commit/505c4f4256cf5c9ab454fc42f8c8b7587685c6a1) (before), [`6345196c20444bdfb159a30204336dabfb18f81c`](https://github.com/banking-lab/brain/commit/6345196c20444bdfb159a30204336dabfb18f81c)

Nothing was written to Brain.

## The sentence

> If the draft says that a fact, a record or a silence may no longer be trusted, search every note for a rule that still draws a conclusion from it, drafts and synonyms included, and say which rule comes first.

## Verdict

No reason to revert. The sentence closes a real gap, because the skill asked for a comparison with reviewed and approved rules only. By our reading it can help a reviewer who does not know the example. Some needless reports are likely, and clearer wording can reduce them. Whether a reviewer really finds more, and how many reports are needless, only a trial can show. We do not think that this question deserves a round of its own.

## Does it help somebody who does not know the example?

**It points at the right place.** The two rules that caused the double payment stood in drafts, which the paragraph did not cover before. In the text before the correction the first one is easy to find, because it speaks of a "restored book". The second says "If the system does not hold it", after a sentence on the time when the system is back. That one needs the hint on synonyms.

**Brain's own check supports it.** With the sentence Brain also found the restart rules in Message-Contracts and Customer-Accounts, and rightly passed the one in Clearing-Settlement, where nothing was lost. That check was made by the author of the sentence.

**We followed it on two other passages of Brain:**

| Passage | What the search gave |
|---|---|
| Lost-Logins: an address or telephone number that was changed while a thief may have had the login is not used | We searched for "address", "telephone number", "e-mail", "safe way" and "contact data" and read about 30 sentences in other notes. No conflict. Lost-Logins already says how texts under other rules are delivered |
| Bank-Installation: messages received since a key was stolen are isolated until they are confirmed | **A small open point,** see below |

**The open point on the stolen key.** A false refusal may already have lifted a hold or given money back before the theft is reported. Much of this is settled: the entry stays, a later contradiction goes to REC-07, and nothing is debited automatically. Two things are not clear:

- The passage does not say whether it covers a refusal that was already acted on. Read literally, such a refusal is isolated and checked, because it moved no money. What that changes for a hold that is already lifted is not said.
- If the payment turns out to be settled, UNF-06 leads to the payer or to a loss. It does not name a refusal under INS-06 or REC-04 as an earlier cause. EXC-13 may still set a day for the decision.

So the sentence led to something on a passage for which it was not written. This is one small case, found by an evaluator who had read the background.

**Three things could be clearer:**

1. **When it applies.** "May no longer be trusted" fits a restored copy. It is open whether it also covers a draft that says "silence proves nothing", which is common in Brain's rules.
2. **Who says which rule comes first.** For approved and reviewed rules the next two sentences answer this. For two drafts it stays open whether the reviewer decides or only reports that the text does not.
3. **"Synonyms" has no example.** The rule that is hard to find often shares no word with the draft. "Missing", "not there", "does not hold it" and "no booking" would show what is meant.

## Does it cause false reports?

**Some are likely, for three reasons:**

- **Rules that are already safe.** Many rules answer a missing or unreadable record with REVIEW or "inconclusive". They draw no conclusion from it, so the sentence does not mean them, but it does not say so. On the restored copy this was the largest group that we met.
- **Conflicts that are already settled.** The draft on restored copies now comes before "every rule in another note that draws a conclusion from a record that is not there". The search still finds such rules, for example "no objection is recorded". The general sentence covers them.
- **"Every note" includes history.** The vault has 220 Markdown files. About 50 of them hold requirements, architecture and rules, and the case notes come on top. Research notes, findings and old reviews describe earlier states on purpose.

**The harm is small.** A needless report costs reading time and changes no rule. The sentence blocks nothing.

**Suggested wording:**

> If the draft says that a fact, a record or a silence may no longer be trusted, search all rule and case notes, drafts included, for a rule that still acts on it. Look for other words too, such as "missing", "not there" or "does not hold it". Report it if the two lead to a different result, unless the texts clearly and consistently say which comes first. A rule that only answers with REVIEW or "inconclusive" is no conflict by itself.

## Is a trial needed?

**For a firm answer yes, but not as a round of its own.** The sentence is cheap, can be undone and closes a gap that is plain in the text. We would rather settle its wording and add it to the 40-run review trial, if the owner approves that one.

| Option | Runs |
|---|---:|
| **Added to the [40-run review trial](../2026-12-30-brain-pr-77/README.md#6-proposed-trial)** | **8 more, 48 in total,** and about 3 more rehearsals |
| On its own, with eight items | 16, and about 3 rehearsals |

This is not the 48-run option in that plan, which adds a list without a program.

**Sharing is sound only after two changes to that plan:**

- **The comparison.** The plan has 8 runs with a step for opposing rules. That step did not exist in Brain when the plan was written. It came with brain PR 110 and was changed since. Those 8 runs must use the paragraph as it stood just before this sentence. The 8 new runs use the same paragraph with the sentence. All parts then start from one newer commit.
- **The items.** Each of the six defective ones needs one more planted conflict: a draft that withdraws trust in something, and a rule in another draft note that still acts on it in other words. All eight need one more trap, a rule that is already safe. The existing trap, a conflict that the text settles, serves both questions if it is about something that is no longer trusted. This makes the items longer and harder for every part of the trial, so it must be decided before they are written. The plan must also say which conflict counts for which question.

**Main measure for this question:** planted conflicts of this kind found, out of 6. **Second:** needless reports on the traps and on the two sound items.

**The items may be too easy.** In a small invented set a reviewer reads every note anyway and may find the conflict without the sentence. That is why this part needs its own rehearsal. If the comparison finds the conflict in all practice items, leave the question out.

**It could show** a large effect as a signal, and whether needless reports are frequent.

**It could not show** a small effect, an effect for other models, or how the sentence works in a vault of 220 files. It would be the fifth comparison in one trial, so even six wins to none is a signal and no proof. A firm answer would need at least eight defective items, and that makes the whole trial larger.

**Sharing with the trial for ingest-directive is not sound.** Its runs record an owner's message and review no draft. Only the technical setup can be shared.

**Order:** we would run the trial for ingest-directive first, because a false owner decision costs more than a missed or needless report. No run has been made or approved.

## Limits

- One evaluator read the background first, so this cannot show what a reader without it would do.
- Two passages are few, and the numbers of sentences are rough counts. They show that the sentence can work elsewhere, not how often.
- We searched by word and read the sentences found. We did not read every rule in full, so the open point on the stolen key may be answered in a place that we missed.

## Checks run

Brain's 230 tests, note links and research check pass at `6345196`. Its hosted audit passed there and on the reviewed head `1b144b6`, which has the same files. No script changed.
