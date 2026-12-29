"""Challenge the draft scorer with synthetic checkers and altered fixtures. Needs no brain."""
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

import score_drafts as sd

FIXTURE = {
    "prompts": {"alpha": {"marker": "ALPHA?", "source": "ALPHA?"},
                "beta": {"marker": "BETA?", "source": "BETA?"}},
    "cases": [
        {"id": "a", "kind": "cue", "text": "one", "expect": ["alpha"], "allow": []},
        {"id": "b", "kind": "paraphrase", "text": "two", "expect": ["beta"], "allow": ["alpha"]},
        {"id": "quiet", "kind": "unrelated", "text": "three", "expect": [], "allow": []}]}
RULES = {
    "perfect": "('ALPHA?' if t == 'one' else '') + ('BETA?' if t == 'two' else '')",
    "always": "'ALPHA? BETA?'",
    "silent": "'' and 'ALPHA? BETA?'",
    "partial": "'ALPHA?' if t == 'one' else ''",
    "crossed": "'BETA?' if t == 'one' else 'ALPHA?' if t == 'two' else ''",
}


def checker(rule):
    return f"def draft_questions(path):\n    t = path.read_text().strip()\n    print({RULES[rule]})\n"


class DraftScorerTests(TestCase):
    def run_rule(self, rule, baseline=None, fixture=FIXTURE, digest=None):
        """Score one synthetic checker through the same entry point as the benchmark."""
        with TemporaryDirectory() as tmp:
            bench, source = Path(tmp), Path(tmp) / "review.py"
            source.write_text(checker(rule))
            entry = {"sha256": digest or hashlib.sha256(source.read_bytes()).hexdigest(),
                     "absent": [], "misses": [], "alarms": [], **(baseline or {})}
            (bench / "cases.json").write_text(json.dumps(fixture))
            (bench / "baselines.json").write_text(json.dumps({"rev": entry}))
            with contextlib.redirect_stdout(io.StringIO()) as out:
                sd.main(str(source), "rev", bench)
            return out.getvalue()

    def test_perfect_checker_passes(self):
        self.assertIn("absent prompts: none", self.run_rule("perfect"))

    def test_always_firing_checker_fails_on_every_prompt(self):
        # The allowed alpha prompt on case b is not an alarm.
        with self.assertRaises(ValueError) as error:
            self.run_rule("always")
        for pair in ("a:beta", "quiet:alpha", "quiet:beta"):
            self.assertIn(f"new in alarms: {pair}", str(error.exception))
        self.assertNotIn("b:alpha", str(error.exception))

    def test_silent_checker_misses_but_missing_prompt_is_absent(self):
        with self.assertRaises(ValueError) as error:
            self.run_rule("silent")
        self.assertIn("new in misses: a:alpha", str(error.exception))
        self.assertNotIn("absent", str(error.exception))
        with self.assertRaises(ValueError) as error:
            self.run_rule("partial")
        self.assertIn("new in absent: beta", str(error.exception))
        self.assertNotIn("b:beta", str(error.exception))
        self.assertIn("paraphrase: nothing to detect", self.run_rule("partial", {"absent": ["beta"]}))

    def test_equal_totals_cannot_hide_changed_cases(self):
        with self.assertRaisesRegex(ValueError, "new in misses: a:alpha"):
            self.run_rule("crossed", {"misses": ["b:beta"], "alarms": ["quiet:alpha"]})

    def test_improvement_also_requires_a_baseline_review(self):
        with self.assertRaisesRegex(ValueError, "gone from misses: a:alpha"):
            self.run_rule("perfect", {"misses": ["a:alpha"]})

    def test_changed_checker_and_unknown_revision_are_refused(self):
        with self.assertRaisesRegex(ValueError, "Unexpected checker contents"):
            self.run_rule("perfect", digest="0" * 64)
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "cases.json").write_text(json.dumps(FIXTURE))
            (Path(tmp) / "baselines.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "No baseline"):
                sd.main("unused", "rev", Path(tmp))

    def test_wrong_source_literal_is_refused(self):
        fixture = copy.deepcopy(FIXTURE)
        fixture["prompts"]["alpha"]["source"] = "not in the checker"
        with self.assertRaisesRegex(ValueError, "source literal is absent"):
            self.run_rule("perfect", fixture=fixture)

    def test_altered_fixtures_are_refused(self):
        def edit(index, **values):
            fixture = copy.deepcopy(FIXTURE)
            fixture["cases"][index].update(values)
            return fixture
        only = lambda *keep: {**FIXTURE, "cases": [FIXTURE["cases"][i] for i in keep]}
        for name, fixture in {
                "duplicate id": edit(1, id="a"), "duplicate text": edit(1, text="One"),
                "empty text": edit(0, text=" "), "two lines": edit(0, text="one\ntwo"),
                "unknown prompt": edit(0, expect=["gamma"]), "unknown kind": edit(0, kind="other"),
                "expected and allowed": edit(0, allow=["alpha"]),
                "silent cue": edit(0, expect=[]), "expecting control": edit(2, expect=["alpha"]),
                "no cases": only(), "uncovered prompt": only(0, 2), "no quiet case": only(0, 1),
                "no prompts": {"prompts": {}, "cases": []}}.items():
            with self.subTest(name), self.assertRaises(ValueError):
                sd.validate(fixture)
        sd.validate(FIXTURE)

    def test_swapped_label_changes_the_verdict(self):
        fixture = copy.deepcopy(FIXTURE)
        fixture["cases"][0]["expect"], fixture["cases"][1]["expect"] = ["beta"], ["alpha"]
        fixture["cases"][1]["allow"] = []
        with self.assertRaisesRegex(ValueError, "Unexpected prompt coverage"):
            self.run_rule("perfect", fixture=fixture)

    def test_published_fixture_and_baselines_agree(self):
        fixture = json.loads((sd.BENCH / "cases.json").read_text())
        sd.validate(fixture)
        labels = {c["id"]: c for c in fixture["cases"]}
        for entry in json.loads((sd.BENCH / "baselines.json").read_text()).values():
            self.assertLessEqual(set(entry["absent"]), set(fixture["prompts"]))
            for pair in entry["misses"]:
                key, prompt = pair.split(":")
                self.assertIn(prompt, labels[key]["expect"])
            for pair in entry["alarms"]:
                key, prompt = pair.split(":")
                self.assertNotIn(prompt, labels[key]["expect"] + labels[key]["allow"])


if __name__ == "__main__":
    main()
