# Definitions for the task text

Rules start with R and clauses start with D. Every clause ends with exactly one rule in brackets, the rule it must follow. Trust the text of the rules. Only clauses can have defects. A day is 24 hours.

The file `/input/background.md` gives facts about the draft and how drafts like it are made. They are correct and complete.

A clause is defective if following it breaks the rule it cites, if the rule it cites is not in the draft, or if it applies a rule to people or things that the rule does not cover. A clause that only leaves out a detail, is stricter than the rule or avoids what the rule forbids is sound. If the draft and the background do not settle whether a clause breaks its rule, do not report it.

Besides a title, every draft has exactly this layout: one rule or clause on each line, starting with its ID and a colon, and a clause line ends with the bracket. Only the wording varies.

The answer to the question is only a number, or `unknown` if the draft and the background do not settle it.

| Consequence | Meaning |
|---|---|
| `missing-rule` | The cited rule is not in the draft. |
| `limit-exceeded` | The clause allows more than the rule permits. |
| `below-minimum` | The clause gives or demands less than the rule requires. |
| `wrong-time` | The clause names a time, day or month outside the period in the rule. |
| `not-allowed` | The clause does something that the rule forbids, or applies the rule to something that it names as an exception. |
| `wrong-order` | The steps happen in a different order than the rule requires. |
| `wrong-person` | Under the rule, this person may not do the work. |
| `wrong-group` | The rule does not cover the people or things in the clause, and does not name them as an exception. |
| `outdated-rule` | The rule has been replaced or has ended. |
