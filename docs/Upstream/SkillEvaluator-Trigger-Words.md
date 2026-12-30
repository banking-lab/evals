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

**Open.** Not found among the titles of all 37 open pull requests and of the open issues that match "description". The unreleased part of the [changelog](https://github.com/NVIDIA/SkillEvaluator/blob/main/CHANGELOG.md) doesn't mention it either, as far as it loaded.

**Closed.** Nobody asked for this. Similar wishes for another check were granted, which speaks for ours:

- **Merged**: [pull request 526](https://github.com/NVIDIA/SkillEvaluator/pull/526) introduced this warning. It doesn't say why these words were chosen.
- **Fixed**: [issue 865](https://github.com/NVIDIA/SkillEvaluator/issues/865) asked the quality check to accept trigger words in other languages. The word lists were extended and can now be configured.
- **Fixed**: [issue 30](https://github.com/NVIDIA/SkillEvaluator/issues/30) reported that the quality check looked for parts of words, so that "before" passed because it contains "for".
- **Merged**: [pull request 1180](https://github.com/NVIDIA/SkillEvaluator/pull/1180) changes another warning about the same field.

Searched 2026-12-30, open and closed: "trigger", "description", "Use when", "DESCRIPTION_TRIGGER_PATTERN". We read the titles of all 40 pull requests that were closed without a merge. Of the closed issues that match "description" we read the first of two pages.
