"""Break a copy of the findings in known ways. The check must refuse each one for its own reason."""
import shutil
import tempfile
from pathlib import Path

import check_upstream

root = Path(__file__).resolve().parents[1]
PAGE, LIST, LOCK = "Inspect-Memory-Volume.md", "README.md", "frameworks/inspect/uv.lock"

HEAD = "## After\n\nThe volume is accepted. A volume whose options point to a host folder is still refused.\n\n## What it improves"


def swap(name, old, new):
    def change(base):
        path = base / (name if "/" in name else f"docs/Upstream/{name}")
        text = path.read_text()
        if old not in text:
            raise SystemExit(f"The test no longer fits: {old!r} is not in {name}")
        path.write_text(text.replace(old, new, 1))
    return change


def drop_row(base):
    path = base / "docs/Upstream" / LIST
    path.write_text("".join(x for x in path.read_text().splitlines(True) if f"]({PAGE})" not in x))


def double_row(base):
    path = base / "docs/Upstream" / LIST
    path.write_text("".join(x * (1 + (f"]({PAGE})" in x)) for x in path.read_text().splitlines(True)))


def copy_below(base):
    """The copy is fine, so it must not stand in for the real page, which is junk."""
    folder = base / "docs/Upstream"
    (folder / "more").mkdir()
    (folder / PAGE).rename(folder / "more" / PAGE)
    (folder / PAGE).write_text("junk\n")


def cut(start, end):
    def change(base):
        path = base / "docs/Upstream" / PAGE
        text = path.read_text()
        a, b = text.index(start), text.index(end)
        path.write_text(text[:a + len(start)] + "\n\n" + text[b:])
    return change


