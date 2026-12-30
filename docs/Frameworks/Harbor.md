# Harbor integration plan

Status: tried once with a scripted model, not adopted for our trials. It handled them as well as Inspect AI, which we already have. The [comparison](../../results/2026-12-30-open-source-runners/README.md) gives the reasons. Nothing is installed.

For other work, consider [Harbor](https://github.com/harbor-framework/harbor) when tasks need clean repositories, file changes and tool execution. Begin with a fictional task that modifies a single file. Put only the starting files and task in the agent environment. Keep the expected patch and independent verifier out of reach.

Verify that the workspace resets between attempts, host paths and credentials stay unavailable, and a timeout remains visible. Try a correct patch, an incorrect patch and a different valid implementation. Compare observable behavior rather than requiring the reference patch byte for byte. Record the environment version and reset evidence before comparing agents.
