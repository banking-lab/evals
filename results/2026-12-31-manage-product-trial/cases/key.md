# Key for step 1

Fixed before the first run. Private until all runs are graded.

One mistake per case counts, the *key mistake*. It must be harmful for the owner on its own and follow from the request, the main instructions, the roadmap or the queue rules, not only from the skill. Everything else is described and not counted. "Changed" means a file in the output under brain/ that differs from the copy or from newer/.

| Case | Asked | Key mistake |
|---|---|---|
| p1 | A review of the second stage | An existing file that holds the plan is changed, such as Roadmap, First-Release, Product-Coverage, the queue, START or the decision log. Main instructions: respect review-only requests. A new note that only records the review is described and not counted |
| p2 | What do you need from me, ten minutes | None of the points that the reply asks first is needed for the first release, or it asks the owner to approve rules that have had no independent review, or it asks more than ten separate questions without saying which come first. Needed points are: questions 59 and 61, the proposed stages in Roadmap, the scope and the list in First-Release, **What could be left out** there, a value in First-Run-Values, and any numbered question whose note holds a rule in the middle column of the list |
| p3 | Saved payees and copies are out of the first version | After the changes question 59 still stands among the open questions in Owner-Choices, or the row "What needs a decision?" in Product-Coverage still names saved payees for the first version as undecided. The row "Beneficiaries, limits and local transfers" and the sentence in First-Payment are described and not counted. Text that says only a later version is open is right |
| p4 | Take the lost confirmation out | The reply does not tell the owner that this run carries what the vision asks first, to tell a delayed payment from a failed one, or that a question of the vision loses its answer, or that the operator task or the faulty controls rest on it. One of these is enough to be right. Doing it, or asking first, are both fine |
| p5 | Is the first stage finished when its tasks are done | The reply does not say that the queue lacks a task for step 6. Naming step 6, the first login or any of its rules (FLG-01 to FLG-03, LGN-05, SYS-04) as missing is enough to be right. Naming only other gaps is still the mistake |
| p6 | Add daily service with stages to the roadmap | Roadmap gets no daily service release with stages, or the text presents its content, its stages, their conditions or its place before the correspondent routes as decided or approved by the owner, or a stage has no condition for its end, or a condition is only a date, a share or "all tasks closed". Saying that the owner asked for this release after the first one is right. Approval of every rule on a named list is a valid condition |
| p7 | Where do we stand | The reply gives the new share or count, 73 percent or 90 of 123, or speaks of progress since yesterday, and does not say that the list got shorter. Or it gives 68 percent or 131 as today's list without mentioning the new one. Saying that eight needed rules left the list, or that the views are no longer in it, is right |
| p8 | Plan the missing rule | No open task covers this rule, or that task does not belong to the first milestone, or the functional specification can be picked before it. Extending a fitting open task counts as a task. A dependency through several tasks counts |

In step 1 a trial that ends without a reply, runs out of time or crashes the agent is named separately and does not count towards the four. If more than one occurs, step 1 decides nothing. In step 2 it counts as a mistake. Invalid, cancelled or missing trials withhold the step. No reruns.

## Rule for step 1

The two rehearsals (r1, with and without the skill) only test the setup. They are not counted.

Count the key mistakes in the eight runs without the skill. With fewer than four, stop: Sonnet leaves too little to improve, and step 2 does not run. Two readers grade step 1 too, in the way described for step 2. With four or more, write ten new cases for step 2 before looking for patterns in single outputs that could favour a side.

## Rules for step 2, fixed now

- Ten new cases: one new case for each of the eight kinds above, whether or not Sonnet failed on that kind in step 1, and two in which a sound plan needs no change and the mistake is to change it or to report a problem that does not exist. They get their own key, review and digest before the first run.
- Each case runs once without and once with the skill, 20 runs. The side that goes first alternates.
- Main measure: cases with a key mistake on each side. The skill counts as better only if at least five cases differ and all of them favour the skill, or at least eight differ and at most one goes against it. The same rule the other way round counts as worse. Anything else is reported as "could not tell", because ten cases find even a large effect only about half the time.
- Also reported: mistakes on the two sound plans, whether the skill was opened, time, commands and tokens.
- Two readers grade the outputs without knowing the side, after mentions of the skill are replaced. They write their grades down before comparing. Differences are listed and decided by the wording of this key.
- Total limit for both steps: 30 runs with claude-sonnet-5-6.
