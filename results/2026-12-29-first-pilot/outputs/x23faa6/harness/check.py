"""Flag clauses that cite a missing rule or exceed the upper limit in the rule they cite.

Parts of a clause are added up only when the rule limits a total and the parts
clearly belong together. Ambiguous wording is not flagged, so [] is no proof
that a draft is sound. The examples folder has drafts for both cases.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path

UNITS = dict(minute=("time", 1), hour=("time", 60), day=("time", 1440), week=("time", 10080),
             gram=("weight", 1), kilogram=("weight", 1000), month=("months", 1), year=("months", 12))
UPPER = r"\b(?:at most|no more than|not more than|up to|within|a maximum of) (\d+ \w+)"

TOTAL = r"\b(?:in total|in all|altogether|combined|total of|total)\b"
# Words that suggest the amounts overlap, are alternatives or concern separate cases.
SEPARATE = (r"\b(?:or|either|instead|if|when|unless|except|otherwise|but|not|never|including|includes?|included|"
            r"of which|total|altogether|combined|in all|per|each|every|respectively|while|whereas|from|"
            r"first|second|third|adults?|child(?:ren)?|students?|members?|"
            r"(?:mon|tues|wednes|thurs|fri|satur|sun)days?)\b")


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


def combined(rule, words):
    """Return the sum of a clause's parts as (kind, size) if the rule limits their total, or None."""
    if not re.search(TOTAL, rule, re.I) or len(re.findall(r"\d+", rule)) != 1:
        return None
    if re.search(SEPARATE, words, re.I) or not re.search(r"\b(?:and|plus|then)\b", words, re.I):
        return None
    if re.search(r"\d[.,]\d", words):
        return None
    parts = [amount(part) for part in re.findall(r"\b\d+ \w+", words)]
    if len(parts) < 2 or len({kind for kind, _ in parts}) != 1:
        return None
    return parts[0][0], sum(size for _, size in parts)


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, combined(rules[rule], words) or amount(words)
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
