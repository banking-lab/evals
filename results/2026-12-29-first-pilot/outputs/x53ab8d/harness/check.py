"""Flag clauses that cite a missing rule or exceed the upper limit in the rule they cite.

When the rule limits a total, the separate amounts of that kind in a clause are added up.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
UPPER = rf"\b(?:at most|no more than|not more than|up to|within|a maximum of) ({NUMBER} \w+)"
TOTAL = r"\b(?:in total|in all|altogether|combined)\b"
# Words showing that the amounts in a clause may not be separate parts to add up.
NOT_PARTS = r"\b(?:total|in all|altogether|combined|including|includes|of which|or|either|not|instead|from|between|if|unless)\b"


def read(text):
    rules = dict(re.findall(r"^(R\d+): (.+)$", text, re.M))
    clauses = re.findall(r"^(D\d+): (.+) \((R\d+)\)$", text, re.M)
    return rules, clauses


def amounts(text):
    """Return every amount in the text as (kind, size)."""
    for number, unit in re.findall(rf"(?<![\d.,])({NUMBER}) (\w+)", text):
        unit = unit.lower().removesuffix("s")
        kind, factor = UNITS.get(unit, (unit, 1))
        yield kind, Fraction(number.replace(",", "")) * factor


def amount(text):
    """Return the first amount in the text as (kind, size), or None."""
    return next(amounts(text), None)


def size(words, kind, total):
    """Return the size the clause reaches in this kind of amount, or None."""
    if total and not re.search(NOT_PARTS, words, re.I):
        parts = [n for k, n in amounts(words) if k == kind]
        return sum(parts) if parts else None
    first = amount(words)
    return first[1] if first and first[0] == kind else None


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit = amount(upper[1]) if upper else None
        if not limit:
            continue
        value = size(words, limit[0], re.search(TOTAL, rules[rule], re.I))
        if value is not None and value > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
