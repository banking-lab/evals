# Isolated trial runner

Status: working with scripted agents only. It has never run a model. A plan that names any other agent kind is refused.

The [runner](../../frameworks/trials/runner.py) gives each trial a new container with no network and no host folders. The [grader](../../frameworks/trials/grade.py) reads the answer key later, after the containers are gone. The runner has no option that accepts a key.

## Run it

Use Linux with a local Docker daemon, Python 3.13, make and a C compiler. The checks compile one small attack for x86-64.

| Command | Expected result |
|---|---|
| `make trials` | Pulls the pinned image if needed, attacks the runner and grader with scripted agents and prints one line per check. |
| `python3 frameworks/trials/runner.py benchmarks/trial-isolation/plan.json` | Runs the 12 public trials and prints the run folder under runs/trials. |
| `python3 frameworks/trials/grade.py RUN_FOLDER benchmarks/trial-isolation/key.json` | Prints verdicts, counts by arm and the paired result. Exits with an error if the comparison is withheld. |

## What a candidate can reach

| Area | Setting |
|---|---|
| Inputs | Only files listed in the plan, read-only at /input. Host paths, case IDs and arm names are not staged. |
| Workspace | A new /work held in memory with a size cap. The rest of the file system is read-only. |
| Network | Loopback only. |
| Rights | Unprivileged user, no capabilities, no privilege gain, Docker's default system call filter. |
| Limits | Time, memory, processes, workspace and output. |

The candidate is its container's main program. When it ends, or the host stops it, the kernel ends everything it started. A separate idle container keeps the workspace and reads it only after that, so no cleanup code ever runs beside the candidate.

The runner reads the settings back from Docker before the candidate starts. Before and after each batch, a [probe](../../frameworks/trials/probe.py) searches a container for planted markers and open paths. It must find nothing in a clean container and must find a marker planted on purpose. Otherwise the run is unverified and the grader withholds the comparison.

## Plans, keys and evidence

A plan fixes the image digest, limits, agent, cases, arms and repeats. Unknown fields, symlinks and paths outside the plan folder are refused. The arm that goes first alternates between pairs. Every trial runs once, without retries.

Each key carries a random canary that starts with `BLCANARY-`. The runner refuses to stage a file with that prefix. The grader voids a trial if the key's canary appears in its output. The [public key](../../benchmarks/trial-isolation/key.json) is a synthetic example. Keep real keys outside both repositories.

A run folder holds the frozen manifest, one record per trial with evidence digests, and a summary. The runner prints the summary digest. Store that digest elsewhere, because someone who can edit the whole folder can also rewrite the summary.

| What happened | Verdict |
|---|---|
| Wrong or unreadable answer, error, timeout, excess output or excess memory | Fail |
| Runner, Docker or isolation fault, a stop from the host, altered evidence or leaked key | Invalid |
| Run interrupted | Cancelled |
| No record | Missing |

The time limit counts from the moment Docker reports that the candidate started. The grader compares exact labels, so its inconclusive count is always zero.

Any invalid, cancelled or missing trial withholds the comparison.

## Limits

- Containers share the host kernel. Use a separate virtual machine without private data for an untrusted agent.
- A stop from the host is recognized from Docker's recent event history. If Docker restarts or is very busy, such a stop can look like an agent error.
- Docker does not report every memory kill. The record then says `agent_error` instead of `memory_limit`. Both are failures.
- If the runner itself is killed or loses Docker, its containers and volumes can remain. Find them with the label `banking-lab.trial-run=RUN_ID`, where RUN_ID is the name of the run folder.
- A slow host still slows the candidate down after it starts. Compare the recorded times between arms.
- The probe searches the first 8 MB of each file. It tests the paths it knows and cannot prove that no other path exists.
- The canary catches copied keys, not paraphrased or encoded answers. The runner cannot tell whether a staged file gives the answer away in other words.
- A live agent needs a model connection, credentials outside the container and spending limits. None of these exist here. Adding them opens the network boundary and needs new tests and owner approval.
- Plans use local files. Staging a skill from a pinned brain commit is not implemented.
- The scripted arms prove that staging and scoring work. Their scores say nothing about a skill.
