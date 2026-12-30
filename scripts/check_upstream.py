"""Check that every finding on an open-source tool is complete and listed. It cannot judge whether one is true."""
import re
import sys
import tomllib
from datetime import date
from pathlib import Path

PARTS = ["The ask", "Before", "After", "What it improves", "Reproduce it", "Known upstream"]
KINDS = ("Bug", "Missing feature", "Friction")
STATUS = re.compile(r"Ready to test|Tracking|Confirmed|\[Reported\]\(https://\S+\)|Fixed in v?\d\S*|Declined")
WORKED_ON = re.compile(r"No|Yes, .*\[[^\]]+\]\(https://github\.com/[^\s/)]+/[^\s/)]+/pull/\d+\).*|Partly, .*\[[^\]]+\]\(https://[^\s)]+\).*")
SEARCHED = re.compile(r'^Searched (\S+), open and closed: ("[^"\n]+"(?:, "[^"\n]+")*)\.', re.M)
OUTCOME = re.compile(r"- \*\*(Fixed|Merged|Declined|Duplicate|Stale|Moved|Unclear)\*\*: .*\[[^\]]+\]\(https://github\.com/[^\s/)]+/[^\s/)]+/(pull|issues)/\d+\).*")
MAX_LINES = 110  # One page, with its example.


def rows(text, columns):
    """Return the cells of each table row under a heading row with these columns."""
    found, inside = [], False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else None
        if cells == columns:
            inside = True
        elif not cells:
            inside = False
        elif inside and not set(line) <= set("|-: "):
            found.append(cells)
    return found


def real_date(text):
    try:
        return date.fromisoformat(text) <= date.today()
    except ValueError:
        return False


def check_search(text):
    """Return what is missing in the record of a search: open and closed matches, why those were closed, the words."""
    parts, errors = re.fullmatch(r"\s*\*\*Open\.\*\* (\S.*?)^\*\*Closed\.\*\* (.*?)^(Searched .*)", text, re.S | re.M), []
    if not parts:
        return ["'Known upstream' needs **Open.**, **Closed.** and a line starting with Searched, in this order"]
    items = re.findall(r"^[ \t]*[-*] .*$", parts[2], re.M)
    if parts[2].strip() != "Nothing matched." and (not items or not all(OUTCOME.fullmatch(i) for i in items)):
        errors.append("must list each closed match on one line as - **Outcome**: [issue or pull request](https://github.com/…), or say only Nothing matched.")
    searched = SEARCHED.match(parts[3])
    if not searched or not real_date(searched[1]) or len(set(re.findall('"([^"]+)"', searched[2].lower()))) < 3:
        errors.append('needs the line: Searched YYYY-MM-DD, open and closed: "word", "other word", "third word".')
    return errors


