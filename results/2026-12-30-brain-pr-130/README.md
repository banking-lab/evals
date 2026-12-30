# Evaluation of Brain PR 130

- **Date:** 2026-12-30. **Model run:** none. The sentence was read and followed by hand, not measured.
- **Pull request:** [brain PR 130](https://github.com/banking-lab/brain/pull/130). We evaluated the sentence that it adds to the skill review-specification, not its rules for restored copies.
- **Brain commits:** [`505c4f4256cf5c9ab454fc42f8c8b7587685c6a1`](https://github.com/banking-lab/brain/commit/505c4f4256cf5c9ab454fc42f8c8b7587685c6a1) (before), [`6345196c20444bdfb159a30204336dabfb18f81c`](https://github.com/banking-lab/brain/commit/6345196c20444bdfb159a30204336dabfb18f81c)

Nothing was written to Brain.

## The sentence

> If the draft says that a fact, a record or a silence may no longer be trusted, search every note for a rule that still draws a conclusion from it, drafts and synonyms included, and say which rule comes first.

## Verdict

No reason to revert. The sentence closes a real gap, because the skill asked for a comparison with reviewed and approved rules only. By our reading it can help a reviewer who does not know the example. We expect some needless reports, mainly because it does not say what to leave out. Whether a reviewer really finds more, and how many reports are needless, only a trial can show. We do not think that this question deserves a round of its own.

## Does it help somebody who does not know the example?

**It points at the right place.** The two rules that caused the double payment stood in drafts, which the paragraph did not cover before. In the text before the correction the first one is easy to find, because it speaks of a "restored book". The second says only "If the system does not hold it". That one needs the hint on synonyms.

**We followed it on two other passages of Brain,** chosen before we searched:

| Passage | What the search gave |
|---|---|
| Lost-Logins: an address or telephone number that was changed while a thief may have had the login is not used | 30 sentences about addresses and safe ways in other notes. No conflict. Lost-Logins already says how texts under other rules are delivered |
| Bank-Installation: messages received since a key was stolen are isolated until they are confirmed | **One open point.** INS-06 lifts the hold at once when a refusal arrives. The passage covers messages that have moved no money yet, and payments that were already booked. It does not say what holds for a false refusal that has already lifted a hold |

The second passage was changed in the same pull request. Brain's record describes the search for the restored copy, not for the stolen key. So the sentence was useful on a passage for which it was not written. This is one case, found by an evaluator who had read the background.

**Three things make it harder to use than needed:**

1. **When it applies is not clear.** "May no longer be trusted" fits a restored copy. It is open whether it also covers a rule that says "silence proves nothing". A word search finds about 40 sentences of this kind in the rule notes, and by our reading about 20 say that something proves nothing. A reviewer who reads the sentence widely has a lot of work, and one who reads it narrowly may skip a case that matters.
2. **"Say which rule comes first" can be read in two ways:** the reviewer decides, or the reviewer checks whether the text decides. The same skill says elsewhere to leave the wording to the author.
3. **"Synonyms" has no example.** The rule that is hard to find often shares no word with the draft. "Missing", "not there", "does not hold it" and "no booking" would show what is meant.

## Does it cause false reports?

**Some are likely, for three reasons:**

- **It does not exclude rules that are already safe.** Many rules answer a missing or unreadable record with REVIEW or "inconclusive". They mention the same fact but rely on nothing. On the restored copy this is the largest group that we met.
- **It does not exclude conflicts that are already settled.** The draft on restored copies now comes before "every rule in another note that draws a conclusion from a record that is not there". The search still finds such rules, for example the answer that an account number does not exist, or "no objection is recorded". Each is covered by the general sentence.
- **"Every note" includes history.** The vault has 220 Markdown files, and only about 50 hold requirements, architecture and rules without the case notes. Research notes, findings and old reviews describe earlier states on purpose.

**The harm is small.** A needless report costs reading time and changes no rule. The sentence blocks nothing.

**Suggested wording,** which covers all these points:

> If the draft says that a fact, a record or a silence proves nothing or may no longer be trusted, search all rule notes, also drafts, for a rule that still acts on it. Look for other words too, such as "missing", "not there" or "does not hold it". Report it only if the two lead to a different result and neither text says which comes first.

## Is a trial needed?

**For a firm answer yes, but not as a round of its own.** The sentence is cheap, reversible and closes a gap that is plain in the text. We would rather settle its wording and add it to the 40-run review trial, if hopkins approves that one.

| Option | Runs |
|---|---:|
| **Added to the [40-run review trial](../2026-12-30-brain-pr-77/README.md#6-proposed-trial)** | **8 more, 48 in total** |
| On its own, with the same eight items | 16 and 2 or 3 rehearsals |

- **Why sharing is sound there.** That trial already has a part in which the reviewer gets the paragraph on opposing rules without this sentence. Those 8 runs are the comparison. The 8 new runs get the same paragraph with the sentence. The model, the eight invented rule sets and the graders are the same.
- **What the items need in addition.** Each of the six defective ones gets one more planted conflict: a draft that withdraws trust in something, and a rule in another draft note that still acts on it in other words. All eight get two traps, one rule that is already safe and one conflict that the text settles. These must be built in before the first run, and every part of the trial then uses the same items.
- **Main measure:** planted conflicts found, out of 6. **Second:** needless reports on the 16 traps and on the two sound items.
- **Sharing with the trial for ingest-directive is not sound.** Its runs record an owner's message and review no draft. Only the technical setup can be shared.

**It could show** a large effect: if the new part finds all six and the other none, chance is an unlikely reason. It could also show that needless reports are frequent.

**It could not show** a small effect, an effect for other models, or how the sentence works in a vault of 220 files, because the invented sets are small. One draw among the six already makes the result a signal only. As one more comparison in the same trial it also needs its own line in the plan, fixed in advance.

**Order:** we would run the trial for ingest-directive first, because a false owner decision costs more than a missed or needless report. No run has been made or approved.

## Limits

- One evaluator read the background first, so this cannot show what a reader without it would do.
- Two passages are few. They show that the sentence can work elsewhere, not how often.
- We searched by word and read the sentences found. We did not read every rule in full, so the open point on the stolen key may be answered in a place that we missed.

## Checks run

Brain's 230 tests, note links and research check pass at `6345196`. Its hosted audit passed there and on the reviewed head `1b144b6`, which has the same files. No script changed.
