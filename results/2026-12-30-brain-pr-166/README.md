# Brain PR 166, the corrected count of the first release

- **Date:** 2026-12-30. **Model run:** none.
- **Pull requests:** [brain PR 166](https://github.com/banking-lab/brain/pull/166) and [brain PR 165](https://github.com/banking-lab/brain/pull/165), both merged
- **Brain commits:** `8f0d8d4889f74e084dfdd7f13f5b431df5603d5f` (PR 166) and `3d6fa2b7dd12b545cd37c5d7afbc3299308df089` (PR 165, merged after it). For the approvals also `8e000e1b383af6b535efa19cfdc6b5317eab2437`
- **Method:** a second count from the approval lines and the links between rules, and 32 edits of the list, held in memory only

PR 166 answers our findings on [PR 156](../2026-12-30-brain-pr-156/README.md). The script now refuses a damaged row, prints the size of the list here and on main, and counts the rules outside the list that an approval would also cover. The hosted check runs it. PR 165 adds rules that Brain found missing.

## Verdict

No reason to revert.

| Brain's question | Answer |
|---|---|
| 1. Can part of the list still be damaged or hidden without an error? | **Yes**, see the edits below |
| 2. Are there false alarms on honest edits? | **Yes**, for some text around the table |
| 3. Is the number of rules that come along right? | **Yes** |
| 4. Was an approval lost when the list grew? | **No** |

## 1. Still without an error

Tried at `3d6fa2b`, where the list holds 132 rules needed in full.

| Edit | Result |
|---|---|
| The rules of a row slip into its first column, also inside a comment there | They vanish. 128 rules for the Login row |
| A row stands below the next heading | It vanishes. 128 rules |
| A heading splits the table before the Login row | 19 rules remain, and the check passes |
| Five open rules replaced by five approved ones that the release does not need | 79 of 132 instead of 74, with the same size as on main |

A deleted row and a rule moved to the right-hand column pass too. Brain names that limit: the size shows both to whoever runs the script by hand. Suggestions: refuse a rule ID in the name of a part, look for rows below other headings, and print which rules were added or removed against main.

Refused now: a row without its first bar, in a comment or after a blank line, and rules that are struck out or in a comment inside a rule column.

## 2. False alarms

The hosted check runs the script, so each of these would stop a pull request:

- a sentence between the table and the next heading that contains T2, SHA-256 or ISO-20022, because they look like rule IDs
- a heading directly under the table, without a blank line. This follows our own suggestion, and the message says what to do
- the characters `<!--` quoted in a sentence above the table

Suggestion: compare with the known rule IDs instead of a pattern. A sentence there that names a real rule is refused on purpose, and the message says so.

## 3. Rules that come along

The script and our own count agree: 101 at `8f0d8d4` and 100 at `3d6fa2b`. At `3d6fa2b` another 32 rules that are not approved come along from the right-hand column, although the release only has to recognise them. The line does not mention them.

## 4. The longer list

The same 74 rules in the list are approved at all three commits, and so are the same 95 rules in total. The approval lines are identical. No rule left the list.

| Change | Needed in full | Only recognised |
|---|---|---|
| At `8e000e1` | 116 | 48 |
| [Brain PR 160](https://github.com/banking-lab/brain/pull/160) adds HND-01 to HND-03 | 119 | 48 |
| PR 165 adds NCK-01 to NCK-05, SVC-01 to SVC-08 and WAP-02 | 132 | 49 |

So the share fell from 63% to 56% because the list grew.

The 14 tests of the script pass here, and the hosted check passes at both commits.

## Limits

- One evaluator chose the edits after reading the code.
- The new rules, the values for the runs and the text on what the release is meant to show were not evaluated.
