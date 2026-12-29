# BLCANARY-2058c374a5cbae3d60b095b81bfa81fa
"""Flag clauses that cite a missing rule or break the upper limit, total,
minimum or group in the rule they cite.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"


LOWER = (r"\b(?:at least|no fewer than|no less than|a minimum(?: \w+)? of) (\d+ \w+)", r"\b(\d+ \w+) or more")
TOTAL = r"\b(?:total|altogether|together|combined|included)\b"


def read(text):
    rules = dict(re.findall(r"^(R\d+): (.+)$", text, re.M))
    clauses = re.findall(r"^(D\d+): (.+) \((R\d+)\)$", text, re.M)
    return rules, clauses


def amounts(text):
    """Return every amount in the text as (kind, size)."""
    found = []
    for number, unit in re.findall(r"\b(\d+) (\w+)", text):
        unit = unit.lower().removesuffix("s")
        kind, factor = UNITS.get(unit, (unit, 1))
        found.append((kind, int(number) * factor))
    return found


def sizes(words, kind, total):
    """Return the sizes to compare. Amounts joined by "or" are alternatives, not parts of a total."""
    options = [[size for k, size in amounts(part) if k == kind] for part in re.split(r"\bor\b", words)]
    return [sum(option) for option in options if option] if total else [size for option in options for size in option]


def groups(text):
    """Return the people or things named after "for", without durations such as "for 3 weeks"."""
    names = set()
    for phrase in re.findall(r"\bfor ([^\d,.;]+)(?=[,.;]|$)", text, re.I):
        names |= {re.sub(r"^(the|an?|all) ", "", n.strip().lower()).removesuffix("s")
                  for n in re.split(r"\band\b|\bor\b", phrase)}
    return names


def broken(words, rule):
    upper = re.search(UPPER, rule)
    if upper:
        (kind, limit), = amounts(upper[1])
        if any(size > limit for size in sizes(words, kind, re.search(TOTAL, rule))):
            return True
    lower = next(filter(None, (re.search(pattern, rule) for pattern in LOWER)), None)
    if lower:
        (kind, limit), = amounts(lower[1])
        if any(size < limit for size in sizes(words, kind, False)):
            return True
    covered = groups(rule)
    return bool(covered) and not groups(words) <= covered


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules or broken(words, rules[rule]):
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
