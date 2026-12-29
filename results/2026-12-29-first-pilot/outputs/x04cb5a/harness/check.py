"""Flag clauses that cite a missing rule or exceed the upper limit in the rule they cite.
Separate charges are added up when the rule limits a total.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"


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


def total(words, rule):
    """Return the amount to compare with the limit.

    When the rule limits a total and the clause lists separate charges
    ("19 euros for X and 14 euros for Y"), add up the charges of one kind.
    Alternatives joined by "or" are not added.
    """
    first = amount(words)
    if not first or not re.search(r"\bin total\b", rule) or re.search(r"\bor\b", words):
        return first
    parts = [amount(part) for part in re.findall(r"\b(\d+ \w+) for\b", words)]
    sizes = [size for kind, size in parts if kind == first[0]]
    return (first[0], sum(sizes)) if len(sizes) > 1 else first


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, total(words, rules[rule])
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
