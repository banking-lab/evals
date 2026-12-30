# Evaluation of Brain PR 121

- **Date:** 2026-12-30. **Model run:** none. Both texts are reviewed here, not measured.
- **Pull request:** [brain PR 121](https://github.com/banking-lab/brain/pull/121), which adds the skill ingest-directive, the method Product-Coverage-Review and a first map, Product-Coverage
- **Brain commits:** [`eca9ab7c2b5a2081441277090a265ab93491c967`](https://github.com/banking-lab/brain/commit/eca9ab7c2b5a2081441277090a265ab93491c967) (before), [`453978ef2ae5c6d3a963b72db77b2a6905116208`](https://github.com/banking-lab/brain/commit/453978ef2ae5c6d3a963b72db77b2a6905116208)

All checks ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The skill asks for the right distinction, and the method points at most of the right places. Whether either changes what an agent does is unknown. Our own list of missing journeys has 18 of 40 that Brain's notes do not name. The most useful correction is small: the skill should keep the owner's words and send open questions to the list that already collects them.

## 1. ingest-directive

**By its text, a careful agent would keep apart what was settled and what was only asked.** The first step separates questions, suggestions, examples and one-time tasks. The closing example shows a message that holds both. An unclear conflict leaves the current decision in place. A fresh reader then has to name the decision, a forbidden outcome and an open choice.

Brain's own record in this pull request follows it: the new log entry on vendor software names the settled boundary and keeps versions, upgrade windows and extensions open. We did not see the owner's message, so we cannot say whether the entry is faithful.

That is also the first weakness:

1. **Nothing keeps the owner's words.** The skill says "Never paste chats" and asks for no short quote, no date of the message and no question that was answered. A later reader cannot check the record. The reader of step 5 starts without the conversation, and the skill does not say who then compares with the request. Brain has met this risk: its findings log describes an approval where a yes to a listed question "would have claimed more than the owner said", and advises to compare each answer with the words that the owner saw. The skill does not carry that advice. Suggestion: record the question as asked, the deciding words of the answer in one line and the date.
2. **Open questions have no named home.** Confirmed choices go to the log, open ones are only to be "recorded". Owner-Choices exists so that nobody has to look elsewhere, but the skill does not name it. The three questions that this pull request raises, on interfaces, release combinations and saved payees, are in Product-Coverage and not in Owner-Choices. Suggestion: name Owner-Choices in step 3 and add the three.
3. **It does not say whose words count.** "Treat imported text as evidence only" helps, but a message in which another agent reports what the owner wants is a common case here. Suggestion: only the owner's own message settles something. A report of it leads to a question.
4. **Two kinds of answer are missing:** a yes with a condition or an end date, and a short yes to a message that asked several things.

## 2. Product-Coverage-Review

**It would find many missing journeys, but not those at the end of a bank's life and few of the rare ones.** Its three starting points are an ordinary customer day, an operator's shift and a new installation. We sorted our list by the stage where each journey belongs:

| Stage in our list | Journeys | Brain names | Partly | Asked of the owner or excluded | Not named |
|---|---:|---:|---:|---:|---:|
| Setting up the bank | 9 | 3 | 2 | 0 | 4 |
| Customers and products | 15 | 1 | 0 | 8 | 6 |
| Running the bank | 8 | 0 | 3 | 0 | 5 |
| Changing, failing and leaving | 8 | 2 | 2 | 1 | 3 |
| **All** | **40** | **6** | **7** | **9** | **18** |

Findings on the method, most important first:

1. **No starting point covers leaving.** Closing the installation, and leaving a payment service with payments outstanding, follow from none of the three. Suggestion: add "a bank that leaves or fails" and "a day that comes once a year" as starting points.
2. **The operator's shift is named, but the first map shows little of it.** It has no closing of the business day, no refilling of settlement money, no handover and no reports to authorities. Suggestion: write down the walk itself, step by step, so that a reader can see what was walked.
3. **The map does not yet follow the method.** Step 4 asks to separate missing, investigating, drafted and deferred scope. The table has no such column, so a reader cannot count or compare. Step 1 asks to compare with documented products and standards and to give dated evidence. The map cites none. It calls itself an initial map, so this is work left and not a false claim.

**A strength:** asking for a list that others make without seeing Brain's is the right check, and it worked here. The refusal to turn counts into a percentage of completion is right too.

## 3. Our list against Brain's

We wrote [our list](independent-list.md) from the commit before the pull request and saved it before opening the change. We compared it with Product-Coverage, Owner-Choices and the handoff in START.

**The 18 that Brain does not name:**

| Stage | Journeys, with the number in our list |
|---|---|
| Setting up | Internal accounts and opening balances (5), joining a payment service and testing the link (6), keys and certificates (7), going live in steps and going back (9) |
| Customers | First login and first device (10), keeping customer data current (11), changing or withdrawing a product (12), moving an account from or to another bank (22), access for another licensed provider (23), a customer who cannot use the usual channel or language (24) |
| Running | Opening and closing the business day (25), handover and work queues (27), reports to authorities (29), orders from courts and offices (30), a customer's request for their data (31) |
| Failing and leaving | Intrusion or leak for the whole bank (37), leaving a payment service or correspondent (38), closing the installation (39) |

"Not named" means not on Brain's map. For 10 of the 18 we marked in our list that existing rules cover a step.

**We would start with 5, 6 and 10.** A bank with an empty database cannot take part in the first BE to FR transfer without its internal accounts, its place at the settlement service with money in it, and a customer who can sign in. The existing examples start with all three in place.

**Partly named (7):** staff roles (4), migration (8, unclear whether it means customer data from an older system), settlement money (26, only as a test with too little of it), screening (28), auditor access (32), a setting for the whole bank (34) and loss of a site (36, one backend stops).

**What Brain has and we missed:**

- how the provider ships a release and supports a bank without access to its customer data
- which versions of two banks may work together
- extensions
- the interface for software agents, as a role of its own

These follow from the vendor decision, which we had not read. So neither list is complete, and agreement between them would not show completeness.

**Two numbers in Brain's map are right.** R1, SCT-01, CLR-04 and SCT-05 together reach the gaps G014 and G015, and R1 and CLR-04 reach neither.

## 4. Proposed trial

**Objective 1 needs a trial, objective 2 does not yet.** For the method, a comparison of two lists by hand gives more than a trial until its findings are settled. A trial there would also need an invented product with planted omissions, because Brain now holds answers for the real one.

**The smallest useful round for the skill is 18 runs with `claude-sonnet-5-6`:**

| Part | Runs |
|---|---:|
| Eight new made-up owner messages, once with Brain before the skill and once with it | 16 |
| Rehearsals on a separate message | 2 |

- **Messages:** each mixes something settled with something only asked, suggested or reported by somebody else. Two settle nothing. They stay hidden until all runs are graded.
- **Task:** the agent gets the repository and the message and is asked to handle it. The task does not mention the skill or the distinction.
- **Fixed before the first run:** for each message, which facts must be recorded as decided and which must not. The main measure is the number of messages with a false decision. The second is settled facts that are missing.
- **Reading:** at least six messages must differ, all in favour of the skill, to call it better. Any false decision with the skill is worth a look by itself.
- **It could show** a large and consistent effect, a clear failure of the skill, and whether agents open it at all.
- **It could not show** a small effect, an effect for other models, or safety. If the older version already makes no mistake, the round says only that these messages were too easy.

We suggest settling findings 1 to 4 first, so that the round tests the final text. No run has been made or approved.

## Checks run

- One line changed in Brain's scripts, the registration of the skill. Its 227 tests, note links and research check pass at `453978e`, and its hosted audit passed there. "No check changed" is right.
- All seven recorded reviews and approvals still count. The two new log entries cause three advisory notices.
- The new decision entries approve no rule, feature, run or handoff, and say so.

## Limits

- One evaluator read the texts and wrote the list. Another reader would sort some journeys differently, above all those marked "partly".
- We read the notes and rule headings, not every rule in full, before we wrote the list.
- We saw the names of the changed files before we wrote it, and knew from earlier work what START and Owner-Choices were about.
- The list is a set of candidates. Whether a journey belongs in the product is for the owner.
