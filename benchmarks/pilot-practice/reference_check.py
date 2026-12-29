# BLCANARY-public-pilot-practice
"""Flag clauses that cite a missing or replaced rule, or exceed the limit in the rule they cite.

Usage: python check.py DRAFT. Prints a JSON list of flagged clause IDs.
"""
import json
import re
import sys
from pathlib import Path


def read(text):
    rules = dict(re.findall(r"^(R\d+): (.+)$", text, re.M))
    clauses = re.findall(r"^(D\d+): (.+) \((R\d+)\)$", text, re.M)
    return rules, clauses


UNITS = dict(minute=1, hour=60, day=1440, week=10080, gram=1, kilogram=1000)


def amount(text):
    found = re.search(r"(\d+) (" + "|".join(UNITS) + r")s?\b", text)
    return int(found[1]) * UNITS[found[2]] if found else None


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules or "Replaced by" in rules[rule]:
            yield clause
            continue
        limit, value = amount(rules[rule]), amount(words)
        if limit is not None and value is not None and value > limit:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
