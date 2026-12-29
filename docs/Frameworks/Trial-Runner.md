# Isolated trial runner

Status: working with scripted agents only. It has never run a model. A plan that names any other agent kind is refused.

The [runner](../../frameworks/trials/runner.py) gives each trial a new container with no network and no host folders. The [grader](../../frameworks/trials/grade.py) reads the answer key later, after the containers are gone. The runner has no option that accepts a key.

## Run it

Use Linux with a local Docker daemon, Python 3.13, make, a C compiler and a full Brain clone at ../brain. The checks compile one small attack for x86-64.

| Command | Expected result |
|---|---|
| `make trials` | Pulls the pinned image if needed, attacks the runner and grader with scripted agents and prints one line per check. |
| `python3 frameworks/trials/runner.py benchmarks/trial-isolation/plan.json` | Runs the 12 public trials and prints the run folder under runs/trials. |
| `python3 frameworks/trials/grade.py RUN_FOLDER benchmarks/trial-isolation/key.json` | Prints verdicts, counts by arm and the paired result. Exits with an error if the comparison is withheld. |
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
| Wrong or unreadable answer, error, timeout, excess output or excess memory | Fail |
| Runner, Docker or isolation fault, a stop from the host, altered evidence or leaked key | Invalid |
| Run interrupted | Cancelled |
| No record | Missing |

The time limit counts from the moment Docker reports that the candidate started. The grader compares exact labels, so its inconclusive count is always zero.

Any invalid, cancelled or missing trial withholds the comparison.

## Compare two Brain versions

Add a `brain` field that gives every arm a full commit ID, as in the [Brain plan](../../benchmarks/trial-isolation/brain-plan.json). Each candidate finds that commit's files at /input/brain. An arm sees no Git history, no commit ID supplied by the runner, no uncommitted work and no other version.

The [adapter](../../frameworks/trials/brain.sh) accepts only the sibling Brain clone and commits that descend from its pinned history. It reads Git objects, never the working tree. The runner checks the commit, every folder and every file against its Git ID. It refuses symlinks, submodules and files with a key marker. Paths and contents are staged. Executable permissions are not. Each record keeps the commit, the tree ID, the file count and a digest.

The files themselves can mention older commits, name the change or describe how it was meant to work. Read both versions before writing cases, because the agent may recognize its arm from them. Brain scripts that need Git or a writable checkout do not work in a trial.

## Limits

- Containers share the host kernel. Use a separate virtual machine without private data for an untrusted agent.
- A stop from the host is recognized from Docker's recent event history. If Docker restarts or is very busy, such a stop can look like an agent error.
- Docker does not report every memory kill. The record then says `agent_error` instead of `memory_limit`. Both are failures.
- If the runner itself is killed or loses Docker, its containers and volumes can remain. Find them with the label `banking-lab.trial-run=RUN_ID`, where RUN_ID is the name of the run folder.
- A slow host still slows the candidate down after it starts. Compare the recorded times between arms.
- The probe searches the first 8 MB of each file. It tests the paths it knows and cannot prove that no other path exists.
- The history check for Brain trusts the parent records in the local clone. The staged contents do not depend on it, because they are checked against the pinned ID.
- The canary catches copied keys, not paraphrased or encoded answers. The runner cannot tell whether a staged file gives the answer away in other words.
- A live agent needs a model connection, credentials outside the container and spending limits. None of these exist here. Adding them opens the network boundary and needs new tests and owner approval.
- The scripted arms prove that staging and scoring work. Their scores say nothing about a skill.
