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

1. Reproduce it with the newest release, in an empty folder, without our code. If you can't, drop it.
2. Try to prove yourself wrong. Read the tool's documentation and the code concerned. A connection that seems open may lead nowhere, and a limit may be intended. If it is intended, ask whether a better message or option would have helped.
3. Search the project's public issues, open and closed, with several words. If it is reported and we have nothing to add, link it below the table, with any pull request that works on it, and write no page. If our example adds something, say so on the page and name the issue where it fits.
4. Find out [whether somebody already works on it](#is-somebody-already-on-it).
5. Write one page in docs/Upstream in the form of the existing ones. Run its steps exactly as written and paste what you saw. Say what you did not find out.
6. Add its row to the list and run `make docs`.

## Is somebody already on it?

The owner's time is wasted on work that somebody else is doing. Look at all of these:

- Open pull requests, searched with several words and by the file concerned. Read what a likely one changes. A title is not enough.
- Merged pull requests and the changelog's unreleased part. The fix may only wait for a release.
- Each related issue: who is assigned, which pull requests are linked, and who offered in a comment to do it.

Put the answer in the list under *Being worked on*:

- **No**: nobody was found.
- **Partly**, with a link: somebody has a part of it, or a maintainer is assigned but no fix for our case is in sight. Say on the page what is left for us.
- **Yes**, with a link: a pull request covers it, by its description or by a test. We follow it and propose no work of our own. The status *Ready to test* becomes *Tracking*. *Confirmed* and *Reported* stay, because they record what the owner did.

On the page, under *Known upstream*, say what you found and end with the line `Issues and pull requests searched YYYY-MM-DD.` Name what you did not read, such as further pages of results.

## The weekly review

1. Read the open findings. Skip *Fixed* and *Declined*.
2. Look up the newest release of each tool in the table of tools. If it is newer than the one reviewed, run the steps of that tool's open pages with the new version. Update the version, the date and the output on the page, or set the status to *Fixed in* that version. Then read the release notes for anything we built ourselves.
3. For each open finding, and each known problem linked below the table, search again [whether somebody is on it](#is-somebody-already-on-it) and read the linked issues and pull requests. Update the page, its search date and the list:
   - Merged and released: run the page's steps with that version, then set *Fixed in* if they pass.
   - Merged only: keep *Tracking* and say that it waits for a release.
   - Closed without a merge, or quiet for two months: say so. The finding is open to us again, so set *Being worked on* to *No* or *Partly*, and *Tracking* back to *Ready to test*. *Confirmed* and *Reported* stay.
4. Search our own merged pull requests, notes and reports since the last review for workarounds and complaints about these tools that never became a finding. Treat each as a note above.
5. Update the table of tools only if something changed. Deliver as AGENTS.md describes.

If only search dates changed, open no pull request and send no message. Otherwise tell the owner in a few lines what is new, what is fixed, what somebody else now works on and which page to test first. Recommend only pages that nobody is on.

## What the check cannot see

`make docs` refuses an incomplete or unlisted page, one without a search date, work of somebody else named without a link, and an installed tool whose version differs from the one in the list. It cannot tell whether you looked hard enough, whether a page is true or whether a note was left out. The reviewer of a pull request asks for that.
