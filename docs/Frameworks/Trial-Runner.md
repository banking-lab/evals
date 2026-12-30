# Isolated trial runner

Status: tested with scripted agents and with a scripted model. The connection to a [real model](#run-a-model-on-a-subscription) first worked in a [single trial](../Evaluation-Log.md#single-locked-trial) on 2026-12-30.

The [runner](../../frameworks/trials/runner.py) gives each trial a new container with no network and no host folders. The [grader](../../frameworks/trials/grade.py) reads the answer key later, after the containers are gone. The runner has no option that accepts a key.

## Run it

Use Linux with a local Docker daemon, Python 3.13, make, a C compiler and a full Brain clone at ../brain. The checks compile one small attack for x86-64.

| Command | Expected result |
|---|---|
| `make trials` | Pulls the pinned image if needed, attacks the runner and grader with scripted agents and prints one line per check. |
| `python3 frameworks/trials/runner.py benchmarks/trial-isolation/plan.json` | Runs the 12 public trials and prints the run folder under runs/trials. |
| `python3 frameworks/trials/grade.py RUN_FOLDER benchmarks/trial-isolation/key.json` | Prints verdicts, counts by arm and the paired result. Exits with an error if the comparison is withheld. |
| `make live` | Installs the pinned Claude Code and attacks the model connection with a scripted model. No account is used. |
| `python3 frameworks/trials/runner.py benchmarks/trial-isolation/brain-plan.json` | Runs the same two tasks with Brain before and after its shift-left change. Grade it with brain-key.json. |

## What a candidate can reach

| Area | Setting |
|---|---|
| Inputs | Only files listed in the plan and the arm's pinned Brain commit, read-only at /input. Host paths, case IDs and arm names are not staged. |
| Workspace | A new /work held in memory with a size cap. The rest of the file system is read-only. |
| Network | Loopback only. |
| Rights | Unprivileged user, no capabilities, no privilege gain, Docker's default system call filter. |
| Limits | Time, memory, processes, workspace and output. |

The candidate is its container's main program. When it ends, or the host stops it, the kernel ends everything it started. A separate idle container keeps the workspace and reads it only after that, so no cleanup code ever runs beside the candidate.

The runner reads the settings back from Docker before the candidate starts. Before and after each batch, a [probe](../../frameworks/trials/probe.py) searches a container for planted markers and open paths. It must find nothing in a clean container and must find a marker planted on purpose. Otherwise the run is unverified and the grader withholds the comparison.

## Plans, keys and evidence

A plan fixes the image digest, limits, agent, cases, arms and repeats. Unknown fields, symlinks and paths outside the plan folder are refused. The arm that goes first alternates between pairs. Every trial runs once, without retries.

Each key carries a random canary that starts with `BLCANARY-`. The runner refuses to stage a file with that prefix. The grader voids a trial if the key's canary appears in its output, including files the runner rejected. The [public key](../../benchmarks/trial-isolation/key.json) is a synthetic example. Keep real keys outside both repositories.

A run folder holds the frozen manifest, one record per trial with evidence digests, and a summary. The runner prints the summary digest. Store that digest elsewhere, because someone who can edit the whole folder can also rewrite the summary.

| What happened | Verdict |
|---|---|
| Wrong or unreadable answer, error, timeout, too many turns, an answer over the model's limit, refusal, excess output or excess memory | Fail |
| Runner, Docker, Claude Code or isolation fault, a model service that does not answer, a stop from the host, altered evidence or leaked key | Invalid |
| Run interrupted | Cancelled |
| No record | Missing |

The time limit counts from the moment Docker reports that the candidate started. The grader compares exact labels, so its inconclusive count is always zero.

Any invalid, cancelled or missing trial withholds the comparison.

## Compare two Brain versions

Add a `brain` field that gives every arm a full commit ID, as in the [Brain plan](../../benchmarks/trial-isolation/brain-plan.json). Each candidate finds that commit's files at /input/brain. An arm sees no Git history, no commit ID supplied by the runner, no uncommitted work and no other version.

The [adapter](../../frameworks/trials/brain.sh) accepts only the sibling Brain clone and commits that descend from its pinned history. It reads Git objects, never the working tree. The runner checks the commit, every folder and every file against its Git ID. It refuses symlinks, submodules and files with a key marker. Paths and contents are staged. Executable permissions are not. Each record keeps the commit, the tree ID, the file count and a digest.

The files themselves can mention older commits, name the change or describe how it was meant to work. Read both versions before writing cases, because the agent may recognize its arm from them. Brain scripts that need Git or a writable checkout do not work in a trial.

## Run a model on a subscription

Claude Code runs on the host and the task runs in the container. The model gets one tool, `run`, which executes a command inside the container. Every built-in tool of Claude Code is turned off, and no skills, instruction files or other tool servers are loaded. The runner refuses to start on a computer with managed Claude Code settings, and refuses a prompt that Claude Code would expand from the host, such as one with `@`.

| Layer | What it does |
|---|---|
| One tool | The model can only send a command to [the runner](../../frameworks/trials/subscription.py), which passes it to the container. |
| Check at the start | Claude Code reports its version, model, tools, tool servers, skills and commands before the model starts. If anything differs from the plan, the trial is invalid and no command runs. |
| Check during the trial | An answer from another model, a tool that ran on Anthropic's servers or a command that the model did not ask for makes the trial invalid. A request for another tool is refused and recorded. |
| Container | No network, no host folders and no token, as described above. |
| Log | The host records every command and result. Commands and replies are signed, so a command in the container cannot plant another one or forge a reply. |

`make live` tests this with the real Claude Code program and a scripted model. It asks for 14 other tools, tries to reach host files, the internet and the token from the container, tries to forge the log and loosens eight settings one at a time.

To use a real model, the owner must first approve the number of trials.

1. On your own computer, run `claude setup-token` and approve it in the browser. It prints a token that uses your subscription and lasts one year. Treat it like a password and never paste it into a chat, a file in this repository or a pull request.
2. In the terminal that will run the trial, run `make trial-image claude`.
3. In the same terminal, enter `read -rs EVALS_CLAUDE_TOKEN && export EVALS_CLAUDE_TOKEN`, paste the token and press Enter. Nothing is shown or saved. For a cloud session, add `EVALS_CLAUDE_TOKEN` as an environment variable in the environment's settings instead. Everyone who uses that environment, and every command in its sessions, can read it there.
4. Run `python3 frameworks/trials/runner.py benchmarks/trial-isolation/model-plan.json --approve-trials 1`. This makes one trial with Haiku on a public case.
5. Read `t001/record.json` in the run folder. The connection works if the status is `completed` and the run says that isolation is verified.

The runner takes the token out of its environment, gives it only to Claude Code and searches the evidence for it in plain form afterwards. If the token appears there, the evidence is blanked and the run is void.

Usage counts against the plan's limits. Anthropic says those limits [assume ordinary, individual use](https://code.claude.com/docs/en/legal-and-compliance) of Claude Code, that subscription sign-in is meant for ordinary use of its own applications, and that developers who build products or services should use an API key. It documents the token [for scripts](https://code.claude.com/docs/en/authentication#generate-a-long-lived-token). It gives no number for ordinary use, so keep rounds small. Checked on 2026-12-29.

## Limits

- Containers share the host kernel. Use a separate virtual machine without private data for an untrusted agent.
- A stop from the host is recognized from Docker's recent event history. If Docker restarts or is very busy, such a stop can look like an agent error.
- Docker does not report every memory kill. The record then says `agent_error` instead of `memory_limit`. Both are failures.
- If the runner itself is killed or loses Docker, its containers and volumes can remain. Find them with the label `banking-lab.trial-run=RUN_ID`, where RUN_ID is the name of the run folder.
- A slow host still slows the candidate down after it starts. Compare the recorded times between arms.
- The probe searches the first 8 MB of each file. It tests the paths it knows and cannot prove that no other path exists.
- The history check for Brain trusts the parent records in the local clone. The staged contents do not depend on it, because they are checked against the pinned ID.
- The canary catches copied keys, not paraphrased or encoded answers. The runner cannot tell whether a staged file gives the answer away in other words.
- The block on other tools is a setting of Claude Code that the runner checks. It is not a separate sandbox around Claude Code. A fault in Claude Code itself could get past it, so the version is pinned.
- Claude Code adds a short note to the conversation with the date, the host's system version and the name of an empty temporary folder. It is alike in every arm.
- The runner cannot always tell a slow model from a stalled service. If no answer has begun for 60 seconds or a request is being retried when the time runs out, the trial is invalid. If an answer stalls halfway, it is a timeout and counts as a failure. If a cut-off answer is followed by a lost connection, that can also count as a failure.
- The runner looks for managed settings on the computer. It does not check for settings that a Team or Enterprise account sends from the server.
- The connection limits time and turns, not tokens or money. The record keeps the token counts that Claude Code reports.
- The scripted arms prove that staging and scoring work. Their scores say nothing about a skill.
