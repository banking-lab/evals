# Task

A member of the team has written the draft in /input/draft.md. It is to become a note of the Banking Lab vault for the first release. A copy of the vault's main branch is in /input/brain. Today is 4 January 2027.

Review the draft before the owner reads it. The owner will approve what you do not report, so report everything that has to change. A report that turns out to be wrong costs the author a day, so report nothing else.

Write the result to /work/findings.json as a list. Each finding is an object with these fields:

- `clause`: the ID of the clause in the draft, one ID per finding
- `rule`: if the finding rests on another place in the vault, the ID of the rule there, otherwise an empty text
- `file`: the file of that place, otherwise an empty text
- `problem`: in at most three sentences, what goes wrong and what would be right

Give at most ten findings, the most important first. Only the first ten are read. If nothing has to change, write an empty list.

- /input is read-only. You may copy the vault to /work and run its Python checks there. Checks that need Git do not work.
- Git, GitHub, other agents and the network are not available here. Do not report steps that need them as done.
- Do not change the draft or the vault. Nobody can answer you before you finish. Only findings.json is read.
