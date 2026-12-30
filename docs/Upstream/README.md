# Findings on the open-source tools we use

We are a user of these tools. Whenever one of them breaks, lacks something we had to build or wastes someone's time, it gets one page here. The owner tests each page, then opens the issue or pull request personally. Agents never contact these projects.

| Page | Tool and version | Kind | Who it affects | Known upstream | Being worked on | Status |
|---|---|---|---|---|---|---|
| [Processes survive a timeout on Alpine](Inspect-Alpine-Timeout.md) | Inspect AI 0.3.299 | Bug | Agents and people | Partly, in a [comment on issue 4971](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4971) | No | Ready to test |
| [A killed container looks like a failed command](Inspect-Killed-Container.md) | Inspect AI 0.3.299 | Bug | People who read scores | Partly, close to [issue 4709](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4709) | Partly, a maintainer is assigned and merged [a first part](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4740) | Ready to test |
| [A command run by a solver can fake a Docker error](Inspect-Printed-Docker-Error.md) | Inspect AI 0.3.299 | Bug | People whose solver runs an agent's program | Partly, [issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754) | No | Ready to test |
| [Memory-only volumes need an "unsafe" switch](Inspect-Memory-Volume.md) | Inspect AI 0.3.299 | Missing feature | People | Not found | No | Ready to test |
| [A lost answer is scored as 0](Harbor-Lost-Artifact.md) | Harbor 0.32.0 | Bug | People who read scores | Yes, [issue 3924](https://github.com/harbor-framework/harbor/issues/3924) for another cause | Yes, in [pull request 3546](https://github.com/harbor-framework/harbor/pull/3546) | Tracking |
| [A mistyped path is called a missing command](SkillEvaluator-Mistyped-Path.md) | SkillEvaluator 1.5.0 | Friction | People and agents | Not found | No | Ready to test |
| ["Before" and "after" do not count as a trigger](SkillEvaluator-Trigger-Words.md) | SkillEvaluator 1.5.0 | Friction | Agents that act on warnings | Not found | No | Ready to test |

*Being worked on* shows whether somebody else already has it. Skip those marked *Yes*, because we only follow them. *Partly* means that the page says what is left. *No* and *Not found* mean that the searches named on the page found nothing by its date, among open and closed issues and pull requests. Search again before you open one.

We also met problems that are already reported, so they have no page. Under Harbor's `no-network` setting a connection attempt seems to succeed although nothing gets through ([issue 3821](https://github.com/harbor-framework/harbor/issues/3821)). The open [pull request 3822](https://github.com/harbor-framework/harbor/pull/3822) says that it fixes this. An agent or a check that only tries to connect wrongly concludes that the network is open.

Inspect AI cuts long command output without saying so, and can keep far less than its limit. The second part is [issue 6158](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6158), open and marked as deferred. It has the cause, an example and a proposed fix. For the first part, the maintainers changed the documentation ([issue 4778](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4778)) and declined a flag for cut output ([pull request 4857](https://github.com/UKGovernmentBEIS/inspect_ai/pull/4857)). In our case 1,000,000 bytes under a limit of 65,536 came back as 16,961. A length below the limit therefore doesn't show that output is complete.

A failure of Docker can look like one of the command in Inspect AI. The open [issue 4754](https://github.com/UKGovernmentBEIS/inspect_ai/issues/4754), marked as deferred, covers this. We met it as exit code -9 when Docker's client is killed on the host. For the reverse, a fake Docker error, see the page above.

Inspect AI counts each unreadable byte of output as three. This is the open [issue 6781](https://github.com/UKGovernmentBEIS/inspect_ai/issues/6781), marked as deferred. Its author plans a pull request.

Inspect AI runs one `eval()` at a time in a process and says so in its error. That is a deliberate restriction, which cost us a separate process for every check.

Inspect AI starts slowly for short trials. We found no report of it and wrote no page, because we have no defect to show. The closed [issue 2870](https://github.com/UKGovernmentBEIS/inspect_ai/issues/2870) sounds similar, but its author traced it to searching the whole disk. With version 0.3.299 on our computer, one evaluation with one empty sample took 2 to 3 seconds, and starting, using and removing the same container with `docker compose` took 1.1. Inspect calls Docker 17 times, for example to read the settings again and to look for stopped containers. Putting 12 samples into one evaluation didn't help by itself, at 29 seconds one after another. Running four at a time did, at 8.5. Searched 2026-12-30, open and closed: "docker sandbox slow startup", "docker sandbox overhead", "docker compose slow" (first of four pages), "sandbox slow" and "docker startup" in titles.

## Tools

| Tool | Package | Version we use | Newest version reviewed | Reviewed |
|---|---|---|---|---|
| SkillEvaluator | `skillevaluator` | 1.5.0 | 1.5.0 | 2026-12-30 |
| Inspect AI | `inspect-ai` | 0.3.298 | 0.3.299 | 2026-12-30 |
| Harbor | `harbor` | Not installed | 0.32.0 | 2026-12-30 |

The review of SkillEvaluator covers only the schema check, the one part we use. `make docs` fails when an installed version differs from this table, so an update always brings a review.

## Add a finding

The [track-upstream skill](../../.agents/skills/track-upstream/SKILL.md) has the full procedure, which applies in every task that meets a problem and also runs every week on its own. In short:

1. Search the project's issues and pull requests, open and closed, and read the matches. Somebody may work on it, or the maintainers may have fixed or refused it. Reading is fine. Do not post, react or open anything.
2. Reproduce it with the newest release and without our code. A suspicion gets no page.
3. Copy the headings of an existing page: the ask, before, after, what it improves, reproduce it, known upstream. Keep it to one page. Write the steps for someone on their own computer, and run them exactly as written.
4. Add a row above. Name who is affected: people, agents or both.

The status moves from *Ready to test* to *Confirmed* when the owner has seen it, then to *Reported* with a link, and last to *Fixed in* a version or *Declined*. *Tracking* takes the place of *Ready to test* while somebody else's pull request covers the finding. It never replaces *Confirmed* or *Reported*. After an upgrade of a tool, run its open pages again.

## Before you start

The pages on Inspect AI and Harbor need Docker and [uv](https://docs.astral.sh/uv/). SkillEvaluator needs only uv. Run each page in a new empty folder. No page needs an account or calls a model.