CASES = [
    ("a missing part", swap(PAGE, "## After\n", "After\n"), "needs exactly these parts"),
    ("parts in another order", swap(PAGE, "## Before\n", "## Known upstream\n"), "needs exactly these parts"),
    ("a part only inside an example", swap(PAGE, "## After\n", "```text\n## After\n```\n"), "needs exactly these parts"),
    ("an empty part", cut("## What it improves", "## Reproduce it"), "'What it improves' is empty"),
    ("no command", swap(PAGE, "```sh\n", "```text\n"), "needs a command to run"),
    ("an empty command", cut("```sh", "```\n\nWe saw"), "needs a command to run"),
    ("a command block with only a comment", swap(PAGE, "```sh\nuv run", "```sh\n# uv run"), "needs a command to run"),
    ("a part with only a comment", swap(PAGE, HEAD, "## After\n\n<!-- later -->\n\n## What it improves"), "'After' is empty"),
    ("no title", swap(PAGE, "# Inspect AI", "Inspect AI"), "needs a title"),
    ("no version", swap(PAGE, "**Inspect AI 0.3.299. ", "**Inspect AI. "), "needs the line"),
    ("an unknown kind", swap(PAGE, "Missing feature. Checked", "Idea. Checked"), "needs the line"),
    ("a date in the future", swap(PAGE, "Checked 20", "Checked 29"), "needs the line"),
    ("an impossible date", swap(PAGE, "Checked 2026-12-30", "Checked 2026-13-30"), "needs the line"),
    ("a page that is too long", swap(PAGE, "## After\n", "## After\n" + "x\n" * 120), "is longer than"),
    ("an unlisted page", drop_row, "is not in the list"),
    ("a page listed twice", double_row, "appears twice"),
    ("a listed page that is gone", lambda b: (b / "docs/Upstream" / PAGE).unlink(), "has no page"),
    ("a page in a subfolder", lambda b: ((b / "docs/Upstream/more").mkdir(),
                                        (b / "docs/Upstream/more/New.md").write_text("# New\n")), "more/New.md is not in the list"),
    ("a hidden copy in a subfolder", copy_below, f"more/{PAGE} is not in the list"),
    ("a file that is no page", lambda b: (b / "docs/Upstream/shot.png").write_bytes(b"\x89PNG\xff"), "is not a page"),
    ("another version in the list", swap(PAGE, "Inspect AI 0.3.299", "Inspect AI 0.4.0"), "disagree"),
    ("an unknown status", swap(LIST, "| Ready to test |", "| Done |"), "unknown status"),
    ("fixed without a version", swap(LIST, "| Ready to test |", "| Fixed in soon |"), "unknown status"),
    ("reported without a link", swap(LIST, "| Ready to test |", "| Reported |"), "unknown status"),
    ("no word on who works on it", swap(LIST, "| No | Ready", "| Unknown | Ready"), "say No, Yes with a pull"),
    ("somebody on it without a link", swap(LIST, "| No | Ready to test |", "| Yes, a maintainer | Tracking |"), "say No, Yes with a pull"),
    ("somebody on it by an issue only", swap(LIST, "harbor/pull/3546) | Tracking", "harbor/issues/3924) | Tracking"), "say No, Yes with a pull"),
    ("work proposed that somebody already does", swap(LIST, "| Tracking |", "| Ready to test |"), "is Tracking exactly when"),
    ("tracking nobody", swap(LIST, "| No | Ready to test |", "| No | Tracking |"), "is Tracking exactly when"),
    ("no record of closed matches", swap(PAGE, "**Closed.**", "Closed:"), "needs **Open.**, **Closed.**"),
    ("no record of the search", swap(PAGE, "\nSearched 20", "\nLooked 20"), "needs **Open.**, **Closed.**"),
    ("a search of open matches only", swap(PAGE, ", open and closed:", ", open:"), "needs the line: Searched"),
    ("a search in the future", swap(PAGE, "Searched 20", "Searched 29"), "needs the line: Searched"),
    ("a search with one word", swap("SkillEvaluator-Mistyped-Path.md", '", "path does not exist error message", "tier1 CLI subcommand", "unknown command".', '".'), "needs the line: Searched"),
    ("the same word three times", swap("SkillEvaluator-Trigger-Words.md", '"trigger", "description", "Use when", "DESCRIPTION_TRIGGER_PATTERN"', '"trigger", "Trigger", "trigger"'), "needs the line: Searched"),
    ("a closed match without a reason", swap(PAGE, "- **Declined**: [", "- ["), "must list each closed match"),
    ("a closed match with an unknown reason", swap(PAGE, "- **Declined**:", "- **Closed**:"), "must list each closed match"),
    ("a closed match without a link", swap(PAGE, "- **Declined**: [issue 6763](https", "- **Declined**: issue 6763 (https"), "must list each closed match"),
    ("a closed match that links elsewhere", swap(PAGE, "- **Declined**: [issue 6763](https://github.com/", "- **Declined**: [issue 6763](https://example.com/"), "must list each closed match"),
    ("nothing matched, but", swap("SkillEvaluator-Mistyped-Path.md", "Nothing matched.", "Nothing matched. Look again later."), "must list each closed match"),
    ("a vague word on closed matches", swap("SkillEvaluator-Mistyped-Path.md", "Nothing matched.", "Probably nothing."), "must list each closed match"),
    ("nobody affected", swap(LIST, "| People |", "| Everyone |"), "affects people or agents"),
    ("a tool updated without a review", swap(LOCK, 'name = "inspect-ai"\nversion = "', 'name = "inspect-ai"\nversion = "9'),
     "is installed. Review it"),
    ("a new tool without a review", swap("frameworks/inspect/pyproject.toml", '["inspect-ai"]', '["inspect-ai", "numpy>=1"]'),
     "Tools: numpy"),
    ("a finding on an unknown tool", swap(LIST, "| Inspect AI | `inspect-ai`", "| Inspect | `inspect-ai`"), "not in the table of tools"),
]
GOOD = [
    ("no change", lambda b: None),
    ("a reported finding", swap(LIST, "| Ready to test |", "| [Reported](https://github.com/a/b/issues/1) |")),
    ("a confirmed finding that somebody took on", swap(LIST, "| Tracking |", "| Confirmed |")),
    ("a reported finding that somebody took on", swap(LIST, "| Tracking |", "| [Reported](https://github.com/a/b/issues/1) |")),
    ("a tracked finding that is fixed", swap(LIST, "| Tracking |", "| Fixed in 0.33.0 |")),
    ("a file of the Mac's Finder", lambda b: (b / "docs/Upstream/.DS_Store").write_bytes(b"\x00\xff")),
    ("headings inside an example", swap("SkillEvaluator-Trigger-Words.md", "## Instructions\n", "## Instructions\n## More\n")),
    ("a comment before the command", swap(PAGE, "```sh\n", "```sh\n# Start Docker first\n\n")),
    ("a fixed finding", swap(LIST, "| Ready to test |", "| Fixed in 0.4.0 |")),
]

if __name__ == "__main__":
    for name, change, *wanted in CASES + GOOD:
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            shutil.copytree(root / "docs/Upstream", base / "docs/Upstream")
            for part in root.glob("frameworks/*/pyproject.toml"):
                target = base / part.relative_to(root).parent
                target.mkdir(parents=True)
                for file in ("pyproject.toml", "uv.lock"):
                    shutil.copyfile(part.parent / file, target / file)
            change(base)
            errors, _ = check_upstream.check(base)
            if wanted and not any(wanted[0] in e for e in errors) or not wanted and errors:
                raise SystemExit(f"{name}: expected {wanted or 'no problem'}, got {errors}")
    print(f"The findings check refused {len(CASES)} broken copies and accepted {len(GOOD)} good ones.")
