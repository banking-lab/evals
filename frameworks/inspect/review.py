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
# Fixed independently of the answer key so a broken label fails the positive control.
ANSWERS = dict(inclusive="boundary", replay="duplicate", unknown="unsupported", clean="consistent")


@solver
def scripted(always_agree: bool):
    async def solve(state, generate):
        label = "consistent" if always_agree else ANSWERS[state.sample_id]
        state.output = ModelOutput.from_content("mockllm/model", label)
        return state
    return solve


@task
def review(always_agree: bool = False):
    samples = [
        Sample(id=c["id"], input=(
            "Classify the draft as boundary, duplicate, unsupported or consistent. "
            "Reply with only that word.\nRule: " + c["rule"] + "\nDraft: " + c["draft"]
        ), target=c["expected"]) for c in CASES
    ]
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
