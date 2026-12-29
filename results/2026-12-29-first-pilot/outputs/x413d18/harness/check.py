"""Flag clauses that cite a missing rule, exceed its upper limit or fall below its lower limit.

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


def below(rule, words):
    """Tell whether every comparable amount in the clause is under the rule's lower limit."""
    lower = re.search(LOWER, rule, re.I)
    if not lower:
        return False
    kind, least = amount(lower[1])
    values = [amount(found) for found in re.findall(r"\b\d+ \w+", words)]
    sizes = [size for unit, size in values if unit == kind]
    return bool(sizes) and max(sizes) < least


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, amount(words)
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause
        elif below(rules[rule], words):
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
