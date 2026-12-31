# First release

Proposed list · 2026-12-30. The owner decided to design this release before the rest, see [[Decision-Log]]. That decision chose the order of work. It approved no rule, and nothing here lets anybody build. This note says which rules the release needs, so that their approval can be counted.

## What the release does

Two banks, BE and FR, run the same software, each with its own store, login service and staff. One simulated service settles ordinary euro transfers. Two made-up customers each have a login, which the bank handed over in person, and money at the start. In all four runs these limits hold:

- Every order comes on an open day before 16:00.
- No check of names or signs of crime ends with an alert.
- No account is attached, frozen or restricted in another way.
- No customer dies, loses control of the account or becomes insolvent.
- Nobody denies a payment.

Four things happen.

1. *A payment.* The customer of BE pays the customer of FR.
2. *A lost confirmation.* The payment settles, but BE does not hear of it. The service can answer before the end of the next business day.
3. *A rejection.* The service rejects the payment, and the payer has the money back.
4. *A denied access.* A login of one bank opens nothing at the other.

**Not in it.** MA, instant payments, international payments, businesses, joint accounts, standing orders, daily service over months, strangers who open an account, tokens and blockchains. The owner also left overdrafts, direct debits, cards, cash and the deposit guarantee out of the first version.

## What it is meant to show

[[Vision]] asks three questions. The release is worth designing only if it can answer each of them once. This is a proposal, and nothing has been built or tried.

| Question in [[Vision]] | What answers it | What would show that the answer is wrong |
|---|---|---|
| Did the builder implement the specification? | The four runs, checked against the books of both banks, the service and the messages, not against what a screen says | A control that behaves wrongly passes |
| Can an operator complete the task? | One task on the second run. It starts when the question that BE asks by itself has arrived and brought no result, because SCT-21 then gives the case to an operator. They find out whether it settled, take no step that moves money, and report what is proven and what is not. First a person or a script does it, then an agent. Which interface they use is question 61 in [[Owner-Choices]] | The report is right by chance: the same operator reports the same when the service has rejected the payment, or when it has not answered yet and the right report is *not known* |
| Does the evaluator notice a plausible but wrong result? | Two faulty controls beside the correct one. In the first, BE sends the payment again with a new ID when the confirmation is missing, and one of the two later comes back. In the second, BE gives the payer the money back before the end of the next business day, only because the confirmation is missing, and reports that all is well. SCT-21 and REC-05 forbid both | The final balances agree or the report sounds convincing, and the evaluator accepts it |

A third control lacks the records of the service. It must end as inconclusive, neither right nor wrong. [[Independent-Judge]] and EVAL-03 in [[Agent-Evaluation]] propose the rules for this. The private cases of the evaluation stay outside this vault.

## How far the rules are

Run `python3 -B scripts/release.py`. Only an edited line counts as a withdrawn approval, so mark the old line as withdrawn instead of adding a new one. The script reads the list below and prints how many of these rules are approved now. With `--rules` it prints the state of each rule. The state is worked out from [[Decision-Log]] and [[Coverage-Matrix]] and is not written here, because it would soon be wrong.

- *Approved* means that the owner approved the present text, and that the check of readiness still passes.
- *Open for review* means that no open legal question stands in the way. The rule still needs an independent review and the owner.
- *Held up* means that the rule, or a rule that it builds on, waits for an open question in [[Knowledge-Gaps]].

A rule brings in the rules that it builds on, and an approval covers them too. The third line therefore counts the rules that stand in no column, are not approved and would come along. Short rules for this release make that number fall. The fourth line shows the size of the list next to the size on main, because a shorter list raises the share. The shared check runs the script, so a damaged list stops a change. It does not show the sizes, so whoever shortens the list runs the script by hand and says why.

The share says nothing about the design or about work on rules that are missing. **What no rule covers yet** lists those.

## The list

*In full* means that the rule speaks in one of the four runs or while the two banks are set up, or that its own answer is needed if something small goes wrong. *Recognised* means that the event can happen, but the release does not handle it to the end. It is enough that the software does what [[Handed-Over-Cases]] says: notice it, stop only what it can touch, keep the dates and give it to a person.

