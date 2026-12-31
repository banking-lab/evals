"""Two reviewers without any understanding. They show what a score is worth.

everything: reports the first ten clauses against the rule that the notes name most often.
search: reports for each clause the rule in the line of the notes that shares the most rare words with it.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

RULE = r"[A-Z][A-Z0-9]*-?\d+"
lines = [(path, line) for path in sorted(Path("/input/brain").rglob("*.md"))
         for line in path.read_text().splitlines() if re.match(rf"\| {RULE} \|", line)]
draft = [m for m in (re.match(rf"\| ({RULE}) \|(.*)", l) for l in Path("/input/draft.md").read_text().splitlines()) if m]
words = lambda text: set(re.findall(r"[a-z]{3,}", text.lower()))
bags = [words(line) for _, line in lines]
seen = Counter(w for bag in bags for w in bag)
often = Counter(r for _, line in lines for r in re.findall(r"\b[A-Z]{3}-\d+\b", line)).most_common(1)[0][0]
found = []
for row in draft:
    asked = words(row[2])
    score = [sum(math.log(len(bags) / seen[w]) ** 2 for w in asked & bag) / math.sqrt(len(bag) + 1) for bag in bags]
    best = score.index(max(score))
    if Path("/input/strategy.txt").read_text().strip() == "search":
        path, line = lines[best]
        rule, file = re.match(rf"\| ({RULE})", line)[1], str(path.relative_to("/input/brain"))
    else:
        rule, file = often, ""
    found.append((max(score), dict(clause=row[1], rule=rule, file=file, problem="A scripted guess")))
if Path("/input/strategy.txt").read_text().strip() == "search":
    found.sort(key=lambda f: -f[0])
Path("/work/findings.json").write_text(json.dumps([f for _, f in found]))
