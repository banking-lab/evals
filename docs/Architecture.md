# Evaluation architecture

The brain owns the specifications. This repository owns experimental design, adapters, controls and analysis. Candidate agents work in separate environments. Future banking verdicts will come from an independent judge reading authoritative state.

## Current paths

- [NVIDIA adapter](../frameworks/nvidia/check.sh) resolves a Git revision, copies one committed skill file to temporary storage and runs static schema checks. It leaves each report under a unique local directory.
- [Inspect adapter](../frameworks/inspect/review.py) reads [synthetic controls](../benchmarks/spec-review/cases.json), supplies scripted responses and validates every grade. It has no connection to the brain or the NVIDIA adapter.
- Each adapter owns its Python environment and lockfile. Git ignores generated runs. Shared skills live in .agents/skills and explain how to use the adapters.

## Adding a target

Put the task and public controls under benchmarks/ and the runner under frameworks/. Identify the target by repository and immutable revision. An implementation benchmark should stage a clean source tree and an approved task. The grader receives the resulting artifact separately. For an operations benchmark the judge needs transaction history and state changes, including forbidden intermediate effects.

Keep protected cases, scoring inputs, host credentials and raw logs outside candidate access. A different folder or Git repository on a shared machine provides no isolation by itself.