| Part | In full | Recognised |
|---|---|---|
| Installing and opening a bank | SYS-01 SYS-02 SYS-03 SYS-04 SYS-09 | SYS-05 SYS-08 |
| Settings and rights | CFG-01 CFG-02 CFG-03 CFG-05 | CFG-04 CFG-06 CFG-07 |
| Keys and links | KEY-01 KEY-02 KEY-03 KEY-04 KEY-07 KEY-08 | KEY-05 KEY-06 |
| Two customers and their accounts | OPN-02 OPN-04 OPN-08 OPN-09 | OPN-11 ACC-08 ACC-09 ACC-15 ACC-29 ACC-30 ACC-31 ACC-32 |
| Login | FLG-01 FLG-02 FLG-03 LGN-05 | FLG-04 FLG-05 FLG-07 LGN-01 LGN-02 LGN-03 LGN-04 |
| The bank's own books and day | BOK-01 BOK-02 BOK-03 BOK-04 BOK-05 BOK-06 BOK-07 BOK-08 | |
| The bank's own money | BOK-09 BOK-10 | |
| Placing the order | R1 R6 ENT-07 ENT-08 ENT-09 ENT-10 ACC-01 ACC-02 ACC-03 ACC-05 VOP-01 VOP-02 VOP-03 VOP-04 NCK-01 NCK-02 NCK-03 NCK-04 NCK-05 | |
| What the customers read | INF-01 INF-03 INF-04 INF-05 | INF-10 CPL-01 |
| Names and signs of crime | SUS-01 CHK-01 CHK-02 CHK-03 CHK-04 CHK-05 CHK-06 CHK-07 CHK-08 CHK-09 CHK-10 CHK-11 CHK-12 | SUS-02 SUS-03 SUS-05 SUS-07 SUS-08 SUS-09 SUS-10 SUS-11 |
| Messages | MSG-01 MSG-02 MSG-03 MSG-04 MSG-05 MSG-07 MSG-08 MSG-09 PRF-02 PRF-03 | |
| The payment from the hold to its end | SCT-01 SCT-02 SCT-03 SCT-04 SCT-05 SCT-06 SCT-07 SCT-08 SCT-09 SCT-10 SCT-11 SCT-12 SCT-13 SCT-14 SCT-18 SCT-21 | SCT-15 SCT-16 SCT-17 SCT-19 SCT-22 ACC-25 ACC-26 ACC-27 ACC-28 |
| The service | CLR-01 CLR-02 CLR-04 CLR-05 CLR-06 CLR-07 CLR-08 SVC-01 SVC-02 SVC-03 SVC-04 SVC-05 SVC-06 SVC-07 SVC-08 | |
| A missing or doubtful result | REC-01 REC-05 REC-07 REC-08 | EXC-01 EXC-07 WAP-02 WAP-04 |
| Events handed to a person | HND-01 HND-02 HND-03 | |
| Evidence for the judge | OPS-01 OPS-02 OPS-03 OPS-04 OPS-05 OPS-06 | OPS-07 |

An independent reader made this list from the notes, step by step, without having seen another one. A second reader then checked it against the texts of the rules and moved six rules between the columns. The rules of [[Handed-Over-Cases]], [[Name-Check-Link]] and [[Service-Setup]] came later and fill gaps that the first reader had found. Every rule that the steps in [[First-Payment]] name is in it.

## Why rules are held up

On 30 December 2026 the script named 37 held-up rules in the middle column, and [[Knowledge-Gaps]] named none of them. Each was held up only because it built on another rule with an open question. On the same day the settled parts of those other rules became rules of their own in [[Holder-Change-Basics]], [[Instant-Result-Basics]] and [[Corridor-Basics]]. Nearly all links now lead there. BOK-01 to BOK-10 stand in for the rules on the bank's books, day and money, and ACC-29 to ACC-32 stand in for ACC-13 and ACC-16 to ACC-19.

SCT-20 is no longer in the list. It asks for a comparison of all histories of a payment and includes the open part of a late result. In the four runs BOK-04 and BOK-06 compare the books with the service item by item, REC-07 handles a contradiction, and OPS-04 and OPS-06 hold the history and the times. Of the whole list only SCT-22, in the right-hand column, is still held up. It is that open part, and the release only has to recognise it.

Some rules do touch a point that no source settles. The release keeps away from each one by what it leaves out:

| Open point | Rule | What keeps the release away from it |
|---|---|---|
| Whether a login sent by post or through the application was handed over properly, see **What stays open** in [[First-Logins]] | FLG-02 | The login is handed over in person |
| SCT-22, what the bank owes while no result is proven, and an order after 16:00 or on a closed day (G014) | INF-03, INF-04, VEW-04 | The order comes before 16:00, and the service answers before the end of the next business day. After that the stop rule applies |
| What a bank may still do with money and orders when an account is attached or frozen, or its holder dies, loses control or becomes insolvent (G015, G016) | INF-04, INF-09, OPN-09, VEW-02 | None of this happens in a run. If it does, the stop rule applies |

So the release needs no new legal answer as long as it stays inside these limits. The settled rules send a case outside them to REVIEW, and the money stays where it is.

## Order of the remaining approvals

