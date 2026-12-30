# Evaluation of Brain PR 133

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 133](https://github.com/banking-lab/brain/pull/133), which answers our findings on [PR 121](../2026-12-30-brain-pr-121/README.md) and [PR 115](../2026-12-30-brain-pr-115/README.md) and widens a draft check from brain PR 120
- **Brain commits:** [`4387d01d3aa4e4b7d1794c66dd98e2993478f693`](https://github.com/banking-lab/brain/commit/4387d01d3aa4e4b7d1794c66dd98e2993478f693) (before), [`8164d70611811e34aadb7cd7e2eefc95245eafdf`](https://github.com/banking-lab/brain/commit/8164d70611811e34aadb7cd7e2eefc95245eafdf). For the draft check the version before is [`75f55d00e5f7ee4dc431805285876b30b707f7e2`](https://github.com/banking-lab/brain/commit/75f55d00e5f7ee4dc431805285876b30b707f7e2).

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No regression and no reason to revert. The four findings on the skill are closed in its text. The warning and the draft check do what Brain says. Two gaps are worth a follow-up: the skill does not say whether an option that the owner picked counts as the owner's words, and the draft check misses the most common way in which the evidence notes say that a text is silent.

| Question | Result |
|---|---|
| 1. Are the four findings on the skill closed? | **Yes, in the text.** Whether an agent follows it is unknown |
| 2. Does the draft check list claims that a text has no rule, without a flood? | **Yes.** 36 more sentences, one clearly wrong. A common form is still missed |
| 3. Is the warning silenced only by an open task that the record names in backticks? | **Yes among tasks.** An edit to a check, skill or method note also silences it, as documented |
| 4. Do the tests catch the breakages that we reported? | **Yes, all that still apply,** including the last reader |

## 1. The skill

| Finding on PR 121 | Now |
|---|---|
| Nothing keeps the owner's words | **Closed.** Date, question as the owner saw it and the deciding words go to the log. Whoever has the message compares the fresh reader's answer with it |
| Open questions have no home | **Closed.** They go to Owner-Choices. The three that we named are there as 59, 61 and 62 |
| It does not say whose words count | **Closed.** Only the owner's own message, or an exact copy that the platform marks as the owner's |
| A yes with a condition, and a short yes to several questions | **Closed.** Each settles only what its words cover |

The entry on standing guidance now quotes the owner, and the entry on vendor software says that the words are not on record. That is honest. We cannot check the quote, because we have not seen the message.

**What is left:**

1. **A picked option is not covered.** An owner often answers by choosing one of several options that an agent wrote. The decision log has such an entry: "Chosen 'Decide in stages, keep it held'". Under the new text a strict agent could refuse it, because it is no message, and a loose one could record the agent's explanation as the owner's words. Suggestion: "An option that the owner picked counts. Record the question, the options and the one picked."
2. **The closing example still shows only the old point.** It separates a settled part from an open one, but shows no entry with question, words and date. A short example entry would teach the new step better than its long paragraph.

## 2. Claims that a text says nothing

We compared both versions of the pattern on the 107 research and specification notes at `75f55d0`.

| | Before | After |
|---|---:|---:|
| Sentences listed | 277 | 311 |
| Lines listed, of 7,388 | 258 | 294 |
| Notes with at least one listed line | 65 | 67 |

- **Few false matches.** Of the 36 new sentences one claims no absence. Three more say that a law gives no right or no protection, which is a matter of judgment. This agrees with Brain, which counts 35. Our way of splitting sentences may explain the difference.
- **No flood.** No note gets more than four additional lines. On the notes written after `75f55d0`, which could not shape the pattern, it adds three sentences, and all three are real claims.
- **The older part causes most of the noise.** On the same later notes it lists 11 sentences, and by our reading five of them are no such claim, for example "an order that is not found".

**The most useful addition would be the passive form.** "Pending transfers are not mentioned" and "Death is not mentioned" are the usual way in which the evidence tables say that a text is silent. At `8164d70` we found 57 sentences with "not mentioned", "named", "addressed", "defined", "stated" or "said" that the check passes over, 54 of them in lines that are not listed for another reason. 56 of the 57 stand in research notes, and by our reading nearly all are claims of absence. That is more than the 36 that this change adds. Leave out "not settled" and "not covered", because the rules use them for payments and customers.

**Two small points:**

- "Regulation" is not in the list of legal texts, so "The regulation sets no period" passes. The vault has no such sentence today.
- "The law orders the bank to pay no later than Monday" would be listed without need. The vault has no such sentence either.

## 3. The warning

We ran the real delivery command on 25 small changes. It stayed silent for a new or older open task, queued or blocked, that the record names in backticks. It appeared when the task was done, closed in the same change, unknown, named without backticks or named only in another record. A damaged queue also makes it appear. The warning never blocked.

**On past changes it now finds what it missed.** It would have appeared for all 10 of the first 113 changes that recorded a weakness and improved no check. Before, it was 7. In the 16 changes to main after those it appears once, for a weakness that the record leaves open on purpose.

**Any mention counts.** "This is not part of `some-task`, and nobody takes it up" silences it too, and so does an older task that the record names only as context. This did not happen in the changes that we replayed. It follows from the limit that Brain states. Suggestion, if it ever happens: accept the task only in the Resume field, which says what comes next.

## 4. Do the tests catch the breakages?

We made 32 deliberate breakages, one at a time. The tests caught 30.

- **All that we reported on PR 115 are caught now,** where the code still exists: only the last reader counts, and only the first of several records is looked at. The third, a removed task that silences the warning, cannot occur any more.
- **Two pass:** only the last of several records is looked at, and the task counts only in the Resume field. The first is minor. The second would be a choice and not a fault, but the documentation says "the record", so a test could fix it.

## 5. The trial for ingest-directive

**We still recommend it, with the same size: 18 runs with `claude-sonnet-5-6`.** The skill decides what counts as an owner's approval, so a mistake there costs more than one in most other instructions. Add the sentence on picked options first, so that the round tests the final text.

| Part | Runs |
|---|---:|
| Eight new made-up owner messages, once without the skill and once with it | 16 |
| Rehearsals on a separate message | 2 |

- **One change to the plan.** We would no longer compare with the commit before PR 121, because many other changes came since. Both sides use the same later commit, and one side lacks the skill and the lines that point to it. The difference is saved and fixed before the first run.
- **Messages:** two with a condition or an end date, two with a short yes to several questions, two that mix something settled with a suggestion, and two that settle nothing, one of them a report by another agent. They stay hidden until all runs are graded.
- **Main measure:** the number of messages with a false decision, meaning something recorded as decided that the owner did not settle.
- **Other measures:** settled facts that are missing, and entries that a later reader can check, with date, question and deciding words.
- **Reading:** at least six messages must differ, all in favour of the skill, to call it better on a measure. Any false decision with the skill is worth a look by itself.

**It could show** whether agents open the skill, whether they keep the owner's words, a large effect on false decisions, and a clear failure of the skill.

**It could not show** a small effect, an effect for other models, which sentence of the skill helps, or that it is safe. The other instructions already say that an approval is recorded only when the owner has decided, and the log now has an entry that quotes the owner. So the side without the skill may make no false decision either. Then the round says only that the messages were too easy, and the measure on checkable entries is what remains.

No run has been made or approved.

## Limits

- One evaluator read the texts, sorted the sentences and wrote the probes after reading the code.
- The skill was read, not tried.
- The replay used today's checks on older commits. In 14 early ones today's check stops before the warning, because their records are missing or have another form. The first change has no earlier version. None of these 15 is among the 10.

## Checks run

Brain's 230 tests, note links and research check pass at `8164d70`. Its hosted audit passed there and on the reviewed head `a6491a1`, which has the same files.
