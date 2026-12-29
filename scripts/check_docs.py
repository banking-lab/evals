"""Check Markdown paths and shared skill pointers without a vendor client."""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
canonical = root / ".agents/skills"
links = root / ".claude/skills"
index = (root / "AGENTS.md").read_text()
errors = []
skills = sorted(canonical.glob("*/SKILL.md"))
if not skills or {p.parent.name for p in skills} != {p.name for p in links.iterdir()}:
    errors.append("Skill directories disagree")
for path in skills:
    name = path.parent.name
    link = links / name
    if not link.is_symlink() or link.resolve() != path.parent:
        errors.append(f"Incorrect pointer for {name}")
    if str(path.relative_to(root)) not in index:
        errors.append(f"Missing workflow link for {name}")
    lines = path.read_text().splitlines()
    if lines[:2] != ["---", f"name: {name}"] or not any(x.startswith("description: ") for x in lines[:4]):
        errors.append(f"Check skill metadata for {name}")
for name in ("CLAUDE.md", "GEMINI.md"):
    if (root / name).read_text().strip() != "@AGENTS.md":
        errors.append(f"Expected shared import in {name}")
notes = [*root.glob("*.md"), *root.glob("docs/**/*.md"), *root.glob("results/*.md"), *root.glob("results/*/README.md"),
         *root.glob(".github/*.md"), *skills]
for path in notes:
    for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
        if target.startswith(("https://", "http://", "#")):
            continue
        ref = (path.parent / target.split("#")[0]).resolve()
        if root not in ref.parents or not ref.is_file():
            errors.append(f"{path.name}: missing {target}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"Checked {len(notes)} Markdown files and {len(skills)} shared skills.")
