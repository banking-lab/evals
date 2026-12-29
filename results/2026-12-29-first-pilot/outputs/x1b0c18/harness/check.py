"""Flag clauses that cite a missing rule or exceed the upper limit in the rule they cite.

If the rule limits a total, amounts that the clause adds together are summed.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"

TOTAL = r"\b(?:total|altogether|combined|together|overall|sum)\b"
JOINED = r",|\b(?:and|plus|then|another)\b"
# Words that show the amounts are alternatives, parts of each other or deductions.
NOT_ADDED = (r"\b(?:or|of which|includ\w+|instead|otherwise|if|unless|minus|less|discount|refund\w*|"
             r"reduc\w+|from \d+ \w+ to|not|never|no)\b")


def read(text):
    rules = dict(re.findall(r"^(R\d+): (.+)$", text, re.M))
    clauses = re.findall(r"^(D\d+): (.+) \((R\d+)\)$", text, re.M)
    return rules, clauses


def amount(text):
    """Return the first amount in the text as (kind, size), or None."""
    found = re.search(r"\b(\d+) (\w+)", text)
    return size(found) if found else None


def size(found):
    unit = found[2].lower().removesuffix("s")
    kind, factor = UNITS.get(unit, (unit, 1))
    return kind, int(found[1]) * factor


def total(text, kind):
    """Return the total the clause states or adds up to, or None if that is unclear."""
    found = [m for m in re.finditer(r"\b(\d+) (\w+)", text) if size(m)[0] == kind]
    if len(found) < 2 or re.search(NOT_ADDED, text, re.I):
        return None
    sizes = [size(m)[1] for m in found]
    if re.search(TOTAL, text, re.I):
        return kind, max(sizes)
    gaps = (text[a.end():b.start()] for a, b in zip(found, found[1:]))
    return (kind, sum(sizes)) if all(re.search(JOINED, gap, re.I) for gap in gaps) else None


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, amount(words)
        if limit and re.search(TOTAL, rules[rule], re.I):
            value = total(words, limit[0]) or value
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
