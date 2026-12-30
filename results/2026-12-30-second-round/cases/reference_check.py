# BLCANARY-8de58e2a0e0b96aa198cb2ad155ae301
"""Flag clauses that cite a missing rule, break an upper or lower limit, fall outside a time range,
or break a share, exception, order, ban or separation of duties.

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
    return kind == other and not (first <= value <= last if first <= last else value >= first or value <= last)


EXCEPT = r"\b(?:except(?: for)?|apart from|other than|with the exception of|but(?: not)?)\b (?!the \w+ who)([^,.]+)"
BAN = r"\b(?:not|never|nobody|banned|forbidden|no)\b"
APART = r"\b(?:different people|same person|another|never the one|other than the \w+ who|that they)\b"
SMALL = set("""the a an is are be in on of to by and then from it its with has have been that who for not never nobody
banned forbidden must every all any before after once first second prior out at this one""".split())


def stems(text):
    """Return the start of every content word, so that "signed" and "sign" agree."""
    return [w[:4] for w in re.findall(r"[a-z]+", text.lower()) if w not in SMALL]


def share(words, rule):
    """Tell whether two amounts in the clause break a share such as 2 percent, a quarter or 3 in 10."""
    found = re.search(r"\b(\d+) percent\b|\ba (half|third|quarter)\b|\b(\d+) in (\d+)\b", rule)
    sizes = [int(n) for n in re.findall(r"\b\d+\b", words)]
    if not found or len(sizes) != 2:
        return False
    part = (int(found[1]) / 100 if found[1] else dict(half=1 / 2, third=1 / 3, quarter=1 / 4)[found[2]] if found[2]
            else int(found[3]) / int(found[4]))
    value = min(sizes) / max(sizes)
    return value < part if re.search(r"\bat least\b", rule, re.I) else value > part


def excluded(words, rule):
    found = re.search(EXCEPT, rule, re.I)
    return bool(found) and not re.search(APART, rule) and not re.search(EXCEPT, words, re.I) \
        and set(stems(found[1])) <= set(stems(words))


def order(text):
    """Return the first and second step of a sentence as lists of stems, or None."""
    lead = re.match(r"(After|Once|Before) ([^,]+), (.+)", text)
    if lead:
        steps = lead[2], lead[3]
        return tuple(map(stems, steps if lead[1] != "Before" else steps[::-1]))
    found = re.match(r"(.+?),? (before|prior to|after|once|then|first and|and) (.+)", text)
    if not found:
        return None
    steps = found[1], found[3]
    return tuple(map(stems, steps[::-1] if found[2] in ("after", "once") else steps))


def reversed_steps(words, rule):
    if not re.search(r"\b(?:before|after|once|prior to)\b", rule, re.I):
        return False
    wanted, given = order(rule), order(words)
    if not wanted or not given:
        return False
    first, second = set(wanted[0]) - set(wanted[1]), set(wanted[1]) - set(wanted[0])
    return bool(first & set(given[1]) and second & set(given[0]))


def banned(words, rule):
    return bool(re.search(BAN, rule, re.I)) and not re.search(APART, rule) and not re.search(BAN, words, re.I) \
        and set(stems(rule)) <= set(stems(words))


def alone(words, rule):
    """Tell whether one named person does work that the rule splits between people."""
    names = [w for w in re.findall(r"(?<=\s)[A-Z][a-z]+\b", words) if w not in DAYS + MONTHS]
    return bool(re.search(APART, rule)) and len(set(names)) == 1


def flagged(text):
    rules, clauses = read(text)
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        upper, lower = (re.search(limit, rules[rule]) for limit in (UPPER, LOWER))
        most, least = (amount(found[1]) if found else None for found in (upper, lower))
        value = amount(words)
        if value and most and most[0] == value[0] and value[1] > most[1]:
            yield clause
        elif value and least and least[0] == value[0] and value[1] < least[1]:
            yield clause
        elif any(test(words, rules[rule]) for test in (outside, share, excluded, reversed_steps, banned, alone)):
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
