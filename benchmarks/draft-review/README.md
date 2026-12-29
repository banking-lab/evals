# Draft review regression

Does a new checker preserve the earlier draft prompts and catch the two lifecycle cases? Each row in cases.json contains a unique ID, a prompt marker, a cue and a control. With a full sibling clone run `make benchmark` for the historical pair. Run `make candidate` to include the pinned lifecycle checker when the clone also contains the brain PR 13 commit.

| Checker | Expected cues out of six | Unexpected prompts on controls |
|---|---:|---:|
| caa380ff | 0 | 0 |
| 6e380948 | 4 | 0 |
| PR 13 | 6 | 0 |

The shell adapter reads only scripts/review.py at fixed commits in the checked sibling. It verifies a pinned content digest before running the reviewed module. To update it, inspect the source and its imports, review the expected case IDs, then change the commit and digest together. Python isolation alone cannot safely run untrusted code.

Only the single draft line goes into the temporary input. Each control checks absence of its paired marker. The scorer fails on a changed hit set or any matching control. The fixtures are public and designed around known gaps. This measures prompts emitted by a deterministic checker. It cannot tell us whether an agent follows advice or a bank rule is correct.
