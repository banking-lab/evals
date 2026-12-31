# Brain PR 194, order on GitHub and finished tasks

- **Date:** 2026-12-31. **Model run:** none.
- **Pull request:** [brain PR 194](https://github.com/banking-lab/brain/pull/194), merged
- **Brain commit:** `ca7baabc158c2932188bf10dbebf4ed390c67fe7`, compared with `9f0c9d1cb95acbc0ce5fff2e81aa4dd96d30b867`
- **Method:** made-up issues, pull requests and queue changes in a throwaway clone, a replay of past queue changes, and reading. The real issues were only read.

The change does four things. It sorts issues and pull requests by kind and place, it adds a link from a pull request to the issue that it finishes, it stops a finished task from coming back, and it asks the shift-left skill to start from the words of the person who asked.

## Verdict

No reason to revert. We found no way for a stranger's text to change the pages through the script. Design work would be sorted wrongly once it starts.

| Brain's question | Answer |
|---|---|
| 1. Does the shift-left skill notice a delivery that leaves out part of the request, and stay light? | **Not measured.** The text is clear and asks nothing extra for a script fix. See points 3 to 5 |
| 2. Is a finished or removed task refused when it comes back? | **Yes**, and none of the 81 past changes to the queue would have been refused |
| 3. Do issues show one kind and one place, and what waits? | **Yes**, on the real pages on this day. The preview found nothing to change |
| 4. Can a stranger change the pages, or can the script overwrite a choice? | **We found no way for a stranger through the script.** On issues it does undo choices, as Brain intends. On pull requests it fills gaps. See below |

## What we tried as a stranger

An outsider's exact copy of an issue of the queue is left alone, with a lower number, as a past contributor, or when the real issue does not exist yet. Pull requests of outsiders are not read. The titles of outsiders are not printed. The copy stays visible among the open issues, though, with the same title and text. Only the missing labels and milestone tell it apart. A forged mark counts only after a member has added the label of the queue, or if a member's own issue ends with the pasted text. In the second case the issue with the lower number wins and the other one is closed. If that is the member's, their words are replaced. Brain names a part of this itself.

## Choices that the script undoes

On an issue of the queue the next run resets a title, a kind, a milestone or "needs your decision" that somebody set by hand, and it opens an issue again that somebody closed. Labels that it does not manage stay. Brain means it that way and says so in each issue: change the task and not the issue. On a pull request it keeps a kind and a milestone that are there. If somebody removes "later release" from an open one without a milestone, the label comes back.

## Findings

1. **Design work gets the wrong kind.** The script never gives the kind "design". A functional specification in `03-Product-Requirements` is sorted as "banking rules" and gets the right milestone. A pull request that changes only files in `04-Architecture` is sorted as "working method", also when it finishes the task for the technical design. It then gets no milestone, and the list of items without a place leaves it out. The same holds for `00-Vision`, `06-Evaluation-Strategy` and `08-Roadmap`. The notes say that a change to the list of the first release gives the milestone, but a pull request that changes only that file gets none. Suggestion: take the kind and the milestone from the finished task first.
2. **Other forms of a link.** "Closes" with the full address or the name of the repository is not recognised, so a second closing line is added. This is harmless. The opposite is not: "Closes #5" as code or in a hidden comment counts as a link, and no line is added. As far as we know GitHub ignores both, so the issue would stay open until the next run after the merge.
3. **The skill may not be opened.** Its description still speaks only of the research method. An agent that writes a page or a report may not see that the new text applies. Suggestion: name results for a person in the description.
4. **No way out.** The last step asks for an independent reader. Unlike the second step, it does not say what to do if there is none, or if the person's own words are out of reach.
5. **Questions count too.** A question to the owner counts as a result, so each one would need an independent reader. It is not clear whether that is meant.

The queue check compares names only, as Brain says. A damaged or doubled row passes it, but the handoff check refuses both.

The 6 tests for pull requests, the 33 tests for issues and the hosted check pass.

## Limits

- One evaluator chose the tries after reading the code. Nothing was written to GitHub, so timing between two merges was not tested.
- The effect of the new skill text on agents needs a trial with a model. We propose 8 runs without the new text first, and at most 16 more if they show the mistake. This has not been approved or run.
