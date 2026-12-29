---
name: evaluate-skill
description: Check a named brain skill with NVIDIA or design a paired test of whether that skill improves agent performance.
---

# Evaluate skill

Read [AGENTS.md](../../../AGENTS.md) first.

Identify the skill slug and committed brain revision. Follow the [NVIDIA guide](../../../docs/Frameworks/NVIDIA-SkillEvaluator.md) for the local schema check. Report the actual revision, check scope, warnings and report path.

For effectiveness, also use the [experiment protocol](../../../docs/Experiment-Protocol.md). Choose a measurable behavior, hold the agent fixed, and describe the with-skill and without-skill workspaces. Check that the baseline cannot load the skill through another path. Never infer benefit from schema validation.

If no approved behavioral runner exists, deliver the paired plan and mark the outcome unmeasured.
