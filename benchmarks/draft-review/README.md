# Draft review regression

Which prompts does each pinned Brain checker emit, and where does it miss a problem or fire on unrelated text? Run `make benchmark` for the two historical checkers. Run `make candidate` to add the lifecycle checker from brain PR 13. Both need a full sibling clone.

## Cases

[cases.json](cases.json) defines five prompts and one-line texts. Every text is checked against every prompt.

| Kind | Purpose |
|---|---|
| cue | Uses the checker's familiar words. The prompt should fire |
| control | The cue text with one word changed. No prompt should fire |
| paraphrase | Describes the same kind of problem in other words. The prompt should fire |
| unrelated | Uses familiar words for something else. No prompt should fire |

`expect` lists the prompts that should fire. `allow` lists prompts that a reasonable reviewer might also want, so they count neither as detections nor as false alarms. Labels are our judgment of the text. Never change them to match a checker.

## Results

| Checker | Absent prompts | Cues detected | Paraphrases detected | Unrelated texts with a false alarm |
|---|---|---:|---:|---:|
| caa380ff | books, evidence, lifecycle, race | 0 of 1 | 0 of 1 | 1 of 12 |
| 6e380948 | lifecycle | 4 of 4 | 0 of 4 | 4 of 12 |
| 272888fd | none | 6 of 6 | 1 of 13 | 10 of 12 |

A prompt that a checker does not contain is absent, not missed, so it is left out of the denominator. Compare checkers only on prompts they share. No control fires in any checker. In the two later checkers one paraphrase also fires the wrong prompt.

The paraphrases and unrelated texts were written to be difficult. They are counterexamples, not an estimate of how often a checker fails. All of them are public, so a later checker can be fitted to them. Use fresh texts to test a claimed fix. These results describe a deterministic script and say nothing about whether an agent follows a prompt or a bank rule is correct.

## Baselines

[baselines.json](baselines.json) pins each checker's digest and records its absent prompts, misses and false alarms by case. The run passes when behavior matches this record, **including known faults**. Any difference fails, even an improvement, so that someone reviews it.

To add a checker, inspect its source and imports, add its commit to `scripts/benchmark.sh`, then record its digest and observed results. The shell adapter reads only `scripts/review.py` from fixed commits, and the scorer verifies the digest before running it. Python isolation alone cannot safely run untrusted code.

`make challenge` tests the scorer with checkers that are perfect, silent, always firing and crossed, and with altered fixtures.
