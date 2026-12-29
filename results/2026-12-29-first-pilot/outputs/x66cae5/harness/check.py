"""Flag clauses that cite a missing rule, exceed the upper limit in the rule they cite,
or name a customer group that the cited rule does not cover.

The group test reads only wording such as "business customers" or "all clients". It does not
see other kinds of people or things, or a clause that silently drops the rule's group.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"


PEOPLE = r"\b((?:[\w-]+(?:, | and | or | and for | or for ))*[\w-]+) (?:customers?|clients?)\b"
PLAIN = {"the", "a", "an", "this", "that", "these", "those", "its", "their", "our", "your", "of", "for",
         "to", "with", "from", "by", "before", "after", "when", "if", "let", "give", "ask", "tell", "and", "or"}
EVERYONE = {"all", "every", "any", "each"}
EXCLUSION = r"\b(?:not|except|excluding|other than|unless)\b|\bnon-"


def groups(text):
    """Return the customer groups named in the text; "*" stands for all customers."""
    named = set()
    for found in re.findall(PEOPLE, text.lower()):
        words = re.split(r", | and for | or for | and | or ", found)
        if words[-1] in EVERYONE:
            named.add("*")
        elif words[-1] not in PLAIN:
            named.update(word for word in words if word not in PLAIN | EVERYONE)
    return named


def outside_group(words, rule):
    covered = groups(rule)
    if not covered or "*" in covered or re.search(EXCLUSION, rule.lower()):
        return False
    return bool(groups(words) - covered)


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
        if outside_group(words, rules[rule]):
            yield clause
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, amount(words)
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
