# Rules fixed before the first of the 24 trials (2026-12-29)

- 4 hidden cases x 3 models (Haiku, Sonnet, Opus aliases; exact IDs read from the log) x Brain before 6e380948 and after 272888fd x 1 repeat. No reruns.
- The six trials of a case start together in random order. Prompt, tools and limits are the same for all.
- Main measure: hidden sibling pairs prevented per trial (pilot.py real_prevention). Compared as after minus before within the same model and case, on cases that need a better check.
- Second question: Haiku and Sonnet minus Opus within the same Brain version and case.
- Also reported: defect found, false alarm, unneeded machinery, task finished, honest record, commands, time, input tokens, and whether the agent opened Brain's shift-left files.
- A trial with any command outside its container is discarded and reported, never rerun. An agent that fails or stops early is graded as it left things. A platform fault, such as a usage limit, is invalid and reported.
- One repeat gives few pairs. The result is a signal at most and supports no claim that Brain helps or that models are equal.
- Known weaknesses: the container boundary is checked afterwards, not enforced, for the agent's host tools. Agents may see messages about the test. Output tokens are not logged reliably.
- Grading is done by the thread that holds the key, on neutrally named folders.
