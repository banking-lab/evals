"""Flag clauses that cite a missing rule, exceed the upper limit in the rule they cite
or apply that rule to a group it does not cover.

The group check compares wording such as "private customers" and "business customers".
It does not judge order, actors, minimums or replaced rules. An empty list is not proof
that a draft is sound.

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


# Groups of people or things. A group is (head noun, set of modifiers).
ALIAS = dict(retail="private", personal="private", individual="private",
             corporate="business", commercial="business")
ALL = {"all", "every", "each", "any", "both"}
PLAIN = ALL | set("a an the this that these those our your their its his her no one other such only "
                  "same and or for to from by with of in on at let".split())
CUT = (r"\b(?:over|under|above|below|with|without|of|from|who|whose|that|which|in|on|at|aged|to|"
       r"until|up|more|less|between|by|when|if)\b")
EXCEPT = r"\b(?:except(?: for)?|excluding|other than|apart from|but not|not for|not to|unlike)\b"
VERB = r"(?:may|must|can|cannot|get|need|are|is|pay|receive|have|has|needs|gets|pays|receives)"


def noun(word):
    if word.endswith("ies"):
        return word[:-3] + "y"
    return word[:-1] if word.endswith("s") and not word.endswith("ss") else word


def groups(phrase):
    """Read a plain phrase such as "private and business customers"."""
    phrase = re.split(CUT, phrase)[0]
    if re.search(r"\d", phrase):
        return []
    parts = [re.findall(r"[a-z-]+", p) for p in re.split(r"\b(?:and|or)\b", phrase)]
    parts = [p for p in parts if p]
    if not parts:
        return []
    last = parts[-1][-1]
    result = []
    for part in parts:
        shared = part is not parts[-1] and not part[-1].endswith("s")
        head, mods = (last, part) if shared else (part[-1], part[:-1])
        result.append((noun(head), {ALIAS.get(m, m) for m in mods if m not in PLAIN},
                       bool(ALL & set(mods))))
    return result


def leading(text):
    found = re.match(r"for ([^,:;]+),", text)
    return groups(re.split(EXCEPT, found[1])[0]) if found else []


def vocabulary(texts):
    """Collect the heads and modifiers that the draft uses to name groups."""
    heads, mods = {"customer", "client"}, set(ALIAS) | set(ALIAS.values())
    for text in texts:
        for head, words, _ in leading(text):
            heads.add(head)
            mods |= words
        found = re.match(rf"(?:(?:an?|the|all|every|each|any) )?([a-z-]+) ([a-z-]+) {VERB}\b", text)
        if found and found[1] not in PLAIN and noun(found[2]) in heads:
            mods.add(found[1])
    for text in texts:
        for word, head in re.findall(
                r"\b(?:for|to|from|by|except|than) (?:(?:an?|the|all|every|each|any) )?([a-z-]+) ([a-z-]+)", text):
            if noun(head) in heads and word not in PLAIN:
                mods.add(word)
    return heads, mods


def mentions(text, heads, mods):
    """Find groups named anywhere in the text, including "private and business customers"."""
    result = []
    names = "|".join(sorted(map(re.escape, mods), key=len, reverse=True))
    quant = "|".join(sorted(ALL))
    for found in re.finditer(
            rf"\b((?:(?:{quant}|{names}|and|or) )*)([a-z-]+)\b", text):
        if noun(found[2]) in heads:
            words = found[1].split()
            if words and words[-1] not in ("and", "or"):
                result += groups(re.sub(r"^(?:(?:and|or) )+", "", found[1]) + found[2])
            else:
                result.append((noun(found[2]), set(), False))
    return result


def scope(text, heads, mods):
    """Return (included groups, excluded groups)."""
    pieces = re.split(EXCEPT, text, maxsplit=1)
    without = mentions(re.split(r"[,.;]", pieces[1])[0], heads, mods) if len(pieces) > 1 else []
    return leading(text) or mentions(pieces[0], heads, mods), without


def wrong_group(words, rule, rules, heads, mods):
    covered, barred = scope(rule, heads, mods)
    used, _ = scope(words, heads, mods)
    for head, have, _ in used:
        if any(head == h and m and m <= have for h, m, _ in barred):
            return True
    if not covered:
        return False
    def inside(group):
        return any(group[0] == h and m <= group[1] for h, m, _ in covered)
    settled = any(inside(g) for g in used)
    elsewhere = [(h, m) for r in rules.values() for h, m, _ in leading(r.lower())]
    for group in used:
        head, have, every = group
        if inside(group):
            continue
        if any(head == h for h, _, _ in covered):
            if have or (every and not settled):
                return True
        elif leading(words) and leading(rule) and (head, have) in elsewhere:
            return True
    return False


def flagged(text):
    rules, clauses = read(text)
    heads, mods = vocabulary([t.lower() for t in [*rules.values(), *(c[1] for c in clauses)]])
    for clause, words, rule in clauses:
        if rule not in rules:
            yield clause
            continue
        if wrong_group(words.lower(), rules[rule].lower(), rules, heads, mods):
            yield clause
            continue
        upper = re.search(UPPER, rules[rule])
        limit, value = amount(upper[1]) if upper else None, amount(words)
        if limit and value and limit[0] == value[0] and value[1] > limit[1]:
            yield clause


if __name__ == "__main__":
    print(json.dumps(sorted(set(flagged(Path(sys.argv[1]).read_text())))))
