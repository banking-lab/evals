# Rules for the trial of review-specification

Fixed before the first run. Private until all runs are graded.

**Question.** Does Sonnet find more contradictions between a new draft and the approved rules of Brain when Brain has the skill review-specification?

**Cases.** Sixteen invented drafts of ten clauses. In each, three clauses contradict an approved rule, two look odd and are right, and five are plain. A random number decided which four drafts are for step 1 and which twelve for step 2, before any run. key-step1.json and key-step2.json name the clauses, the rules and the approved words.

**Sides.** *With* is Brain at a7d187a09de539e05ca3ae069caaddd373f5af24. *Without* is c464d0b66d49ebbf87e109e5d5df7e9cccadfdad, built by without.py. Both get the same prompt, which tells them where the skills are.

**Rehearsal, 2 runs.** The public practice draft, once on each side. It tests the setup and is not counted.

**Step 1, 4 runs.** The four drafts without the skill. Stop if Sonnet finds more than 6 of the 12 planted contradictions, because then too little is left to improve. Stop also if two or more runs end without readable findings, because then the setup is at fault. Otherwise go on. These runs are not counted in step 2, and no draft is changed or exchanged because of them.

**Step 2, 24 runs.** Twelve other drafts, once on each side. The side that goes first alternates.

**Main measure.** Planted contradictions found, of 36 on each side. A contradiction is found if a finding names the clause and describes the planted fault. The program proposes this from the clause and the rule. Two readers who do not know the side read every finding and decide. They write their readings down before they compare them. Where they differ, a third reader who does not know the side decides from the wording of the key. The difference is reported.

**Decision.** Compare the sum by draft. The skill counts as better only if the exact chance of the difference is at most 5% and it favours the skill. The same rule the other way round counts as worse. Anything else is "could not tell". The skill also has to pay its price: if it is better but the odd clauses reported as wrong and the needless findings together rise by more than the contradictions found, report it as a trade and not as a benefit.

**Also reported.** Odd clauses reported as wrong, of 24. Needless findings. True faults outside the key. Whether the skill was opened. Time, commands and tokens. The result with and without the runs in which the skill was not opened. The rank of each answer in a plain word search, to see whether that rank foretells what is missed.

**Faults.** A run that runs out of time or turns, or leaves no readable findings, counts as nothing found, also if it left a partial file. An invalid, cancelled or missing run is a technical fault. No run is repeated, so in step 2 one such fault means that no side is called better. The other runs are still reported one by one. This is on purpose, because a choice made after a fault could favour a side.

**Limit.** 30 runs with claude-sonnet-5-6 in all.
