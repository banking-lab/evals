"""Flag clauses that cite a missing rule or break an upper or lower limit in the rule they cite.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"
LOWER = r"\b(?:at least|no less than|not less than|no fewer than|not fewer than|a minimum of) (\d+ \w+)"


def read(text):
    rules = dict(re.findall(r"^(R\d+): (.+)$", text, re.M))
    clauses = re.findall(r"^(D\d+): (.+) \((R\d+)\)$", text, re.M)
    return rules, clauses


def amount(text):
    """Return the first amount in the text as (kind, size), or None."""
    found = re.search(r"\b(\d+) (\w+)", text)
    if not found:
        return None
    unit = found[2].lower().removesuffix("s")
    kind, factor = UNITS.get(unit, (unit, 1))
    return kind, int(found[1]) * factor


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        value = amount(words)
        for pattern, broken in ((UPPER, lambda v, l: v > l), (LOWER, lambda v, l: v < l)):
            found = re.search(pattern, rules[rule], re.I)
            limit = amount(found[1]) if found else None
            if limit and value and limit[0] == value[0] and broken(value[1], limit[1]):
                yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
