"""Do the words that the report quotes stand in Brain, and does any script read a design review? Usage: quotes.py BRAIN_CLONE (at the tested commit)"""
import json, re, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve(); D = "09-Research-Governance/Design-Review.md"; S = ".agents/skills/{}/SKILL.md"; bad = 0
Q = [(S.format("developer-experience"), "an AI agent that works through the interface"), (D, "| Sign-in, rights, keys, an AI agent as a user | Security, backend |"),
     (S.format("developer-experience"), "Functions, messages, events, tables and texts are used by several writers"), (D, "| Tables, states, bookings, messages | Backend. Security too if a right, a key or personal data is touched |"),
     (S.format("frontend-architect"), "Say how sign-in, session and protection against foreign pages work in the browser"), (S.format("solution-architect"), "Name one wrong bank that would still pass the runs"),
     (S.format("backend-architect"), "Take the rules of one payment"), (S.format("backend-architect"), "So is a field that no rule or function uses"), (S.format("solution-architect"), "One that the design does not mention is a finding"),
     (S.format("frontend-architect"), "A fact without a function is a finding"), (D, "Without one it is an opinion and stands in a separate list"), (D, "The record names the commit, the roles, what was not read, and each finding with its result"),
     (D, "The role that made it sees the reason if it is refused"), (D, "marks the finding *confirmed*, *wrong*, *already accepted* or *same as another*"), (D, "It then starts as a new review"), (D, "Every role that the table asks for has read the present text"),
     (S.format("frontend-architect"), "Name the standard and the exact point when you report a fault"), (D, "The rule, the decision, the design principle by its ID, the accepted text or the document of a product"), (D, "Then it does the walks of its skill"),
     (D, "If the third round still brings one, stop and record *not reviewed*"), (D, "The first use therefore sets a reader without a role beside them on the same commit"), (D, "If a role brings nothing in two releases, drop it"),
     (S.format("technical-architect"), "stop one program between two of these steps"), (S.format("backend-architect"), "check what happens if the program stops just before and just after it"),
     (S.format("technical-architect"), "if two builders would answer it differently"), (S.format("backend-architect"), "two builders would differ"), (S.format("developer-experience"), "say what two writers would do differently")]
for f, q in Q:
    if q not in (R / f).read_text(): bad += 1; print("MISSING", f, "|", q)
print(len(Q) - bad, "of", len(Q), "quotes found")
walks = {n: len(re.findall(r"^\d\. \*\*", (R / S.format(n)).read_text(), re.M)) for n in ("solution-architect", "technical-architect", "security-architect", "backend-architect", "frontend-architect", "developer-experience")}
print("walks", walks, "together", sum(walks.values()))
print("scripts that name the review:", [p.name for p in (R / "scripts").glob("*.py") if re.search(r"design.review", p.read_text(), re.I)])
queue = json.loads((R / "09-Research-Governance/Work-Queue.json").read_text()); print("tasks that wait for the review:", [t["id"] for t in queue if "first-release-design-review" in t.get("after", [])])
W = lambda names: sum(len((R / n).read_text().split()) for n in names); T = [str(p.relative_to(R)) for p in (R / "04-Architecture").glob("First-Release-*.md")] + ["06-Evaluation-Strategy/First-Release-Judge.md"]
print("words in the", len(T), "notes of the design:", W(T), "| in the", len(list((R / "03-Product-Requirements").glob("First-Release-*.md"))), "accepted notes before it:", W([str(p.relative_to(R)) for p in (R / "03-Product-Requirements").glob("First-Release-*.md")]))
sys.exit(bool(bad))
