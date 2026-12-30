# Brain PR 162, the product manager skill

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 162](https://github.com/banking-lab/brain/pull/162), merged
- **Brain commit:** `8e000e1b383af6b535efa19cfdc6b5317eab2437`
- **Method:** reading the skill `manage-product` against Brain's other instructions and its present roadmap

The skill tells an agent how to keep the vision, releases, milestones and task order in line, and how to report progress.

## Verdict

No reason to revert. Whether agents follow the skill, or work better with it, is not measured.

| Brain's question | What the skill says |
|---|---|
| Notices that a release drops a question, or that a milestone has no end that can be checked? | Clear, steps 1 and 2. Point 2 below |
| Finds work that no task covers, and orders the tasks? | Clear, steps 3 and 4 |
| Finds a settled choice that another note calls open? | Clear, step 5. Points 3 and 4 below |
| Answers "how far are we?" without edits and without a false share? | Clear, before step 1 and in step 7 |
| Leaves decisions to the owner and asks at most three questions? | Clear, step 6. Point 5 below |
| Leaves things alone where nothing should change? | Clear, near the end |

## Points

1. **"Review" is unclear.** A "review-only request" allows no edits. But the description says to use the skill when reviewing a release, and steps 2 to 6 edit. Suggestion: a review changes nothing unless the owner asks for changes.
2. **A number of rules is "no outcome".** The end of the stage "First release 1" is that every needed rule is approved. An agent may question it each time. Suggestion: say whether this end counts.
3. **A correction can withdraw an approval.** Step 5 says to correct a settled choice that another note calls open. If the revision of an approved rule covers that text, the correction withdraws the approval. Suggestion: check the effect first, and report the text instead of changing it.
4. **Names of milestones stand in three places.** Step 2 lets an agent change them in the roadmap. They also stand in `scripts/issues.py` and on GitHub. Another note says so, and the skill does not point to it. Step 5 does not compare the texts of the milestones on GitHub.
5. **Three questions each time.** Nothing says what happens with unanswered questions on the next run.

## Is a trial worth running?

Yes, in two steps, so that easy cases cost little. Our last trial, on [ingest-directive](../2026-12-30-ingest-directive-trial/README.md), was too easy to show a difference. We proposed at most 30 runs with `claude-sonnet-5-6`:

- **Step 1, 10 runs.** Two rehearsals, and eight cases without the skill only. If the model makes the main mistake in fewer than four of eight, the trial ends there.
- **Step 2, 20 runs.** Ten new cases, each once with and once without the skill.

It could show a large and steady difference for this model, and nothing about small differences or long real work. The closing example of the skill is the case behind Brain's second question, so it would be an unfair test. The owner has not approved a trial, and none has started.

## Limits

One evaluator read the skill. A clear instruction can still be ignored, and an unclear one can still be followed as intended.
