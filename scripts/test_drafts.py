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
    "prompts": {"alpha": {"source": "ALPHA", "asked": ["ALPHA"], "lead": ["ALPHA?"]},
                "beta": {"source": "BETA", "asked": ["BETA"], "lead": ["BETA?"]}},
    "cases": [
        {"id": "a", "kind": "cue", "text": "one", "expect": ["alpha"], "allow": []},
        {"id": "b", "kind": "paraphrase", "text": "two", "expect": ["beta"], "allow": ["alpha"]},
        {"id": "quiet", "kind": "unrelated", "text": "three", "expect": [], "allow": []}]}
RULES = {
    "perfect": "('ALPHA?' if t == 'one' else '') + ('BETA?' if t == 'two' else '')",
    "noisy": "'' if t == 'Hello.' else 'ALPHA? BETA?'",
    "always": "'ALPHA? BETA?'",
    "asks": "'ALPHA BETA'",
    "asks and points": "('ALPHA?' if t == 'one' else 'ALPHA') + (' BETA?' if t == 'two' else ' BETA')",
    "silent": "'' and 'ALPHA? BETA?'",
    "partial": "'ALPHA?' if t == 'one' else ''",
    "crossed": "'BETA?' if t == 'one' else 'ALPHA?' if t == 'two' else ''",
}


def checker(rule):
    return f"def draft_questions(path):\n    t = path.read_text().strip()\n    print({RULES[rule]})\n"


