# SkillEvaluator: a mistyped path is called a missing command

**SkillEvaluator 1.5.0. Friction. Checked 2026-12-30.**

## The ask

When `skillevaluator tier1 NAME` gets a name that is neither a folder nor a command, say that no such folder exists.

## Before

`tier1` accepts a path or a command. A missing path without a slash is taken for a command. The same mistake with a slash gets a clear message.

## After

Both forms say that the folder does not exist, for example `Directory 'my-skil' does not exist, and it is not a tier1 command.`

## What it improves

- **People** see the typing mistake at once.
- **Agents** act on the text of an error. This one sends them to the list of commands instead of the path.

## Reproduce it

```sh
uvx --python 3.13 skillevaluator@1.5.0 tier1 my-skil --checks schema --no-llm
uvx --python 3.13 skillevaluator@1.5.0 tier1 ./my-skil --checks schema --no-llm
```

We saw, as the last line of each:

```text
Error: No such command 'my-skil'.
Error: Invalid value for 'PATH': Directory './my-skil' does not exist.
```

## Known upstream

**Open.** Not found among the titles of all 37 open pull requests and of the open issues that match "path". The unreleased part of the [changelog](https://github.com/NVIDIA/SkillEvaluator/blob/main/CHANGELOG.md) doesn't mention it either, as far as it loaded.

**Closed.** Nothing matched.

Searched 2026-12-30, open and closed: "No such command", "path does not exist error message", "tier1 CLI subcommand", "unknown command". We read the titles of all 40 pull requests that were closed without a merge. For the broad words "path" and "command" we read only the first page of closed issues.
