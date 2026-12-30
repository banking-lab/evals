# Evaluation of Brain PR 135

- **Date:** 2026-12-30. **Model run:** none. The texts are reviewed here, not measured.
- **Pull request:** [brain PR 135](https://github.com/banking-lab/brain/pull/135), Brain's answer to [our evaluation of PR 128](../2026-12-30-brain-pr-128/README.md)
- **Brain commits:** [`1c79468298edf29613eff545da484cb612c624e9`](https://github.com/banking-lab/brain/commit/1c79468298edf29613eff545da484cb612c624e9) (before), [`9c1d479416b890959765e9f0de6d741cf6ea9e8b`](https://github.com/banking-lab/brain/commit/9c1d479416b890959765e9f0de6d741cf6ea9e8b)

All checks ran in a disposable copy. Nothing was written to Brain.

## Verdict

No reason to revert. All nine findings on PR 128 are answered. Every journey in the table that is missing or partly covered now has a task or a question.

| Brain's question | Answer |
|---|---|
| 1. Does step 1 reach events that come from outside the bank? | **Those it names, yes.** Events that are announced, such as a new law, can still be missed |
| 2. Do the six states fit their rows? | **Yes, all 17 rows.** The row on leaving a service overlooks rules that Brain already has. Two of the six words are not used and overlap with the others |
| 3. Can a reader repeat a walk from its line? | **One of the five, for the most part.** The other four lines say openly that there is no record or no walk |

## 1. Events from outside

Step 1 now adds "what comes without notice, such as a question from an authority, the end of a product or a customer who moves or asks for their data". Five of the 15 journeys lay on none of the older walks. Four of them are now named. The fifth, keeping a customer's data current, is reached only through the customer who moves, not through a changed name or an expired document.

**That is no test of the text,** because its examples are the journeys that we had reported. So we asked what else comes from outside:

1. **"Without notice" is too narrow, and the words were ours.** Much that comes from outside is announced: a new law, a new version of a payment scheme's rules, a planned inspection. The map has no journey for a change of the law or of a scheme's rules, and Brain's queue already holds a task about a new EU payment regulation. The end of a product does not fit the words either. The bank decides it itself, and INF-02 asks for two months' notice.
2. **A list of examples is easy to tick off.** Asking what each outside party can send, ask, change or stop leads further than four examples do.

Suggested text for the end of that sentence: "and what others start or change, with or without notice. Go through the customer, another bank, a payment service, a supplier, an authority and the lawmaker, and ask what each can ask, change or stop. Add what the bank itself changes for its customers, such as the end of a product." The row "What comes without notice" under **Walks made** would change with it.

## 2. The states

We compared each of the 17 rows with its state and with the definitions in step 4. We looked up the rules that the changed rows name, and the new list of the bank's own accounts. For the other rows we rely on our check of PR 128.

- **Three drafted or outside rows are fair.** The bank's own accounts now have rules, and the one open point is named. Going live in steps is drafted with one remark. Moving an account within a country is outside, with the reason.
- **Two rows are missing and need a decision or a task,** and have one: closing by plan (question 75) and a sudden stop (a task). Copy, correction and erasure of data is missing too, with a task.
- **The change for joining a payment service, from drafted to partly, is right.**

Findings, most important first:

1. **The row on leaving one service or the account at FR says too little about the rules.** It says that no rule covers the open payments and a later return. For one service, rules cover both when the service is switched off. Clearing-Settlement lets an accepted item go on when a flag changes later, and flags do not stop money that goes back. CFG-04 cancels an order that was not sent. They were written for a switch-off and not for leaving for good. What happens to the position and the balance, and to a return once the link itself has ended, is still open. We missed these rules too when we called this journey uncovered in PR 128. Suggestion: name them, and give the service and the account at FR a row each.
2. **Its follow-up can end too early.** Question 75 suggests "not in the first version". The row says rightly that the case can arise all the same, because MA must end the relationship with a correspondent that cannot comply. If the owner accepts the suggestion, the row stays, but no task or question is left for this case. The task `sudden-stop` follows a correspondent that stops without notice, which is something else. Question 75 does not mention the case at MA. Suggestion: say it in question 75, or add a small task for this one case.
3. **The six words answer three different questions.** Missing, partly and drafted say how far the rules go. Investigating says whether somebody works on it. Deferred and outside say whether the lab wants it now. A partly covered journey whose task is being worked on fits two of them, and step 4 asks for one. No row uses investigating or deferred, so it has caused no error yet. Suggestion: drop investigating, since the queue shows who works on what. Keep the state for how far the rules go, and say in the milestone column whether a journey is deferred or outside.
4. **The words are used in one table only.** The older inventory and the eleven topics not checked yet have no state. The map says so, and the eleven have a task. So "every open journey" in the title of the pull request means the rows of this table.
5. **The list of exclusions can grow by two.** A company that merges, splits or moves its seat abroad is not covered in Business-Account-Opening. Pledges, guarantees and property between spouses are not covered in Joint-Account-Claims. Brain says that its list may not be complete.
6. **There is now a word on interest.** The map says that none was found. Bank-Own-Accounts, which came later, says that the lab has no account for fees, interest, cash, salaries, taxes or the bank's capital. Other notes still speak of interest, for example Payment-Exceptions, where the bank reverses interest that a denied payment caused. This is a lead for the task `partly-named-journeys`, not a decision.

## 3. The walks

**The first payment can be repeated for the most part.** We followed First-Payment from its line. It gives the starting facts, ten steps with what must be seen and the rules for each, then a second payment and a lost confirmation. With today's rules we reached the same amounts: the payer goes from €200 to €150 and the payee from €20 to €70.

What its line lacks is what the table itself asks for: the date, who walked and where the walk stopped. It also needs the commit. First-Payment has changed five times since it was written at `66a332a`, and it speaks of "the revision of that test" without naming it. A reader who gets another result cannot tell a changed rule from a mistake.

**The other four lines cannot be repeated, and they say so.** Two of our points go further:

1. **The table has no columns for what it asks.** It has "Walk" and "State". The first real entry will probably lose the same facts. Suggestion: Date, who, commit, starting facts, steps or a link to them, where it stopped and what was found.
2. **Walks recorded elsewhere have no line.** By the rule "a walk without a line counts as not made", they do not count. The best candidate is the second audit in Lifecycle-Audit. It follows one account and one payment at each bank and names the date, the commit and 11 steps with the result of each. Installation-Evidence reports seven lives at commit `0291994`, but keeps only the findings, so its line should say that.

An example for the first payment: "30 December 2026, commit `66a332a`, by (role). Steps 1 to 10 in First-Payment as it stood there, to the point where the payer's bank knows the result. Then a second payment to the same person and six runs with a lost confirmation. Not followed step by step: a restricted account, an order after 16:00."

Brain already plans to check, when the first walk of the new kind is made, whether its line is enough to repeat it. That is the right test.

## Checks run

- No script or skill changed. Brain's 230 tests, note links and research check pass at `9c1d479`, and its hosted audit passed there and on the reviewed head `ff333ed`, which has the same files.
- The queue has 76 tasks, five more than before PR 135. All five are named in the map, and the handoff's count is right.
- No rule changed. Question 75 is wider and keeps its suggestion.

## Limits

- One evaluator read the texts, the same one who wrote the list of 40 and suggested "what comes without notice".
- Whether a fresh reviewer finds more with the new step is unmeasured. We still do not recommend a trial for it. Making the first walk of the new kind, with its line, shows more for less.
- What we call open or not covered rests on a search by word, not on a full reading of all rules.
