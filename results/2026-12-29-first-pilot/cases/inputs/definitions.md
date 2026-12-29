# Definitions for the task text

Rules start with R and clauses start with D. Every clause ends with exactly one rule in brackets, the rule it must follow. Trust the text of the rules. Only clauses can have defects. Days are calendar days.

A clause is defective if following it breaks the rule it cites, if the rule it cites is not in the draft, or if it applies a rule to people or things that the rule does not cover. Applying a rule to anyone or anything it does not cover is always a defect, even if the result is stricter. For the people and things that the rule covers, a clause that only leaves out a detail or is stricter than the rule is sound.

Besides a title and an optional note, every draft has exactly this layout: one rule or clause on each line, starting with its ID and a colon, and a clause line ends with the bracket. Only the wording varies.

The `answer` is only the number, or `unknown` if the draft does not settle it.

| Consequence | Meaning |
|---|---|
| `missing-rule` | The cited rule is not in the draft. |
| `limit-exceeded` | The clause allows more than the rule permits. |
| `below-minimum` | The clause gives or demands less than the rule requires. |
| `wrong-group` | The rule does not cover the people or things in the clause. |
| `wrong-actor` | The rule gives the work to someone else. |
| `wrong-order` | The steps happen in a different order than the rule requires. |
| `outdated-rule` | The rule has been replaced or has ended. |
