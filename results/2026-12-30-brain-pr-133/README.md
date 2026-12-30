# Evaluation of Brain PR 133

- **Date:** 2026-12-30. **Model run:** none.
- **Pull request:** [brain PR 133](https://github.com/banking-lab/brain/pull/133), which answers our findings on [PR 121](../2026-12-30-brain-pr-121/README.md) and [PR 115](../2026-12-30-brain-pr-115/README.md) and widens a draft check from brain PR 120
- **Brain commits:** [`4387d01d3aa4e4b7d1794c66dd98e2993478f693`](https://github.com/banking-lab/brain/commit/4387d01d3aa4e4b7d1794c66dd98e2993478f693) (before), [`8164d70611811e34aadb7cd7e2eefc95245eafdf`](https://github.com/banking-lab/brain/commit/8164d70611811e34aadb7cd7e2eefc95245eafdf). For the draft check the version before is [`75f55d00e5f7ee4dc431805285876b30b707f7e2`](https://github.com/banking-lab/brain/commit/75f55d00e5f7ee4dc431805285876b30b707f7e2).

All probes ran in disposable copies. Nothing was written to Brain.

## Verdict

No regression and no reason to revert. The four findings on the skill are closed in its text. The warning and the draft check do what Brain says. Two gaps are worth a follow-up: the skill does not say whether an option that the owner picked counts as the owner's words, and the draft check misses two common ways in which the evidence notes say that a text is silent.

| Question | Result |
|---|---|
| 1. Are the four findings on the skill closed? | **Yes, in the text.** Whether an agent follows it is unknown |
| 2. Does the draft check list claims that a text has no rule, without a flood? | **Yes.** 36 more sentences, one clearly wrong. Two common forms are still missed |
| 3. Is the warning silenced only by an open task that the record names in backticks? | **Yes among tasks.** An edit to a check, skill or method note also silences it, as documented |
| 4. Do the tests catch the breakages that we reported? | **Yes, all that still apply,** including the last reader |

## 1. The skill

| Finding on PR 121 | Now |
|---|---|
| Nothing keeps the owner's words | **Closed.** Date, question as the owner saw it and the deciding words go to the log. Whoever has the message compares the fresh reader's answer with it |
| Open questions have no home | **Closed.** They go to Owner-Choices. The three that we named are there as 59, 61 and 62 |
| It does not say whose words count | **Closed.** Only the owner's own message, or an exact copy that the platform marks as the owner's |
| A yes with a condition, and a short yes to several questions | **Closed.** Each settles only what its words cover. For a bare yes to several questions the text could add: ask again |

The entry on standing guidance now quotes the owner, and the entry on vendor software says that the words are not on record. That is honest. We cannot check the quote, because we have not seen the message.

**What is left:**

1. **The text does not mention a picked option.** An owner often answers by choosing one of several options that an agent wrote. Brain's log already treats this well: the entry on held money of 30 December 2026 keeps the question, what the owner was told, the option picked and the others. The skill says only that "the owner's own message settles something". Read strictly, that leaves a picked option out. We saw no harm from it. Suggestion: write the existing practice into the skill, for example "An option that the owner picked counts. Record the question, the options and the one picked."
2. **The closing example still shows only the old point.** It separates a settled part from an open one, but shows no entry with question, words and date. A short example entry would teach the new step better than its long paragraph.
3. **The last comparison is often made by the author.** Step 5 asks whoever has the owner's message to compare. That is right, because the reader cannot, but it is usually the agent that wrote the entry. The skill could say so in the record.

## 2. Claims that a text says nothing

We compared both versions of the pattern on the 107 research and specification notes at `75f55d0`.

| | Before | After |
|---|---:|---:|
| Sentences listed | 277 | 311 |
| Lines listed, of 7,388 | 258 | 294 |
| Notes with at least one listed line | 65 | 67 |

- **Few false matches.** Of the 36 new sentences one claims no absence. Three more say that a law gives no right or no protection, which is a matter of judgment. This agrees with Brain, which counts 35. Our way of splitting sentences may explain the difference. Two sentences are no longer listed, and neither says that a text is silent.
- **No flood.** No note gets more than four additional lines. On the text that reached main after `75f55d0` it adds three sentences, and all three are real claims. That text was already public on branches when the pattern was written, so it is no blind test.
- **The older part causes most of the noise.** On the same later text it lists 11 sentences, and by our reading five of them are no such claim, for example "an order that is not found".

**Two more forms would add more than this change did.** We counted what the check passes over at `8164d70`:

- **The passive form,** such as "Pending transfers are not mentioned". We found 57 sentences with "not mentioned", "named", "addressed", "defined", "stated" or "said". 56 stand in research notes, 49 of them in Lifecycle-Evidence, Holder-Event-Evidence and Joint-Account-Evidence. By our reading nearly all say that a text is silent. Leave out "not settled" and "not covered", because the rules use them for payments and customers.
- **"It" or "they" instead of the text,** such as "It does not say which event makes a transfer". The pattern wants a word like "law" or "text" in front. We found 39 such sentences in research notes and 14 in the specifications. In the research notes nearly all are such claims.

**Two small points:**

- "Regulation" is not in the list of legal texts, so "The regulation sets no period" passes. The vault has no such sentence today.
- "The law orders the bank to pay no later than Monday" would be listed without need. The vault has no such sentence either.

## 3. The warning

We ran the real delivery command on 25 small changes. It stayed silent for a new or older open task, queued or blocked, that the record names in backticks. It appeared when the task was done, closed in the same change, unknown, named without backticks or named only in another record. A damaged queue also makes it appear. The warning never blocked.

**On past changes it now finds what it missed.** It would have appeared for all 10 of the first 113 changes that recorded a weakness and improved no check. Before, it was 7. In the 16 changes to main after those it appears once, for a weakness that the record leaves open on purpose.

**Any mention counts.** "This is not part of `some-task`, and nobody takes it up" silences it too, and so does an older task that the record names only as context. This did not happen in the changes that we replayed. It follows from the limit that Brain states. Suggestion, if it ever happens: accept the task only in the Resume field, which says what comes next.

**The other corrections are in place.** Both phrases about our trials now match our report. History-Review counts as a method note. Legal-Interpretation, Book-Review and Message-Audit stay out, for the reason that we gave ourselves. The review question now allows that the evidence does not decide.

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

The messages, the hidden task and the main measure stay as in [the first plan](../2026-12-30-brain-pr-121/README.md#4-proposed-trial): six messages mix something settled with something that is not, and two settle nothing. The task mentions neither the skill nor the distinction. Two things change:

- **The comparison.** The commit before PR 121 is too old now, because many other changes came since. Both sides use the same later commit. One side lacks the skill and everything that names it or repeats its content: the lines in the main instructions and the handoff, the list of skills in Brain's script, and the records in the findings log and the decision log. The git history must not show it either. The difference is saved and fixed before the first run.
- **One more count.** For each decision that is recorded we also note whether date, question and deciding words are there. This mostly shows whether agents follow the new step. It is no evidence of better decisions.

**Reading.** Only the main measure decides: messages with a false decision, meaning something recorded as decided that the owner did not settle. At least six messages must differ, all in favour of the skill, to call it better. Missing facts and complete entries are described and decide nothing. Any false decision with the skill is worth a look by itself.

**It could show** whether agents open the skill, whether they keep the owner's words, a large effect on false decisions, and a clear failure of the skill.

**It could not show** a small effect, an effect for other models, which sentence of the skill helps, or that it is safe. The other instructions already say that an approval is recorded only when the owner has decided. So the side without the skill may make few false decisions, and then the round cannot show that the skill is better. It would still show whether agents use it.

No run has been made or approved.

## Limits

- One evaluator read the texts, sorted the sentences and wrote the probes after reading the code.
- The skill was read, not tried.
- The replay used today's checks on older commits. In 14 early ones today's check stops before the warning, because their records are missing or have another form. The first change has no earlier version. None of these 15 is among the 10.

## Checks run

Brain's 230 tests, note links and research check pass at `8164d70`. Its hosted audit passed there and on the reviewed head `a6491a1`, which has the same files.