class DraftScorerTests(TestCase):
    def record(self, bench, fixture, checkers):
        digest = hashlib.sha256(json.dumps(fixture).encode()).hexdigest()
        (bench / "baselines.json").write_text(json.dumps({"cases_sha256": digest, "checkers": checkers}))

    def run_rule(self, rule, baseline=None, fixture=FIXTURE, digest=None, recorded=None):
        """Score one synthetic checker through the same entry point as the benchmark."""
        with TemporaryDirectory() as tmp:
            bench, source = Path(tmp), Path(tmp) / "review.py"
            source.write_text(checker(rule))
            entry = {"sha256": digest or hashlib.sha256(source.read_bytes()).hexdigest(),
                     "absent": [], "always_asked": [], "misses": [], "alarms": [], "neutral_words": 0,
                     "hits": ["a:alpha", "b:beta"], **(baseline or {})}
            (bench / "cases.json").write_text(json.dumps(fixture))
            self.record(bench, recorded or fixture, {"rev": entry})
            with contextlib.redirect_stdout(io.StringIO()) as out:
                sd.main(str(source), "rev", bench)
            return out.getvalue()

    def test_perfect_checker_passes_with_correct_totals(self):
        out = self.run_rule("perfect")
        for line in ("absent prompts: none", "asked about every draft: none",
                     "cue: detected 1/1, texts with false alarms 0/1",
                     "unrelated: nothing to detect, texts with false alarms 0/1"):
            self.assertIn(line, out)

    def test_noisy_checker_fails_on_every_prompt(self):
        # The allowed alpha prompt on case b is not an alarm.
        with self.assertRaises(ValueError) as error:
            self.run_rule("noisy")
        for pair in ("a:beta", "quiet:alpha", "quiet:beta"):
            self.assertIn(f"new in alarms: {pair}", str(error.exception))
        self.assertNotIn("b:alpha", str(error.exception))
        out = self.run_rule("noisy", {"alarms": ["a:beta", "quiet:alpha", "quiet:beta"]})
        self.assertIn("unrelated: nothing to detect, texts with false alarms 1/1", out)

    def test_question_asked_about_every_draft_earns_no_detection(self):
        asked = {"always_asked": ["alpha", "beta"], "neutral_words": 2}
        with self.assertRaisesRegex(ValueError, "new in misses: a:alpha"):
            self.run_rule("asks", asked)
        out = self.run_rule("asks", {**asked, "hits": [], "misses": ["a:alpha", "b:beta"]})
        self.assertIn("asked about every draft: alpha, beta", out)
        self.assertIn("words printed for a neutral draft: 2", out)
        self.assertIn("cue: detected 0/1", out)
        self.assertIn("cue: detected 1/1", self.run_rule("asks and points", asked))
        with self.assertRaisesRegex(ValueError, "new in always_asked: alpha"):
            self.run_rule("asks and points", {"neutral_words": 2})
        with self.assertRaisesRegex(ValueError, "neutral_words: 1 to 2"):
            self.run_rule("asks and points", {**asked, "neutral_words": 1})

    def test_pointing_at_a_neutral_draft_is_refused(self):
        with self.assertRaisesRegex(ValueError, "points at a neutral draft"):
            self.run_rule("always")

    def test_silent_checker_misses_but_missing_prompt_is_absent(self):
        with self.assertRaises(ValueError) as error:
            self.run_rule("silent")
        self.assertIn("new in misses: a:alpha", str(error.exception))
        self.assertNotIn("absent", str(error.exception))
        with self.assertRaises(ValueError) as error:
            self.run_rule("partial")
        self.assertIn("new in absent: beta", str(error.exception))
        self.assertNotIn("new in misses", str(error.exception))
        out = self.run_rule("partial", {"absent": ["beta"], "hits": ["a:alpha"]})
        self.assertIn("paraphrase: nothing to detect", out)

    def test_equal_totals_cannot_hide_changed_cases(self):
        with self.assertRaisesRegex(ValueError, "new in misses: b:beta"):
            self.run_rule("crossed", {"hits": ["b:beta"], "misses": ["a:alpha"], "alarms": ["quiet:alpha"]})

    def test_improvement_also_requires_a_baseline_review(self):
        with self.assertRaisesRegex(ValueError, "gone from misses: a:alpha"):
            self.run_rule("perfect", {"hits": ["b:beta"], "misses": ["a:alpha"]})

    def test_changed_checker_and_unknown_revision_are_refused(self):
        with self.assertRaisesRegex(ValueError, "Unexpected checker contents"):
            self.run_rule("perfect", digest="0" * 64)
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "cases.json").write_text(json.dumps(FIXTURE))
            self.record(Path(tmp), FIXTURE, {})
            with self.assertRaisesRegex(ValueError, "No baseline"):
                sd.main("unused", "rev", Path(tmp))

    def test_wrong_source_literal_is_refused(self):
        fixture = copy.deepcopy(FIXTURE)
        fixture["prompts"]["alpha"]["source"] = "not in the checker"
        with self.assertRaisesRegex(ValueError, "source literal is absent"):
            self.run_rule("perfect", fixture=fixture)

    def test_any_unreviewed_case_change_is_refused(self):
        dropped_hit = {**FIXTURE, "cases": FIXTURE["cases"][1:]}
        dropped_silent = {**FIXTURE, "cases": FIXTURE["cases"][:2]}
        widened, reworded, relabelled = (copy.deepcopy(FIXTURE) for _ in range(3))
        widened["cases"][2]["allow"] = ["alpha", "beta"]
        reworded["cases"][2]["text"] = "four"
        relabelled["cases"][0]["kind"] = "paraphrase"
        for fixture in (dropped_hit, dropped_silent, widened, reworded, relabelled):
            with self.assertRaisesRegex(ValueError, "Cases changed"):
                self.run_rule("perfect", fixture=fixture, recorded=FIXTURE)

    def test_invalid_fixtures_are_refused(self):
        def edit(index, **values):
            fixture = copy.deepcopy(FIXTURE)
            fixture["cases"][index].update(values)
            return fixture

        def prompt(**values):
            fixture = copy.deepcopy(FIXTURE)
            fixture["prompts"]["alpha"].update(values)
            return fixture
        only = lambda *keep: {**FIXTURE, "cases": [FIXTURE["cases"][i] for i in keep]}
        repeated, empty = "Duplicate or empty case", "needs source, asked and lead"
        for name, fixture, reason in (
                ("duplicate id", edit(1, id="a"), repeated), ("duplicate text", edit(1, text="One"), repeated),
                ("empty text", edit(0, text=" "), repeated), ("two lines", edit(0, text="one\ntwo"), repeated),
                ("unknown prompt", edit(1, allow=["gamma"]), "Invalid labels"),
                ("unknown kind", edit(2, kind="other"), "Invalid labels"),
                ("expected and allowed", edit(0, allow=["alpha"]), "Invalid labels"),
                ("silent cue", edit(0, expect=[]), "disagree"),
                ("expecting control", edit(2, expect=["alpha"]), "disagree"),
                ("no cases", only(), "No case expects alpha"),
                ("uncovered prompt", only(0, 2), "No case expects beta"),
                ("no quiet case", only(0, 1), "No case expects silence"),
                ("no prompts", {"prompts": {}, "cases": []}, empty),
                ("empty source", prompt(source=""), empty), ("empty lead", prompt(lead=[""]), empty),
                ("no asked literal", prompt(asked=[]), empty)):
            with self.subTest(name), self.assertRaisesRegex(ValueError, reason):
                self.run_rule("perfect", fixture=fixture)

    def test_published_fixture_and_baselines_agree(self):
        cases = (sd.BENCH / "cases.json").read_bytes()
        record = json.loads((sd.BENCH / "baselines.json").read_text())
        self.assertEqual(hashlib.sha256(cases).hexdigest(), record["cases_sha256"])
        fixture = json.loads(cases)
        sd.validate(fixture)
        expected = {f"{c['id']}:{p}" for c in fixture["cases"] for p in c["expect"]}
        for entry in record["checkers"].values():
            present = {pair for pair in expected if pair.split(":")[1] not in entry["absent"]}
            self.assertEqual(sorted(present), sorted(entry["hits"] + entry["misses"]))
            self.assertFalse(expected & set(entry["alarms"]))


if __name__ == "__main__":
    main()
