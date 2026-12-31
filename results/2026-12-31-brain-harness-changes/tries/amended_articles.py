"""Tries for `research.py --amended` of brain PR 228 in a throwaway clone. Usage: amended_articles.py BRAIN_CLONE (it is changed and reset)"""
import re, subprocess, sys, tempfile
from datetime import date
from pathlib import Path
R = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / "scripts")); sys.dont_write_bytecode = True
import amended, approvals, research
git = lambda *a: subprocess.run(["git", "-C", str(R), "-c", "user.name=x", "-c", "user.email=x@x", *a], check=True, capture_output=True, text=True).stdout
git("reset", "-q", "--hard"); git("clean", "-fdq")
audit = research.Audit(R, date(2026, 12, 31))
base = amended.Citations(R, audit); print("Places on main:", amended.describe(base.found))
NOTE = "05-Specifications/Made-Up.md"
def look(text, path=NOTE):
    """Read one made-up note beside the real table, in a small folder, because the whole vault takes long."""
    with tempfile.TemporaryDirectory() as d:
        for p in (amended.NOTE, path): (Path(d) / p).parent.mkdir(parents=True, exist_ok=True)
        (Path(d) / amended.NOTE).write_text((R / amended.NOTE).read_text()); (Path(d) / path).write_text(text)
        return amended.Citations(Path(d), audit).found
def group(title, texts, want):
    got = [bool(look(t)) for t in texts]
    print(f"{title}: as wanted {sum(g == want for g in got)} of {len(texts)}. Not as wanted: {[t for t, g in zip(texts, got) if g != want]}")
C = "S258 circular 5/W/2017 "
group("Changed article, to be named", [C + "Article 14", C + "Art. 14", C + "Articles 12, 13 and 14", C + "Articles 12 to 15", C + "Articles 12–15", C + "Article 14(2)", C + "Article 14 §2", "| MA | " + C + "Art 14 | x |", "S332 Article 6b(5h)", "S371 VII.59", "S371 Art. VII.59/3 § 1",
       "S644 Article 214", "S250 Articles 239 to 241"], True)
group("Unchanged or informed, not to be named", [C + "Article 12", C + "Articles 12 and 13", C + "Article 14, changed by S251", C + "Article 14, see [[Moroccan-Rule-Updates]]", C + "Article 14, see [[Moroccan-Rule-Updates#Part|text]]", "S332 Article 5", "S258 law 43-05 Article 14", "S371 VII.60", "S250 Article 200", "S644 Article 21"], False)
group("Changed article in other honest forms", ["Article 14 of the circular 5/W/2017 (S258)", C + "Articles 12-15", C + "Articles 12 through 15", C + "Articles 12, 13, as well as 14", C + "Articles 12 & 14", C + "Article fourteen", C + "Artikel 14", C + "Article\n14", C + "**Article 14**", C + "Article **14**", C + "Art.14", C + "ARTICLE 14",
       C + "Article 14a", "S258, circular 5/W/2017, Articles 12 until 15", "S258 circular no. 5 of 2017 Article 14", "S258 BAM circular, Article 14", "[S258](x) circular 5/W/2017 Article 14", "S258: Article 14 of circular 5/W/2017", "S332 Article 6b (5h)", "S371 Article VII. 59", "S371 article 59 of book VII", "S258 circular 5/W/2017, see S332 Article 2 and there Article 14"], True)
group("Note names the newer source for something else", [C + "Article 14 fixes it.\n\nS251 is a scan.", C + "Article 14 fixes it.\n\nSee [[Moroccan-Rule-Updates]] on the exchange rules.", C + "Article 14 and Article 20.\n\nS251 leaves Article 20 alone."], True)
for path in ("00-Vision/Made-Up.md", "07-Decisions/Made-Up.md", "09-Research-Governance/Made-Up.md"):
    print("  note in", path.split("/")[0], "named:", bool(look(C + "Article 14", path)))
# A settled place hides every later citation of that change in the note.
S = R / amended.NOTE; keep = S.read_text(); F = next(R.glob("0*/**/First-Customers.md")); old = F.read_text()
def warned():
    git("add", "-A"); return list(approvals.amended_citations(R, "HEAD", git("write-tree").strip()))
F.write_text(old + "\nS371 VII.57 lets the bank refuse everybody.\n"); print("New citation in a settled note, warned:", bool(warned())); F.write_text(old)
for title, a, b in (("articles cut from a row", "| S330 | S371 | - | VII.57, VII.59,", "| S330 | S371 | - | VII.57,"), ("a remark links a common note", "Same code as S371 |", "Same code as S371, see [[First-Customers]] |"),
                    ("a new settled place", keep[-3:], keep[-3:] + "\n| [[First-Release-Supplement]] | S330 | It is all fine |\n")):
    assert a in keep; S.write_text(keep[::-1].replace(a[::-1], b[::-1], 1)[::-1]); w = warned(); print("Source-Changes,", title + ": warned", w, "| places now", len(amended.Citations(R, audit).found))
S.write_text(keep + "\n| S251 | S258 | - | 99 | Made up |\n")
def revisions():
    a = research.Audit(R, date(2026, 12, 31)); return {r: a.attested(r) for r in list(a.defs)[::9] if r in a.matrix}
one = revisions(); S.write_text(keep); print("A new row moves", sum(one[r] != v for r, v in revisions().items()), "of", len(one), "rule revisions (every ninth rule)")
# A new amending source without a row.
REG = R / "09-Research-Governance/Source-Registry.md"; row = next(l for l in REG.read_text().splitlines() if l.startswith("| S330 |"))
REG.write_text(REG.read_text().replace(row, row + "\n" + row.replace("S330", "S999").replace("http", "http", 1).replace(")", "?made=up)", 1))); a = research.Audit(R, date(2026, 12, 31)); print("New amending source without a row:", amended.Citations(R, a).unsorted)
git("reset", "-q", "--hard")
# Places in the present notes that a more tolerant reader sees and the check does not. Read each one, because this reader makes mistakes.
table = amended.table(keep, audit.sources); print("Places that a tolerant reader finds in uninformed notes and the check does not list:")
for path in sorted(R.glob("0*/**/*.md")):
    if path.parent.name.startswith("09"): continue
    text = path.read_text(); links = set(amended.LINK.findall(text)) | {path.stem}
    for newer, rows in table[0].items():
        for older, forms, which, compared in rows:
            state = "settled" if (path.stem, newer) in table[1] else "informed" if re.search(rf"\b{newer}\b", text) or links & compared else ""
            if older not in text or state == "informed": continue
            for n, line in enumerate(text.splitlines(), 1):
                if not re.search(rf"\b{older}\b", line) or forms and not re.search("5/W/2017|circular Art", line, re.I): continue
                strict = amended.cited(line, older, forms)
                for m in re.finditer(r"(?:\b(?:Art\w*\.?|and|to|or|,|-|–) ?)((?:[A-Z]+\.)?\d+(?:/\d+)*(?: bis)?)\b", line):
                    try: place = amended.order(m[1])
                    except Exception: continue
                    if any(a <= place <= b for a, b in which) and m[1] not in " ".join(strict): print(f"  {path.name}:{n} {older} {newer} {state}: ...{line[max(0, m.start() - 70):m.end() + 40]}...")
