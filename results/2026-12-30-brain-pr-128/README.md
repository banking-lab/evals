# Evaluation of Brain PR 128

- **Date:** 2026-12-30. **Model run:** none. The texts are reviewed here, not measured.
- **Pull request:** [brain PR 128](https://github.com/banking-lab/brain/pull/128), Brain's answer to the 15 missing journeys in [our evaluation of PR 121](../2026-12-30-brain-pr-121/README.md)
- **Brain commits:** [`69ece9c2a5180939770677e9f056792856bd30b1`](https://github.com/banking-lab/brain/commit/69ece9c2a5180939770677e9f056792856bd30b1) (before), [`6e19f8450fa4b3d7d8155cff80b39186de002f10`](https://github.com/banking-lab/brain/commit/6e19f8450fa4b3d7d8155cff80b39186de002f10). The reviewed head `ce5f709` has the same files as the merged commit.

All checks ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. All 15 journeys are on the map, and none that is really missing is called excluded. The method now names the end of a bank and the monthly and yearly work. Two things need a follow-up: leaving one service or the account at FR is marked missing but has no task and no question, and the method names no walk for rare requests and changes, such as a question from an authority.

| Objective | Result |
|---|---|
| 1. Step 1 leads a fresh reviewer to a bank that leaves, closes or fails, and to monthly and yearly work | **The text does.** Whether a reviewer follows it is unknown |
| 2. The table covers the 15 journeys and calls no real omission excluded | **Met**, with one state that is too favourable and gaps in the new list of exclusions |

## 1. The method

**What is better.** Step 1 names a bank that "leaves a service, closes or fails", and what is due only once a month or a year. The steps of each walk must be written down, which was our second finding on PR 121. Step 4 asks to put every exclusion on the map. Brain's findings log also says openly that some journeys lay on the old walks and were missed all the same, and that nobody has tried the new text.

**What is left,** most important first:

1. **Rare requests and changes have no walk.** Step 1 speaks of "the ends and the rare days", then names leaving, closing, failing and what is due once a month or a year. We sorted the 15 journeys by the walk that would reach them. By our reading the old walks lead to 5, 6, 9, 10, 27 and 29, and to the business day in 25. The new ones add 38 and 39, the month and year in 25, and keys (7) if the reader thinks of their renewal as periodic work. Five remain that begin when somebody outside asks or something changes: a customer's data change (11), a product is withdrawn (12), a customer moves away (22), an authority asks (30) and a customer asks for their data (31). Suggestion: add "and what comes without notice, such as a question from an authority or the end of a product".
2. **The record of a walk has no place.** Step 1 asks for it, but no step says where it is kept, and the map has none. So the next reader cannot see whether the walk to a failed bank was made. Suggestion: name the place in step 4, for example a short list for each walk under the map.
3. **A sudden failure of a bank is still missing.** The new journey "A service or a bank ends" follows a payment that is on its way, but only when the end was announced. No row and no journey says what the other banks do when BE stops for good without notice. That is what a walk to a failed bank should meet first. Our list missed it too.

## 2. The table

We compared each of the 15 with its row and checked the rules that the row names. All of these rules exist, and the "what the notes hold" column agrees with them.

| Number in our list | Row in Brain's table | State there | Follow-up there |
|---|---|---|---|
| 5 | The bank's own accounts | Partly | Task |
| 6 | Join a payment service | Drafted | **None** in the row, only an open question |
| 7 | Keys | Partly | **None** |
| 9 | Go live in steps | Drafted | None needed, one remark |
| 10 | First login and device | Partly | Task |
| 11 | Keep data current | Partly | Task |
| 12 | Change or withdraw a product | Partly | Question 76 for one part |
| 22 | Move an account, two rows | Partly abroad, outside at home | **None** for the move abroad |
| 25 and 27 | Business day, handover | Partly | One task |
| 29 | Reports to authorities | Partly | Question 77 |
| 30 | Questions from authorities | Partly | Task |
| 31 | A customer's request for data | Missing | Task |
| 38 and 39 | Leave a service, close the bank | Missing, in one row | Question 75 for closing, **none** for leaving |

**The one journey called outside is a fair exclusion.** Moving an account to another bank in the same country needs a second bank there, and the owner decided on one bank per country. The row says when to look again. The move between BE and FR stays on the map. Its summary of Article 11 of Directive 2014/92/EU agrees with the text that we read.

Findings, most important first:

1. **Leaving a service or the account at FR has no owner.** The row says itself that question 75 does not ask it and that no rule covers it. "A row without a task or a question waits until somebody takes it up", so this gap can wait unseen. The case can also arise from Brain's own notes: Moroccan-Exchange-Controls has MA end the relationship with a correspondent that cannot comply. It refers to a procedure of the Moroccan central bank, and we found no rule on what then happens to open payments and the balance. Suggestion: add a task, or widen question 75 to "leave the lab, one service or its account at FR". Splitting the row would help.
2. **"Drafted" is too favourable for joining a service.** Our journey included a test of the link. The row asks what shows that the link works before a customer uses it, and no rule answers. By the table's own definition that is "partly". The queued task `installation-review` asks a fresh reader to follow the first journeys on our list, so it may settle this. The row does not name it.
3. **Three more rows wait without a task or question:** keys, the move between BE and FR, and what happens to an account whose only product is withdrawn. Brain says so in general, but the handoff only says that six tasks cover seven of the 15.
4. **The list of exclusions is not complete.** Brain says that other notes may hold more. Among others we found:
   - foundations, trusts, listed companies and companies with a foreign seat, in Business-Account-Opening. Associations are not covered there either, but the queued task `other-businesses` drafts rules for them, so the map should link that task
   - partners who run a business together, in Sole-Trader-Accounts
   - accounts in euros and convertible accounts for customers of MA, in Payment-Mesh
   - savings and securities accounts, in Dormant-Accounts
   - yearly tax documents for a customer, in Customer-Information, which belong with question 77

   The first two are the most useful, because they are customers who may ask for an account.
5. **The state words differ from the method.** Step 4 asks for missing, investigating, drafted and deferred. The table uses missing, partly, drafted and outside, and explains only two of them.
6. **Our other gaps are not on the map.** We also reported eight journeys as partly named, such as a new sanctions list, an auditor's access and the loss of a whole site. We noted too that the exclusions said nothing about interest, viewing an account through another provider and an accidental leak. That is still so. The map does not say that these were left for later.

**A strength:** the three new journeys at the end of the map can be tested, and each says what fails. The first two also say what is inconclusive. The first one, a customer of an empty bank, is the walk that we would have started with.

## 3. A trial

**We do not recommend one now.** The new text names the places directly, so agents that follow it will probably look there. The findings above cost less to settle by reading.

Only a trial can answer whether a fresh reviewer is led there. The smallest useful one would be 14 runs with `claude-sonnet-5-6`: six invented products, each with planted omissions and some valid exclusions, once with the old method and once with the new, and two rehearsals. The main measure is the planted omissions at the end of life and in rare work that a run reports. The second is valid exclusions that it reports as missing. All six products must favour the new text to call it better. The round could show only a large effect, and only for that model. No run has been made or approved.

## Checks run

- Brain changed no script and no skill. Its 230 tests, note links and research check pass at `6e19f84`, and its hosted audit passed there and on the reviewed head.
- The queue has 71 tasks, six more than before, and the handoff's "six tasks cover seven of them" is right.
- No rule was changed. The two new owner questions, 76 and 77, are marked as open and carry a suggestion.

## Limits

- One evaluator read the texts, the same one who wrote the list of 40. So we may see our own journeys too easily and miss what neither list has.
- Which walk leads to which journey is our reading. Our suggestion for rare events is made with the 15 in view, so it should not be judged on them.
- We searched the notes by word for each "no rule" statement and did not read every rule in full.
- Article 11 was read in the British copy of the original directive. Articles 9 and 10 and national laws were not read again.
