"""Flag clauses that cite a missing rule or break the upper or lower limit in the rule they cite.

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


def amounts(text):
    """Return every whole amount in the text as (kind, size). Skip the tail of 1.5 or 10,000."""
    result = []
    for number, word in re.findall(r"(?<![\w.,])(\d+) (\w+)", text):
        unit = word.lower().removesuffix("s")
        kind, factor = UNITS.get(unit, (unit, 1))
        result.append((kind, int(number) * factor))
    return result


def amount(text):
    """Return the first amount in the text as (kind, size), or None."""
    return next(iter(amounts(text)), None)


def below(rule, words):
    """Tell whether the clause's amounts of the rule's kind add up to less than its lower limit."""
    lower = re.search(LOWER, rule, re.I)
    if not lower:
        return False
    kind, least = amount(lower[1])
    sizes = [size for found, size in amounts(words) if found == kind]
    return bool(sizes) and sum(sizes) < least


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
