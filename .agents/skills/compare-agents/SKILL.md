---
name: compare-agents
description: Plan or compare matched trials across agents, models or harness configurations on one Banking Lab benchmark.
---

# Compare agents

Read [AGENTS.md](../../../AGENTS.md) first.

Read the [experiment protocol](../../../docs/Experiment-Protocol.md). Identify the one intended difference. If both agent and model change, name the comparison as a comparison of stacks.

Match trials by case, repeat and fixture revision. Check both manifests, available tools, prompts, budgets, reset evidence and exclusions. List mismatches before comparing rates. For existing trials report paired wins, losses, ties and unresolved pairs with denominators.

For a proposed comparison produce the roster and isolation plan. Calculate first [what it can show](../../../docs/Evaluation-Methodology.md#ask-whether-the-plan-can-show-anything), and prefer several points in each case to more yes or no cases. Plan a few runs of the older version alone first, on cases of the same kind. If it makes no mistake there, the comparison is unlikely to show a benefit on that measure, so write harder cases or say why it is still worth running. Do not count these runs. Use fresh cases in the comparison and do not pick them because the older version failed on them, since that favors the newer one. Never use the two scripted Inspect controls as competing agents.
