"""Count citations of a changed article in notes that count as informed (brain PR 228). Usage: informed.py BRAIN_CLONE. A hit is not a mistake."""
import re, sys
from datetime import date
from pathlib import Path
R = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(R / "scripts")); sys.dont_write_bytecode = True
import amended, research
audit = research.Audit(R, date(2026, 12, 31)); changes, settled, _ = amended.table((R / amended.NOTE).read_text(), audit.sources)
total, away = 0, []
for path in sorted(R.glob("0[0-8]*/**/*.md")):
    text = path.read_text(); links = set(amended.LINK.findall(text)) | {path.stem}
    for newer, rows in changes.items():
        for older, forms, which, compared in rows:
            if (path.stem, newer) in settled or path.stem in compared or not (re.search(rf"\b{newer}\b", text) or links & compared): continue
            for n, line in enumerate(text.splitlines(), 1):
                names = [k for k, (first, last) in amended.cited(line, older, forms).items() if any(first <= b and a <= last for a, b in which)]
                total += bool(names)
                if names and not re.search(rf"\b{newer}\b", line) and not set(amended.LINK.findall(line)) & compared: away.append(f"{path.name}:{n} {older} {', '.join(names)}, changed by {newer}")
print("\n".join(away)); print(f"{total} lines, {len(away)} of them name neither the newer source nor the comparison")
