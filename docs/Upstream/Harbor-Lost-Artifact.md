# Harbor: a lost answer is scored as 0

**Harbor 0.32.0. Bug. Checked 2026-12-30.**

## The ask

When the file to be graded cannot be copied out of the container, end the trial with an error instead of a score. A file that the agent never wrote should still count as 0. Also support files on a memory-only folder (`tmpfs`), or refuse such a path before the run.

## Before

The agent writes the right answer. Docker's copy command cannot read a tmpfs folder, so Harbor does not get the file. The separate grading container starts without it and gives 0. The summary shows a score of 0 and 0 exceptions, which looks exactly like a wrong answer. Only `artifacts/manifest.json` in the trial folder says `failed`. The [documentation](https://docs.harborframework.com/jobs/artifact-collection) describes that a failed copy does not fail the trial.

## After

The trial counts as an exception and has no score, or the file is copied and scored 1.

## What it improves

- An agent is not blamed for a fault of the setup, so averages stay honest.
- People see the cause in the summary and don't have to search each trial folder.

## Reproduce it

```sh
mkdir -p task/environment task/solution task/tests
echo "Write yes to /work/answer.txt." > task/instruction.md
cat > task/task.toml <<'EOF'
schema_version = "1.4"
artifacts = ["/work/answer.txt"]
[verifier]
environment_mode = "separate"
EOF
echo "FROM python:3.13-slim" > task/environment/Dockerfile
cat > task/environment/docker-compose.yaml <<'EOF'
services:
  main:
    tmpfs: ["/work"]
EOF
cat > task/solution/solve.sh <<'EOF'
#!/bin/bash
echo yes > /work/answer.txt
cat /work/answer.txt
EOF
printf 'FROM python:3.13-slim\nCOPY . /tests\n' > task/tests/Dockerfile
cat > task/tests/test.sh <<'EOF'
#!/bin/bash
if [ "$(cat /work/answer.txt)" = yes ]; then echo 1; else echo 0; fi > /logs/verifier/reward.txt
EOF
export HARBOR_TELEMETRY=0
uvx --python 3.13 harbor@0.32.0 run -p task -a oracle -o jobs --job-name lost -q
cat jobs/lost/task__*/agent/oracle.txt
grep -A3 answer.txt jobs/lost/task__*/artifacts/manifest.json
```

The `oracle` agent only runs `solve.sh`. We saw 1 trial, 0 exceptions and a mean of 0.000. The agent's own output says `yes`, and the manifest says `"status": "failed"`. For comparison, delete `task/environment/docker-compose.yaml`, add `RUN mkdir /work` to `task/environment/Dockerfile` and run it again with another job name. The score is then 1.

There is a way around it. Put a named tmpfs volume on `/work`, share it with a second service and collect the file from that service. That worked in [our tryout](../../results/2026-12-30-open-source-runners/README.md).

## Known upstream

**Open.** Yes, for another cause. [Issue 3924](https://github.com/harbor-framework/harbor/issues/3924) reports the same silent 0 for files over 5 GiB on Modal and asks that a failed copy never be scored. This example shows it on plain Docker in under a minute.

**Somebody is already on it, so we only follow it.** By their descriptions, these open pull requests do the following. We have not run our example against them.

- [3546](https://github.com/harbor-framework/harbor/pull/3546) ends the trial with an error when a required file cannot be copied. That is what we ask for. Reviewers still discuss how to treat a file that was never written. The last comment we saw is of 2026-12-03. It builds on another open one, [3544](https://github.com/harbor-framework/harbor/pull/3544), so it may take longer.
- [4387](https://github.com/harbor-framework/harbor/pull/4387) does the same only for folders, so not for this example.
- [4235](https://github.com/harbor-framework/harbor/pull/4235) no longer passes incomplete copies on to the grading container. The score would still be 0, with a warning.

None of the 13 pull requests that match "tmpfs" is about reading files from such a folder, judged by their titles. If 3546 is merged, this example should end in an error, and support for tmpfs would remain as a wish.

**Closed.** Nobody refused this:

- **Moved**: [pull request 3928](https://github.com/harbor-framework/harbor/pull/3928) solved the large files of issue 3924. Its author closed it in favor of the open [3548](https://github.com/harbor-framework/harbor/pull/3548). Neither is about plain Docker.
- **Fixed**: [issue 3675](https://github.com/harbor-framework/harbor/issues/3675) is about copies that land in the wrong folder of the host.
- **Fixed**: [issue 974](https://github.com/harbor-framework/harbor/issues/974) led to the separate grading container, which grades only what was copied out. It doesn't say what happens when a copy fails.

Searched 2026-12-30, open and closed: "artifact", "tmpfs", "docker cp", "download failed reward", "silent zero reward". Among the closed pull requests we read all 41 titles with "artifact" and all 19 unmerged ones for "artifact download failed reward".
