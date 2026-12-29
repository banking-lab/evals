# Promptfoo integration plan

Status — planned. No local adapter or installation.

Use this when a prompt or instruction change should be tested against the same cases. Pin both instruction revisions, hold model settings fixed and send only the rule and draft to the candidate. Keep targets on the evaluator side.

Start with the [Python assertion interface](https://www.promptfoo.dev/docs/integrations/python/). Compare per-case verdicts with both rows of the [Inspect control table](Inspect-AI.md). Test malformed answers and provider errors separately before comparing prompts. Add a dedicated dependency lock and local command when the adapter is ready.
