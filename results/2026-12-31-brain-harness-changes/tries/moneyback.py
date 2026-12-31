"""Which sentences does the draft check of brain PR 197 list under 'Money given back'? Usage: moneyback.py BRAIN_CLONE"""
import re, sys
from pathlib import Path
brain = Path(sys.argv[1]); sys.path.insert(0, str(brain / "scripts")); sys.dont_write_bytecode = True
import review
P = review.PROMPT_PATTERNS["Money given back"]
hit = lambda t: all(p.search(t) for p in P)
BACK = ["The bank refunds the payer.", "The bank reimburses the payer for the loss.", "The payer is made whole within one day.", "The booking is reversed.", "The bank reverses the debit.", "The bank cancels the debit.", "The amount is booked to the payer again.",
 "The debit is undone.", "The bank compensates the customer with the amount.", "The reservation ends and the funds are free.", "The hold expires.", "The bank drops the hold.", "The money comes back to the payer.", "The bank sends the money back.", "The service pays the amount back to the bank.",
 "The bank repays the amount.", "The amount is available to the payer again.", "The payer receives the amount again.", "A correcting entry of 50 EUR in favour of the payer follows.", "The bank restores the account to the state before the debit.", "The bank credits the payer with 50 EUR.",
 "The bank credits 50 EUR to the payer.", "The recall succeeds and the funds are with the payer's bank.", "The bank makes good the amount.", "The chargeback puts the amount on the account."]
OTHER = ["The first release has no cards.", "This is out of scope for the release.", "The service returns an error.", "The query returned no row.", "The clerk goes back to the list of orders.", "The operator restores the backup.", "The bank releases the statement on the first business day.", "The payer gets an answer.",
 "The bank keeps the money.", "The order is refused.", "The customer confirms the payee.", "The clock is set forward."]
print("Money given back, listed:", sum(map(hit, BACK)), "of", len(BACK), "\n  not listed:", [t for t in BACK if not hit(t)])
print("Something else, listed:", sum(map(hit, OTHER)), "of", len(OTHER), [t for t in OTHER if hit(t)])
lines = [(f.stem, n, l) for f in sorted((brain / "05-Specifications").glob("**/*.md")) for n, l in enumerate(f.read_text().splitlines(), 1) if l.strip() and not l.startswith("#")]
found = [x for x in lines if hit(x[2])]
print(f"Specification notes: {len(found)} of {len(lines)} lines listed, in {len({x[0] for x in found})} of {len({x[0] for x in lines})} notes")
words = {}
for _, _, l in found:
    for m in P[0].finditer(l): words[m[0].lower()] = words.get(m[0].lower(), 0) + 1
print("Most frequent:", sorted(words.items(), key=lambda x: -x[1])[:14])
# Lines about money back that the check does not list, by words that it does not know.
miss = [x for x in lines if not hit(x[2]) and re.search(r"\b(revers(?:es|ed|al)|repa(?:y|ys|id)|reimburs\w*|undo(?:es|ne)?|hold (?:ends|expires|falls)|ends? the hold|free the hold|pays? .{0,30}\bagain|cancels? the (?:debit|hold)|compensat\w*)\b", l := x[2], re.I)]
print("Not listed, with another word for it:", len(miss)); [print("  ", n, i, re.sub(r"\s+", " ", l)[:260]) for n, i, l in miss[:40]]