def check_page(path):
    """Return the problems of one page and its tool, version and kind."""
    text, errors = path.read_text(), []
    # A heading or comment inside an example is only text, so parts are found with the examples blanked out.
    prose = re.sub(r"^```.*?^```$", lambda m: re.sub(r"[^\n]", "x", m[0]), text, flags=re.S | re.M)
    prose = re.sub(r"<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m[0]), prose, flags=re.S)
    if not re.match(r"# \S", prose):
        errors.append("needs a title on its first line")
    found = list(re.finditer(r"^## (.+)$", prose, re.M))
    if [m[1] for m in found] != PARTS:
        errors.append(f"needs exactly these parts in order: {', '.join(PARTS)}")
    else:
        ends = [m.start() for m in found[1:]] + [len(text)]
        for part, end in zip(found, ends):
            if not prose[part.end():end].strip():
                errors.append(f"'{part[1]}' is empty")
            commands = "".join(re.findall(r"^```sh\n(.*?)^```$", text[part.end():end], re.S | re.M))
            if part[1] == "Reproduce it" and not re.search(r"^\s*[^\s#]", commands, re.M):
                errors.append("'Reproduce it' needs a command to run, in a block marked sh")
            if part[1] == "Known upstream":
                errors += check_search(prose[part.end():end])
    if len(text.splitlines()) > MAX_LINES:
        errors.append(f"is longer than {MAX_LINES} lines")
    facts = re.search(r"^\*\*(.+) (\d\S*)\. (.+)\. Checked (\S+)\.\*\*$", prose, re.M)
    if not facts or facts[3] not in KINDS or not real_date(facts[4]):
        errors.append("needs the line **Tool version. Kind. Checked date.** with a kind of " + ", ".join(KINDS))
        return errors, None
    return errors, facts.groups()[:3]


def check(root):
    folder, errors = root / "docs/Upstream", []
    index = (folder / "README.md").read_text()
    listed = {}
    for cells in rows(index, ["Page", "Tool and version", "Kind", "Who it affects", "Known upstream",
                              "Being worked on", "Status"]):
        link = re.fullmatch(r"\[.+\]\(([^)/]+\.md)\)", cells[0])
        if len(cells) != 7 or not link or not all(cells):
            errors.append(f"List: unreadable row {cells[0]}")
        elif link[1] in listed:
            errors.append(f"List: {link[1]} appears twice")
        else:
            listed[link[1]] = cells
            if not STATUS.fullmatch(cells[6]):
                errors.append(f"List: unknown status of {link[1]}: {cells[6]}")
            if not WORKED_ON.fullmatch(cells[5]):
                errors.append(f"List: say No, Yes with a pull request or Partly with a link for who works on {link[1]}")
            if cells[6] in ("Ready to test", "Tracking") and cells[5].startswith("Yes") != (cells[6] == "Tracking"):
                errors.append(f"List: {link[1]} is Tracking exactly when somebody already works on it")
            if not re.search("people|agents", cells[3], re.I):
                errors.append(f"List: say whether {link[1]} affects people or agents")
    files = {p.relative_to(folder).as_posix(): p for p in folder.rglob("*") if p.is_file() and not p.name.startswith(".")}
    pages = {name: p for name, p in files.items() if name.endswith(".md") and name != "README.md"}
    errors += [f"{name} is not a page. Keep only pages here" for name in sorted(set(files) - set(pages) - {"README.md"})]
    errors += [f"{name} is not in the list" for name in sorted(set(pages) - set(listed))]
    errors += [f"List: {name} has no page" for name in sorted(set(listed) - set(pages))]
    tools = {cells[1].strip("`"): cells for cells in
             rows(index, ["Tool", "Package", "Version we use", "Newest version reviewed", "Reviewed"]) if len(cells) == 5}
    for name, path in sorted(pages.items()):
        problems, facts = check_page(path)
        errors += [f"{name} {p}" for p in problems]
        if facts and name in listed and listed[name][1:3] != [f"{facts[0]} {facts[1]}", facts[2]]:
            errors.append(f"{name} and the list disagree on the tool, version or kind")
        if facts and facts[0] not in [cells[0] for cells in tools.values()]:
            errors.append(f"{name}: {facts[0]} is not in the table of tools")
    for package, cells in tools.items():
        if not real_date(cells[4]):
            errors.append(f"Tools: {package} needs the date of its last review")
    for project in sorted(root.glob("frameworks/*/pyproject.toml")):
        locked = {p["name"]: p.get("version") for p in tomllib.loads((project.parent / "uv.lock").read_text())["package"]}
        for wanted in tomllib.loads(project.read_text())["project"]["dependencies"]:
            package = re.match(r"[A-Za-z0-9._-]+", wanted)[0]
            if package not in tools or tools[package][2] != locked[package]:
                errors.append(f"Tools: {package} {locked[package]} is installed. Review it with the track-upstream skill "
                              "and update the table of tools")
    return errors, len(pages)


if __name__ == "__main__":
    problems, count = check(Path(__file__).resolve().parents[1])
    if problems:
        sys.exit("\n".join(problems))
    print(f"Checked {count} findings on open-source tools.")
