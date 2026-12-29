# Draft review regression

Where does each pinned Brain checker point at a problem, miss one or point at unrelated text? Run `make benchmark` for the two historical checkers. Run `make candidate` to add the lifecycle checker from brain PR 13 and its revision from brain PR 15. Both need a full sibling clone.

## Cases

[cases.json](cases.json) defines five prompts and one-line texts. Every text is checked against every prompt.

| Kind | Purpose |
|---|---|
| cue | Uses the checker's familiar words. The prompt should fire |
| control | The cue text with one word changed. None of the five prompts should fire |
| paraphrase | Describes the same kind of problem in other words. The prompt should fire |
| unrelated | Uses familiar words for something else. None of the five prompts should fire |

`expect` lists the prompts that should fire. `allow` lists prompts that a reasonable reviewer might also want, so they count neither as detections nor as false alarms. Labels are our judgment of the text. Never change them to match a checker.

## What counts as a detection

A detection means the checker pointed at the text. A question printed for every draft would otherwise score full marks while telling the reader nothing about this one, so the scorer reports three things separately.

- **Asked about every draft** lists prompts that also print for a neutral draft, `Hello.`. This is useful coverage, but it earns no detections.
- **Detected and false alarms** count only prompts the checker ties to the text. A checker that points at the neutral draft is refused. One that points at nearly everything else earns detections but also false alarms, so read both counts together.
- **Words printed for a neutral draft** shows how much reading the checker adds regardless of content.

Each prompt in cases.json lists the literals that show it was asked and the literals that show it pointed at a line. If a checker changes its output format, add its literals there.

## Results

| Checker | Absent prompts | Cues detected | Paraphrases detected | Unrelated texts with a false alarm |
|---|---|---:|---:|---:|
| caa380ff | books, evidence, lifecycle, race | 0 of 1 | 0 of 1 | 1 of 12 |
| 6e380948 | lifecycle | 4 of 4 | 0 of 4 | 4 of 12 |
| 272888fd | none | 6 of 6 | 1 of 13 | 10 of 12 |
| 26310beb | none | 6 of 6 | 1 of 13 | 10 of 12 |

The last two checkers point at the same texts. What changed in 26310beb is coverage. It asks four of the five prompts (books, evidence, lifecycle and race) about every draft, so a reader sees those questions even when no wording matches. In exchange it prints 309 words for a neutral draft, up from 146. Whether a reader or agent acts on those questions is unmeasured.

A prompt that a checker does not contain is absent, not missed, so it is left out of the denominator. Compare checkers only on prompts they share. No checker points at a control. In every checker except caa380ff, one paraphrase also draws the wrong prompt.

The paraphrases and unrelated texts were written to be difficult. They are counterexamples, not an estimate of how often a checker fails. All of them are public, so a later checker can be fitted to them. Use fresh texts to test a claimed fix. These results describe a deterministic script and say nothing about whether an agent follows a prompt or a bank rule is correct.

## Baselines

[baselines.json](baselines.json) pins each checker's digest and records its prompts, detections, misses and false alarms by case. It also pins the digest of cases.json, so removing or relabelling a case fails until someone reviews it. The run passes when behavior matches this record, **including known faults**. Any difference fails, even an improvement, so that someone reviews it.

To add a checker, inspect its source and imports, add its commit to `scripts/benchmark.sh`, then record its digest and observed results. After changing cases.json, review the labels, rerun every checker and update the case digest with the results. The shell adapter reads only `scripts/review.py` from fixed commits, and the scorer verifies the digest before running it. Python isolation alone cannot safely run untrusted code.

`make challenge` tests the scorer with checkers that are perfect, silent, noisy, crossed or always asking, and with altered fixtures.
