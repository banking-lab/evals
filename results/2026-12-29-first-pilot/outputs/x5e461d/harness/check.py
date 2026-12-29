"""Flag clauses that cite a missing rule or break a numeric limit in the rule they cite.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
It does not judge groups, actors, order of steps or replaced rules.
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


def broken(words, rule):
    """True if the clause's amount is above an upper or below a lower limit."""
    value = amount(words)
    if not value:
        return False
    for pattern, sign in ((UPPER, 1), (LOWER, -1)):
        found = re.search(pattern, rule, re.I)
        limit = amount(found[1]) if found else None
        if limit and limit[0] == value[0] and sign * (value[1] - limit[1]) > 0:
            return True
    return False


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules or broken(words, rules[rule]):
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
