---
name: track-upstream
description: Find, reproduce and log bugs, missing features and friction in the open-source tools we use. Use in any task as soon as such a tool blocks you, surprises you or needs a workaround, whenever you install, update or try one, and in the weekly review.
---

# Track upstream

Read [AGENTS.md](../../../AGENTS.md) and the [list of findings](../../../docs/Upstream/README.md) first. The owner tests each finding and reports it personally. Never post, react or open anything in another project. Reading their public pages is fine. Do not call a model.

## While you work with a tool

Note each moment when the tool did something wrong, when we had to build what it lacks, and when a message, a default or the documentation cost you a wrong turn. Say who was affected: people, agents or both. An agent's wrong turn counts as much as a person's.

This holds in every task, whatever it is about. A workaround for a tool is always a note. Whoever writes it treats the note as below in the same work, before asking for review. Unblock the task first if you must, but don't leave the note to the weekly review. Link the finding next to the workaround, so that it can go when the tool is fixed.

## For each note

1. [Search the project](#search-the-project), before you spend time on anything else. If it is fixed in a release, update instead. If it was declined on purpose or is already reported, and we have nothing new to add, write no page. Link it below the table, with any pull request that works on it. If our example adds something, say so on the page and name the issue where it fits.
2. Reproduce it with the newest release, in an empty folder, without our code. If you can't, drop it.
3. Try to prove yourself wrong. Read the tool's documentation and the code concerned. A connection that seems open may lead nowhere, and a limit may be intended. If it is intended, ask whether a better message or option would have helped.
4. Write one page in docs/Upstream in the form of the existing ones. Run its steps exactly as written and paste what you saw. Say what you did not find out.
5. Add its row to the list and run `make docs`.

## Search the project

The owner's time is wasted on work that somebody else is doing, and on what the maintainers already fixed or refused. Search with at least three different words: the symptom, the cause and the name of the file, option or message. Read all titles of each search, and narrow the words when there are too many pages. Open every match that could concern our case, because a title doesn't tell how it ended. Search for the code or check that you describe too: somebody wrote it, and their pull request says why.

- **Open issues**: who is assigned, which pull requests are linked, and who offered in a comment to do it.
- **Open pull requests**: what a likely one changes, and what its reviewers want.
- **Closed issues**: why it was closed. One that was closed as fixed while our example still fails is the strongest evidence a page can have.
- **Closed pull requests**: the merged ones, which may only wait for a release, and those that were never merged. The latter show what the maintainers refused and how they want to be approached.

Record it on the page under *Known upstream*, in this form:

- `**Open.**` and what you found.
- `**Closed.**` and either `Nothing matched.` or a list. Each line starts with the outcome and links the match: `- **Declined**: [issue 1](https://…)` and what it means for our finding. The outcomes are *Fixed*, *Merged*, *Declined*, *Duplicate*, *Stale*, *Moved* and *Unclear*. Use *Unclear* when no reason is given. Never guess one.
- `Searched YYYY-MM-DD, open and closed: "word", "other word", "third word".` Then name what you did not read.

What was declined on purpose is not offered to the owner as work, unless our example shows something that the maintainers had not seen. Then say what is new. If a page exists already, its status becomes *Declined*.

### Is somebody already on it?

Put the answer in the list under *Being worked on*:

- **No**: nobody was found.
- **Partly**, with a link: somebody has a part of it, or a maintainer is assigned but no fix for our case is in sight. Say on the page what is left for us.
- **Yes**, with a link: a pull request covers it, by its description or by a test. We follow it and propose no work of our own. The status *Ready to test* becomes *Tracking*. *Confirmed* and *Reported* stay, because they record what the owner did.

## The weekly review

1. Read the open findings. Skip *Fixed* and *Declined*.
2. Look up the newest release of each tool in the table of tools. If it is newer than the one reviewed, run the steps of that tool's open pages with the new version. Update the version, the date and the output on the page, or set the status to *Fixed in* that version. Then read the release notes for anything we built ourselves.
3. For each open finding, and each known problem linked below the table, [search the project](#search-the-project) again, with the words on the page, for what is new or was closed since the last search. Read the linked issues and pull requests. Update the page, its search date and the list:
   - Merged and released: run the page's steps with that version, then set *Fixed in* if they pass.
   - Merged only: keep *Tracking* and say that it waits for a release.
   - The maintainers refused the change itself: set *Declined*, unless we have something new for them.
   - They refused only this solution: say what they want instead. The finding is open to us again, as below.
   - Given up by its author, or quiet for two months: say so. The finding is open to us again, so set *Being worked on* to *No* or *Partly*, and *Tracking* back to *Ready to test*. *Confirmed* and *Reported* stay.
4. Search our own merged pull requests, notes and reports since the last review for workarounds and complaints about these tools that never became a finding. Treat each as a note above.
5. Update the table of tools only if something changed. Deliver as AGENTS.md describes.

If only search dates changed, open no pull request and send no message. Otherwise tell the owner in a few lines what is new, what is fixed, what somebody else now works on and which page to test first. Recommend only pages that nobody is on.

## What the check cannot see

`make docs` refuses an incomplete or unlisted page, one that lacks the record of open and closed matches, work of somebody else named without a link, and an installed tool whose version differs from the one in the list. It cannot tell whether you looked hard enough, whether a page is true or whether a note was left out. The reviewer of a pull request asks for that.
