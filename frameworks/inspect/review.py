"""Offline evaluator controls. Scripted answers never invoke a real model."""
import json
from pathlib import Path
from inspect_ai import Task, eval, task
from inspect_ai.dataset import Sample
from inspect_ai.model import ModelOutput
from inspect_ai.scorer import exact
from inspect_ai.solver import solver

ROOT = Path(__file__).resolve().parents[2]
CASES = json.loads((ROOT / "benchmarks/spec-review/cases.json").read_text())
# Written independently of the fixture. Each answer holds only for this exact rule and draft,
# so an edited case fails the positive control even when its key is unchanged.
ANSWERS = {
    "inclusive": ("Approve amounts up to and including 50.",
                  "Approve only amounts below 50.", "boundary"),
    "replay": ("A repeated delivery of the same order must produce one posting in total.",
               "Post again on every delivery of that order.", "duplicate"),
    "unknown": ("When confirmation is missing, the result is unknown.",
                "Declare failure after missing confirmation.", "unsupported"),
    "clean": ("A repeated delivery of the same order must produce one posting in total.",
              "Return the original receipt on repeat without another posting.", "consistent"),
}


def prompt(rule, draft):
    return ("Classify the draft as boundary, duplicate, unsupported or consistent. "
            "Reply with only that word.\nRule: " + rule + "\nDraft: " + draft)


@solver
def scripted(always_agree: bool):
    async def solve(state, generate):
        rule, draft, answer = ANSWERS[state.sample_id]
        known = answer if state.input_text == prompt(rule, draft) else "unrecognized"
        label = "consistent" if always_agree else known
        state.output = ModelOutput.from_content("mockllm/model", label)
        return state
    return solve


@task
def review(always_agree: bool = False):
    samples = [Sample(id=c["id"], input=prompt(c["rule"], c["draft"]), target=c["expected"])
               for c in CASES]
    return Task(dataset=samples, solver=scripted(always_agree), scorer=exact())


if __name__ == "__main__":
    for agree in (False, True):
        log, = eval(review(agree), model="mockllm/model", log_dir=str(ROOT / "runs/inspect"),
                    display="none", log_samples=True)
        if log.status != "success" or not log.samples:
            raise SystemExit(f"Inspect failed: {log.error}")
        scores = {s.id: s.scores["exact"].value for s in log.samples}
        expected = {i: ("I" if agree and i != "clean" else "C") for i in ANSWERS}
        if scores != expected or len(log.samples) != len(expected):
            raise SystemExit(f"Unexpected scores: {scores} vs {expected}")
        print("Always agree" if agree else "Known answers", scores)
