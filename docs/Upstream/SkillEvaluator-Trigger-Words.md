# SkillEvaluator: "before" and "after" do not count as a trigger

**SkillEvaluator 1.5.0. Friction. Checked 2026-12-30.**

## The ask

Accept a description that says when to use the skill with "before" or "after", such as "Use before …" or "Before an audit, …".

## Before

The schema check warns that the description has "no 'Use when ...' trigger", although it starts with the moment of use. The check knows "use when", "use for", "use to", "use if", "use whenever", "when the user", "when you", "when asked" and "trigger". We met this in real use, on Brain's shift-left skill.

## After

No such warning for these descriptions. One that never says when to use the skill still gets it.

## What it improves

- **Agents** that clean up warnings no longer reword a description that was already clear.
- **People** can trust the warning when it appears.

## Reproduce it

```sh
mkdir -p skills/before-form
cat > skills/before-form/SKILL.md <<'EOF'
---
name: before-form
description: Use before you hand a draft to a builder.
---

# Before form

## Instructions

Read the draft.
EOF
uvx --python 3.13 skillevaluator@1.5.0 tier1 skills/before-form --checks schema --no-llm
```

We saw among the warnings:

```text
[SCHEMA-LOW] Description has no 'Use when ...' trigger; some harnesses show
only the first ~60 characters in their skill list
```

Change "Use before you hand" to "Use when you hand" and the warning is gone. The words are in `DESCRIPTION_TRIGGER_PATTERN` in `skillevaluator/constants.py`.

## Known upstream

Not found.

Nobody was found working on it. We read the titles of all 37 open pull requests and the unreleased part of the [changelog](https://github.com/NVIDIA/SkillEvaluator/blob/main/CHANGELOG.md) as far as it loaded. Of the merged ones we read only the first page of each search. The merged [pull request 1180](https://github.com/NVIDIA/SkillEvaluator/pull/1180) changes another warning about the same field.

Issues and pull requests searched 2026-12-30.
