"""Flag clauses that cite a missing rule, break an upper or lower limit, or fall outside a time range.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"
LOWER = r"\b(?:at least|no less than|not less than|no fewer than|a minimum of) (\d+ \w+)"
DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
MONTHS = ("January February March April May June July August September October November December").split()
MOMENT = r"\b(\d{1,2}:\d{2}|" + "|".join(DAYS + MONTHS) + r")\b"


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


def moment(text):
    """Return a clock time, weekday or month as (kind, position)."""
    for kind, names in (("day", DAYS), ("month", MONTHS)):
        if text in names:
            return kind, names.index(text)
    hours, minutes = text.split(":")
    return "clock", int(hours) * 60 + int(minutes)


def outside(words, rule):
    """Tell whether the clause names a moment outside the range in the rule."""
    span = re.search(rf"\b(?:from|between) {MOMENT} (?:to|and) {MOMENT}", rule)
    named = re.search(MOMENT, words)
    if not span or not named:
        return False
    (kind, first), (_, last), (other, value) = moment(span[1]), moment(span[2]), moment(named[1])
    return kind == other and first <= last and not first <= value <= last


def over_share(words, limit):
    """Tell whether a fee (first amount) exceeds a percentage limit of the loan (last amount)."""
    numbers = [int(number) for number, _ in re.findall(r"\b(\d+) (\w+)", words)]
    return len(numbers) == 2 and numbers[0] * 100 > limit * numbers[1]


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper, lower = (re.search(limit, rules[rule]) for limit in (UPPER, LOWER))
        most, least = (amount(found[1]) if found else None for found in (upper, lower))
        value = amount(words)
        if most and most[0] == "percent":
            if over_share(words, most[1]):
                yield clause
            continue
        if value and most and most[0] == value[0] and value[1] > most[1]:
            yield clause
        elif value and least and least[0] == value[0] and value[1] < least[1]:
            yield clause
        elif outside(words, rules[rule]):
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
