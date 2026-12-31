# Six changes to Brain's checks: PRs 206, 197, 228, 235, 242 and 256

- **Date:** 2026-12-31. **Model run:** none.
- **Brain commit:** `08fdbc132b8dadc8308f1696a97beba8372259b7`, which holds all six. The credential pattern was also compared with the one before PR 206, and the hosted check with the base it used before PR 256.
- **Method:** made-up inputs run through Brain's own functions in throwaway clones, counts over Brain's present notes, and one real merge built again. We set our own criteria. Brain's suggested tests are included.

## Verdict

No reason to revert any of them. PR 256 does all it claims. The other five catch their main case, and each has a way past it. The most important one is in PR 235: a reader who objected can be taken out of the table, and the owner's answer then passes.

| Change | Catches what it claims | Stops honest work | Way past it |
|---|---|---|---|
| [PR 206](https://github.com/banking-lab/brain/pull/206), leaked keys | 20 of the 25 kinds that we reported, none before | 11 of 36 honest texts are newly stopped, no present file | `secret:` and `TOKEN=`, and most other services |
| [PR 197](https://github.com/banking-lab/brain/pull/197), money given back twice | The question is printed for every checked draft. Its line list finds 4 of 25 sentences | Nothing is stopped, but 18% of all lines are listed | Any other word, such as "repays" |
| [PR 228](https://github.com/banking-lab/brain/pull/228), changed articles | Yes, 13 of 13 | No, 10 of 10 pass | One mention of the newer source silences a whole note. Shortening the table gives no warning |
| [PR 235](https://github.com/banking-lab/brain/pull/235), asking the owner | Yes, all of Brain's cases | 2 of 8 honest cases refused, both easy to solve | An objecting or pending reader is removed |
| [PR 242](https://github.com/banking-lab/brain/pull/242), three small gaps | Yes, all three | No | A number inside an answered range. A row that says a rule is missing |
| [PR 256](https://github.com/banking-lab/brain/pull/256), hosted check | Yes, 10 of 10 | No | None found |

## PR 235, the owner is asked last

Eleven false answers are refused: a pending or an objecting reader, a pass of an older text, a text that main changed after the pass, changed words, a risk added with the answer, an objection after the answer, question and answer in one commit, no question, an asked choice that the question does not cover, and one without an ID. Later work on main stops nothing.

These pass:

1. **A reader is removed.** A reader objects or is still pending. The next commit deletes that row, and the commit after it records the approval. The same works with a second question that leaves the reader out while the first one still holds the objection. Brain names a reader who was never listed as a limit. This reader was listed, and Git shows it. Suggestion: refuse an answer if an earlier commit of the branch, or another question on the same rule, holds an unfinished result of a reader who has no later pass.
2. **The commit of a reader is not looked up.** `1234567` passes although no such commit exists. Suggestion: ask that it exists and gives the recorded revision.
3. **A question in a hidden comment counts.** The decision log refuses comments. This note does not.
4. Two limits that Brain names itself: a risk committed before the answer, and an answer to a choice that stands only in the log.

These passes concern the record. An approval counts only with an independent review too, and our made-up rule had none, so Brain warned that it does not count yet. The reviewer of this report ran the whole delivery check on the removed objector, the second question, the unknown commit and the hidden comment. All four passed with that warning only.

Two honest cases are refused. If the question covers a whole note as a link, an approval of a rule in that note does not count as covered, and the message does not say why. A corrected full stop in a risk, committed with the answer, counts as a new risk.

## PR 197, money given back twice

The question itself is printed for every draft that somebody checks. The list of possible lines helps little. It misses 21 of our 25 sentences about money that goes back, such as "repays", "reverses the debit", "reimburses", "the hold expires" and "credits 50 EUR to the payer". It lists 7 of 12 sentences about something else, such as "the first release has no cards" and "returned no row". Over the specification notes it lists 1,623 of 9,092 lines, in 157 of 161 notes. A reader who trusts the list can miss a pair, and one who checks it reads mostly other things.

Suggestion: add the missing words, and drop "release" where it is a noun without a hold or money beside it. The check reads one note, so it cannot name the second sentence in another note. Whether readers find more pairs with the question is still unmeasured.

## PR 228, changed articles

All of Brain's suggested tests pass. A new row moved none of the 72 rule revisions that we compared, every ninth of 646, and a new amending source without a row is reported.

1. **One mention silences the whole note.** "S251 is a scan" is enough. In the present notes we count 60 citations of a changed article in notes that count as informed, on 59 lines. For 29 of them the line itself names neither the newer source nor the comparison. `informed.py` prints them. We did not judge whether they are right. Suggestion: ask for the newer source in the same row or section, or list these lines apart.
2. **A settled note stays settled.** A new citation of the same change in it gives no warning. Brain's note asks to read again, but nothing reminds anybody. Suggestion: record how many citations were read, or the revision of the note.
3. **The table can shrink in silence.** Taking VII.59 out of the row for S371 hides the only open place without a warning. So does a new settled row. Only the loss of a whole pair is reported.
4. **Folder 00 is not searched.** No note there cites a changed source today.
5. **Other ways to write an article.** 17 of 22 are not read. Brain names some of them as limits, such as a plain hyphen and an article before its text. Not named are "Art.14", "ARTICLE 14", "12 through 15", "12 & 14", a bold number and "Article VII. 59". A more tolerant search of the present notes gave six candidates. By reading them we found no missed place. The reviewer of this report searched for the unnamed forms and found none. So this can wait.

## PR 206, leaked keys

No key is lost: of 20,000 random keys in the old formats the new pattern finds every one that the old one found. Of our 25 earlier kinds five are still missed. Brain names four of them as limits: a bearer header, two encoded hyphens and UTF-16. It does not name a key over two lines.

1. **The plainest names are missing.** `secret: ...`, `"secret": "..."`, `TOKEN=...`, `SECRET_KEY_BASE=`, `DB_PASS=`, `MYSQL_PWD=`, `signing_key=` and `encryption_key=` with a random value of 12 or 32 signs all pass. Suggestion: add `secret` and `token` as whole names, only with a value of 20 signs or more that holds digits and letters.
2. **24 of 31 other formats are missed**, among them Docker, Vault, Databricks, Telegram, Notion, Atlassian and PuTTY. Brain's log says that keys without a known mark are invisible. An outside scanner with a kept list would cover more than another round of additions.
3. **The hosted check does not read the history.** It runs `validate.py` without a commit, so a key that was added and removed on a branch is found by the hook and by `finish.py` only. A push without the hook gets past it. This is older than PR 206.
4. **Honest texts.** Eleven of 36 are newly stopped, such as "password=min8characters", "api_key: rotation-in-90-days" and "password: changed-on-2026-12-30". Brain says so. No present file of Brain is stopped, and a reworded line passes. In 1,239 text files under `/usr/lib/python3` of our machine, which holds system packages, the number of stopped files rises from 3 to 15, mostly examples in documentation.

## PR 242, three small gaps

**Question numbers.** A number or letter used again is refused, also in bold or with a full stop, and a row under "Asked and waiting" may repeat it. Six forms pass: 147 inside the answered row "146 to 148", the retired number 4, two rows with overlapping ranges, "No. 153", "153, 154" and "0153". The first two matter, because an old number can stand in an old answer. `ids choice` counts them when it gives the next free number, but nothing refuses a number that somebody picks by hand. Suggestion: keep a written list of retired numbers for `check_vault.py`, which runs without Git history, and read answered ranges there. The range "132 to 135" needs an exception, because those four rightly stand again as rows of their own.

**Searches for a legal gap.** G018 needs no software searches. Without any one of the four conditions, or with another class, all three come back. A question about software that is marked *operational* instead of *behavior* still gets none.

**Rules without a place.** We took 15 of the 131 rules out of every table one by one, and `release.py` named each. A mention in prose does not count. Two rows do that should not: "STK-01, nobody has drawn a screen for it yet" and a range such as "STK-00 to STK-40". The line is information only. The exit code stays 0 and the hosted check does not show it, so somebody has to run the script and read it. The title of the merged commit says "refuse", which is true only for the numbers.

## PR 256, the hosted check

We built the merge of PR 255 again that had failed. Compared with the base of the event it is refused because of questions 142 and 146 to 148, which PR 253 had brought. Compared with main it passes. Also as claimed:

- An honest review after its text passes, also if main moves once more after the merge. A review in the same commit as its text is refused in both cases.
- A change without its own record is refused, also if another merge has just brought one.
- A run by hand on a task branch gives the same two answers.
- A test that needs a Git name fails in `validate.py` now. Before, it passed for a person whose Git knows a name.

We read but did not try one open point. GitHub does not start this workflow when somebody only changes the target branch of a pull request. The result against the old target then stays. `finish.py --merge-reviewed` checks against main again, so this matters only for a merge by another way.

## Limits

- One evaluator chose the inputs after reading the code. The counts show what can happen and not how often.
- Apart from the four cases named under PR 235, only the check of each change ran in the tries. Another check of Brain may still stop some of them. In the tries of PR 256 the advice of the delivery check was switched off, because it stops nothing.
- Conditions of a legal gap were changed in memory and not in the notes.
- Brain's unit tests were not run again. The hosted audit passed at the tested commit.
- No law or source was opened. The effect on agents and readers is not measured.

## Repeat it

CLONE is the absolute path of a full clone of Brain that may be changed, with its `main` at the tested commit or later. All keys are made up and put together at run time.

```sh
cd results/2026-12-31-brain-harness-changes/tries
python3 -B credentials.py CLONE [FOLDER ...]
python3 -B moneyback.py CLONE
python3 -B amended_articles.py CLONE
python3 -B informed.py CLONE
python3 -B asking_owner.py CLONE
python3 -B small_gaps.py CLONE
python3 -B hosted_check.py CLONE 99b74fad32b3c22af3a3c36ec9609a0d6faa8cc8
bash git_name.sh CLONE
```

`moneyback.py`, `amended_articles.py`, `informed.py` and `small_gaps.py` need CLONE checked out at the tested commit. `amended_articles.py` and `small_gaps.py` reset it. `hosted_check.py` needs the commits of PR 255, for example with `git fetch origin pull/255/head`, and takes about four minutes.
