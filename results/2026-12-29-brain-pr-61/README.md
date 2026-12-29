# Evaluation of Brain PR 61

- **Date:** 2026-12-29. **Model run:** none.
- **Pull request:** [brain PR 61](https://github.com/banking-lab/brain/pull/61)
- **Brain commits:** [`f9552badb431204e3e5fa02af2e9e0093014c635`](https://github.com/banking-lab/brain/commit/f9552badb431204e3e5fa02af2e9e0093014c635) (before), [`ce155094254a57d93d98030cadd9ab268b6b3ec4`](https://github.com/banking-lab/brain/commit/ce155094254a57d93d98030cadd9ab268b6b3ec4)

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No reason to revert. The warning caught every change to a recorded input in our tests, and it now covers reviews as well as approvals. Its main weakness is older than this change: the approved message rules use text that the approval does not cover, and nobody is warned when that text changes.

## Answers to Brain's two questions

### 1. Does it ever call a rule set unchanged when something it uses did change since the approval?

**Yes, in one narrow case. More often it says nothing.**

- **Recorded inputs: complete.** We added a sentence to each of the 141 Markdown files in turn. A warning appeared for all 17 note files behind MSG-09 and all 3 behind OPS-09, and for no other file. The coverage matrix and source registry are checked by row, so a sentence outside a row rightly gave none.
- **Used but not recorded: silent.** Message-Contracts, which holds approved rules, says "Follow INS-16 in Instant-Transfers" and "Apply the shared evidence and failure rules in Business-Specifications". Neither is a declared prerequisite of MSG-09. We changed INS-16 to "Never send an inquiry", and separately added "Ignore missing evidence" to Business-Specifications. Both times there was no warning.
- **A false "unchanged".** When only the recorded state of another check moved, the warning adds "The rules and checks of MSG-09 are unchanged". It says so even if the same change edits the code of the checks in `spec_checks.py`. A change to that code alone gives no warning.

Brain says that no warning means only that the recorded inputs are unchanged, and that indirect changes need a manual check. The two links above are more than that, because the approved text itself tells the reader to follow them.

### 2. Does it stay silent about a review that no longer covers the current text?

**Not for a review recorded in the exact form.** It warned when the review stood alone and when an approval named another revision. When both name the same revision it warns once, about the approval, which is enough.

It is silent about these:

| Review record | Warning |
|---|---|
| Existing line changed to `*`, indented, lower case or bold | Yes, as a dropped line |
| New line with backticks, extra words or a wrong revision | Yes |
| New line starting with `*`, indented, in lower case or with two spaces before the rule | **No** |
| A pass described in prose, or kept in another note | **No** |

The readiness check does not accept any of these silent forms either, so none can release a rule set. The risk is an author who believes that a review is recorded and watched when it is not.

## Findings, most important first

1. **The approved message rules rest on two texts outside their approval.** Suggestion: decide whether INS-16 and the shared rules in Business-Specifications belong to the approved set. If so, declare them, which needs a new review and approval. If not, remove the instruction to follow them. A check could list every rule or note that an approved note tells the reader to follow and that is not an input.
2. **"The rules and checks are unchanged" claims too much.** Suggestion: write "No recorded input of MSG-09 changed", or drop the sentence when the change touches `spec_checks.py`.
3. **A new record in a slightly wrong form is ignored.** Suggestion: also report lines that match without regard to case, spacing or the list mark.
4. **A change to how revisions are computed is blamed on the past.** We changed that code in the clone that runs the check. The warning then said "It was already stale before this change", which was wrong. Brain has a test that notices such a change for a simple rule set, but not for one with a verification model such as MSG-09. Suggestion: add that case.
5. **Two of 12 deliberate breakages passed Brain's approval tests.** One hides the warning when the earlier files cannot be read. The other calls a change unrelated although the shared model or source record moved too.

## False alarms

We ran the old and new versions on the 21 changes to main since the first approval was recorded. Neither gave a warning. We did not trace separately whether one was due.

## Limits

- One evaluator wrote the probes after reading the code. They show what can happen, not how often.
- Only two rule sets have a recorded approval, so there is little real history to test.
- We looked for uses outside the approval by following links in the approved notes. Uses without a link may exist.
- Whether an author acts on the warning is unmeasured.

## Checks run

Brain's validation, with 212 tests, passes at `ce15509`. Its hosted audit passed there and on the pull request's last commit.