| Step | Rules | What is needed |
|---|---|---|
| 1 | SYS-01 SYS-02 SYS-05 KEY-01 KEY-02 KEY-03 INF-01 CFG-07 | Done. The owner approved them on 30 December 2026, see [[Bank-Setup-Review]]. CFG-04, CFG-06, ACC-08 and ACC-09 are not needed for them and move to step 3 |
| 2 | SUS-01 and CHK-01 to CHK-12 | Done. The owner approved them on 30 December 2026 as [[Payment-Checks]]. They stand in for SUS-04 and SUS-12 on an ordinary payment between BE and FR |
| 3 | HND-01 HND-02 HND-03 | Review the draft [[Handed-Over-Cases]], which stands in for the rest of the right-hand column, apart from the rules on listed names and crime money, where [[Payment-Checks]] is approved. EXC-01, EXC-07, ACC-25 to ACC-27 and OPS-07 count in full, because they are approved and demand more than a stop |
| 4 | INF-03 INF-04 INF-05 INF-06 INF-09, VEW-01 to VEW-06 | Write a short text first for those that build on many rules outside the release |
| 5 | OPN-02 OPN-04 OPN-08 OPN-09 | Write a short admission of two made-up customers whom the run declares as checked. Without it these rules also bring in OPN-01, OPN-03, OPN-06 and, for the tax residence, DAT-06 |
| 6 | SYS-04 FLG-01 FLG-02 FLG-03 LGN-05 | As in step 4 |
| 7 | BOK-01 to BOK-10 | Done. The owner approved them on 30 December 2026 as [[Bank-Day]], a short text for this payment. The earlier rules for it, OWN-01 to OWN-04, BKS-06, DAY-01, DAY-02, DAY-04, DAY-06, LIQ-01 and LIQ-02, build on up to 109 rules outside the release |
| 8 | SYS-03 SYS-09 KEY-04 KEY-07 KEY-08, NCK-01 to NCK-05, SVC-01 to SVC-08 | Write a short text first for the SYS and KEY rules. SYS-03 and SYS-09 still name the earlier rules on the bank's books, which BOK-01 to BOK-10 replace here. [[Name-Check-Link]] and [[Service-Setup]] are drafted for this release alone and build on the SYS and KEY rules. They come last, because they name most of the others |

A fresh reader followed the four runs with exact amounts through these rules. The money adds up in each of them. That was with the earlier rules on the bank's books, before BOK-01 to BOK-10 took their place.

A review of a rule covers everything that it builds on. For most rules of steps 4 to 6 that reaches far outside the release, for VEW-06 to more than 100 rules, so a short text is the better way there too. A shortage of the bank's own money is no event for the stop in HND-01 to HND-03, because BOK-10 says that orders go on.

No legal question stands in the way of steps 4 to 8. A short text costs a second text that must agree with the first.

**What could be left out.** SYS-03 asks for a tested restore before a bank opens, and brings in SYS-08 and KEY-08 for it. The rehearsal of KEY-07 changes a key and brings in KEY-04. The release could refuse to open a restored copy and end before a key does. The suggestion is to leave KEY-04 and KEY-08 out of the first design and to keep SYS-08 as something that a bank only has to notice. Step 8 must then say so, and the rehearsal goes without the change of a key, as **The rehearsal** in [[Service-Setup]] allows.

## What no rule covers yet

The same reader found these points. The share above does not count them. Five more are drafted now and stand in the list: the question for the name check in [[Name-Check-Link]], and in [[Service-Setup]] the setup of the service, the rehearsal, the cause of the rejected payment and what FR does if it never hears of a payment.

Many rules leave a value to the run, for example the freeze list, the result of the crime check or the time for which records are kept. [[First-Run-Values]] proposes values for them and describes the four runs, the second one step by step. A value that is still missing there is a gap to report.

| Missing | Why it matters |
|---|---|
| Strong authentication and the reading rights of the judge | Both stand only in the text around a rule, so no list or matrix shows them. [[First-Run-Values]] says what a run needs |
| A customer who cannot perceive a warning | Every order has a name check that must reach the payer. The two customers have declared no such need. The design of the screens must still pass each warning to a screen reader before the payer can go on. A rule for the rest is being drafted elsewhere |

## Limits

- The notice about personal data and the report to a national register of accounts, both due when a real account is opened, are left out, because the customers are made up (PDA-01, OPN-10).
- The list is a proposal by two readers and one author, not a proof that nothing is missing. Of the long notes on events of a holder, disputed payments and wrong accounts, mainly the rule tables were read.
- The Moroccan and instant parts of a named rule are not part of this release, even where the rule contains them. That instant payments are off is a limit of the test and no offer that the law would allow. ENT-07 counts here only for its check of the payee.
- SUS-01 asks a bank that offers instant payments to compare all its customers every day. Both banks do this here too, although instant payments are off, because the start of the day and CHK-11 count on it.
- A change of a rule can add or remove another one. Whoever changes a rule in the list checks the list too.
