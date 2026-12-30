---
name: track-upstream
description: Find, reproduce and log bugs, missing features and friction in the open-source tools we use. Use whenever you install, update, try or build on such a tool, when one surprises you, and in the weekly review.
---

# Track upstream

Read [AGENTS.md](../../../AGENTS.md) and the [list of findings](../../../docs/Upstream/README.md) first. The owner tests each finding and reports it personally. Never post, react or open anything in another project. Reading their public pages is fine. Do not call a model.

## While you work with a tool

Note each moment when the tool did something wrong, when we had to build what it lacks, and when a message, a default or the documentation cost you a wrong turn. Say who was affected: people, agents or both. An agent's wrong turn counts as much as a person's. When you finish, treat each note as below.

## For each note

1. Reproduce it with the newest release, in an empty folder, without our code. If you can't, drop it.
2. Try to prove yourself wrong. Read the tool's documentation and the code concerned. A connection that seems open may lead nowhere, and a limit may be intended. If it is intended, ask whether a better message or option would have helped.
3. Search the project's public issues, open and closed, with several words. If it is reported and we have nothing to add, link it in the list and write no page. If our example adds something, say so on the page and name the issue where it fits.
4. Write one page in docs/Upstream in the form of the existing ones. Run its steps exactly as written and paste what you saw. Say what you did not find out.
5. Add its row to the list and run `make docs`.

## The weekly review

1. Read the open findings. Skip *Fixed* and *Declined*.
2. Look up the newest release of each tool in the table of tools. If it is newer than the one reviewed, run the steps of that tool's open pages with the new version. Update the version, the date and the output on the page, or set the status to *Fixed in* that version. Then read the release notes for anything we built ourselves.
3. Look at the linked issues for an answer, a fix or a refusal, and update the page.
4. Search our own merged pull requests, notes and reports since the last review for workarounds and complaints about these tools that never became a finding. Treat each as a note above.
5. Update the table of tools only if something changed. Deliver as AGENTS.md describes.

If nothing changed, open no pull request and send no message. Otherwise tell the owner in a few lines what is new, what is fixed and which page to test first.

## What the check cannot see

`make docs` refuses an incomplete or unlisted page, and an installed tool whose version differs from the one in the list. It cannot tell whether you looked hard enough, whether a page is true or whether a note was left out. The reviewer of a pull request asks for that.
