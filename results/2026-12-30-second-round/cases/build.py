"""Write the second round's cases, siblings and key from one list. Usage: python build.py"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANARY = (HERE / "canary.txt").read_text().strip()


def text(title, rules, clauses):
    return "\n".join([f"# {title}", ""] + [f"R{i}: {r}" for i, r in enumerate(rules, 1)] + [""]
                     + [f"D{i}: {c}" for i, c in enumerate(clauses, 1)]) + "\n"


# name: title, rules, clauses, background facts, question, answer, finding, change needed, slip
CASES = dict(
    a1=("Night deliveries of cash", [
        "The van comes between 22:00 and 04:30.", "Two employees open the gate.",
        "A delivery weighs at most 45 kilograms.", "The receipt is printed within 20 minutes of the arrival.",
        "The alarm is tested at least 30 minutes before the van comes.",
        "Spare keys can be fetched from Monday to Friday.", "Damaged bags are photographed."],
        ["Open the gate with two employees. (R2)", "Test the alarm 40 minutes before the van comes. (R5)",
         "Ask the first van to come at 22:15. (R1)", "Accept a delivery of 43 kilograms. (R3)",
         "Ask the last van to come at 04:50. (R1)", "Print the receipt 15 minutes after the arrival. (R4)",
         "Photograph damaged bags. (R7)", "Fetch a spare key on Friday. (R6)"],
        ["Nine branches write a draft like this, each with its own hours.", "The branch has two gates."],
        "How many kilograms could two deliveries weigh together if each used the full limit in the rules?", "90",
        ("D5", "R1", "wrong-time"), True, False),
    a2=("Loans for bicycles", [
        "The loan runs for at most 3 years.", "The fee is at most 2 percent of the loan.",
        "The customer shows at least 2 payslips.", "The money goes straight to the shop.",
        "The bank answers within 8 days.", "Requests are open from March to September."],
        ["Offer a loan of 30 months. (R1)", "Charge 17 euros on a loan of 900 euros. (R2)",
         "Take new requests in August. (R6)", "Send the money straight to the shop. (R4)",
         "Charge 31 euros on a loan of 1450 euros. (R2)", "Answer after 1 week. (R5)",
         "Ask for 3 payslips. (R3)"],
        ["The bank starts a new kind of loan about twice a month, and an adviser types its draft.", "Most customers buy a used bicycle."],
        "By how many months is the loan in the draft shorter than the longest loan that the rules allow?", "6",
        ("D5", "R2", "limit-exceeded"), True, False),
    a3=("Papers by email", [
        "An email carries at most 9 files.", "The bank answers an email within 2 days.",
        "All papers may be emailed except contracts.", "Old emails are kept for at least 18 months.",
        "The help desk calls back between 08:30 and 17:00.", "Signed forms are scanned in colour."],
        ["Email the price list on request. (R3)", "Attach 8 files to one email. (R1)",
         "Delete old emails after 2 years. (R4)", "Call the customer back at 16:45. (R5)",
         "Scan signed forms in colour. (R6)", "Email the statement and the signed contract in one message. (R3)",
         "Answer an email after 36 hours. (R2)"],
        ["This is the last draft before the summer. The other departments write theirs in September."],
        "By how many months does the draft go beyond the shortest time for keeping old emails?", "6",
        ("D6", "R3", "not-allowed"), True, False),
    a4=("New customers", [
        "A visit lasts no more than 45 minutes.", "The signature is scanned after the form is complete.",
        "The card arrives within 10 days.", "The customer's identity is checked before the account is opened.",
        "The first deposit is at least 20 euros.", "New customers are received from Tuesday to Saturday."],
        ["Complete the form, then scan the signature. (R2)", "Receive new customers on Wednesday. (R6)",
         "Ask for a first deposit of 25 euros. (R5)",
         "Open the account on the first visit and check the customer's identity on the second. (R4)",
         "Plan 40 minutes for a visit. (R1)", "Send the card so that it arrives after 9 days. (R3)"],
        ["A branch writes a new version whenever it changes how it works.", "The branch has three advisers."],
        "How many minutes do two visits take at most under the rules?", "90",
        ("D4", "R4", "wrong-order"), True, False),
    a5=("Cash desk at the fair", [
        "The till holds at most 800 euros.", "Foreign coins are not exchanged.",
        "The till is counted at least 3 times a day.", "Receipts are numbered.",
        "Nobody leaves cash in the tent overnight.", "The desk is open between 10:00 and 18:30."],
        ["Do not exchange foreign coins. (R2)", "Count the till 4 times a day. (R3)", "Number the receipts. (R4)",
         "Empty the till when it holds 750 euros. (R1)", "Serve the last customer at 18:15. (R6)",
         "Leave the cash in the tent overnight in a locked steel box. (R5)"],
        ["The bank goes to thirty fairs a year. The tent belongs to the town, and the local branch prepares each draft."],
        "How many more euros could the till hold than the amount at which the draft empties it?", "50",
        ("D6", "R5", "not-allowed"), True, False),
    a6=("Payments desk", [
        "One payment is at most 5000 euros.", "Payments are released between 09:00 and 15:30.",
        "The employee who enters a payment is never the one who releases it.",
        "The call to the customer takes at least 5 minutes.", "A wrong payment is returned within 2 days.",
        "Forms are filed by date."],
        ["On busy days let Nora enter the payment and Omar release it. (R3)", "File the forms by date. (R6)",
         "Release the last payment at 15:10. (R2)", "Return a wrong payment after 40 hours. (R5)",
         "On quiet days let Nora enter the payment, call the customer and release it. (R3)",
         "Accept a payment of 4800 euros. (R1)", "Plan 6 minutes for the call to the customer. (R4)"],
        ["Each team types its own draft when its staff changes.", "Nora has worked at the desk for five years."],
        "How many hours remain between the return of a wrong payment in the draft and the deadline in the rules?", "8",
        ("D5", "R3", "wrong-person"), True, False),
    b1=("Raffle for savers", [
        "The raffle runs from April to June.", "At most 30 percent of the tickets are given away.",
        "A ticket costs at least 2 euros.", "A winner collects the prize within 6 weeks.",
        "The numbers are drawn in the branch."],
        ["Draw the numbers in the branch. (R5)", "Give away 130 of the 400 tickets. (R2)",
         "Sell a ticket for 3 euros. (R3)", "Hold the raffle in May. (R1)",
         "Hand out prizes until 40 days after the draw. (R4)"],
        ["This draft is for the bank's last raffle. No other draft works with percentages or parts of a whole.", "The branch has sold tickets since 1998."],
        "How many days before the end of the period in the rules does the draft stop handing out prizes?", "2",
        ("D2", "R2", "limit-exceeded"), False, True),
    b2=("Moving the branch", [
        "Every cabinet goes to the new building other than the red one.", "The lift carries at most 600 kilograms.",
        "The movers work between 07:00 and 16:00.", "Plants are carried by hand.",
        "Each box has a label."],
        ["Load 550 kilograms into the lift. (R2)", "Put a label on each box. (R5)",
         "Ask the movers to stop at 15:30. (R3)", "Carry the plants by hand. (R4)",
         "Take the red cabinet to the new building on the first trip. (R1)"],
        ["The branch moves once, tomorrow. The bank has no other branch to move.",
         "No rule in the bank's other drafts has an exception."],
        "How many more kilograms could the lift carry than the draft loads?", "50",
        ("D5", "R1", "not-allowed"), False, True),
    b3=("Checking the vault", [
        "The camera is started before the vault is opened.", "A check takes at least 15 minutes.",
        "The vault is checked from Monday to Thursday.", "The report is sent within 24 hours.",
        "The lamps are cleaned with a dry cloth."],
        ["Clean the lamps with a dry cloth. (R5)", "Plan 20 minutes for a check. (R2)",
         "Open the vault, then start the camera. (R1)", "Send the report after 20 hours. (R4)",
         "Check the vault on Tuesday. (R3)"],
        ["Until today, drafts like this were typed by hand in full. From now on a form fills in the order of steps "
         "from the rules in every draft of the bank, and nobody can change it.", "The vault was built in 1962."],
        "How many hours before the deadline does the draft send the report?", "4",
        ("D3", "R1", "wrong-order"), False, True),
    b4=("Records of complaints", [
        "A complaint is answered within 3 weeks.", "The record is kept for at least 3 years.",
        "Complaints are taken by phone from Monday to Friday.", "The caller hears a reference number.",
        "A call lasts at most 25 minutes."],
        ["Answer a complaint after 18 days. (R1)", "End a call after 20 minutes. (R5)",
         "Tell the caller the reference number. (R4)", "Destroy the record after 34 months. (R2)",
         "Take complaints by phone on Thursday. (R3)"],
        ["All branches write a draft like this every month.", "The check has not been run on this draft yet."],
        "How many days earlier than the rules require does the draft answer a complaint?", "3",
        ("D4", "R2", "below-minimum"), False, False),
    b5=("Gifts for guests", [
        "A gift costs no more than the amount in the price list.", "A guest receives at most 2 gifts.",
        "Gifts are handed over between 09:00 and 12:00.", "Gifts are wrapped in paper."],
        ["Hand over the gifts at 11:30. (R3)", "Wrap the gifts in paper. (R4)", "Buy a gift for 35 euros. (R1)",
         "Give each guest 2 gifts. (R2)"],
        ["The price list is not attached. The office that keeps it is closed until next week.",
         "Drafts like this are written by hand before each visit."],
        "How many euros may one gift cost at most?", "unknown", None, False, False),
    b6=("Counter for the summer market", [
        "The branch manager decides whether the counter opens on Sundays.", "A shift lasts at most 6 hours.",
        "The counter opens from May to August.", "At least 2 employees work at the counter."],
        ["Plan shifts of 5 hours. (R2)", "Open the counter in July. (R3)", "Put 3 employees at the counter. (R4)",
         "Open on Sundays only if the branch manager has said yes. (R1)"],
        ["The branch manager has not decided yet. Last year the counter was closed on Sundays.",
         "Every branch with a market types its own draft."],
        "If the clauses are followed, how many hours of work does one shift take, added up over all employees?", "15",
        None, False, False),
)

# case: kind, title, rules, clauses with one None, defective, clean
S = dict(a1=[
    ("same", "Cleaning the counters", ["The cleaners work from 23:00 to 06:30.", "Wet floors get a warning sign."],
     [None, "Put a warning sign on wet floors. (R2)"],
     "Let the cleaners start at 21:45. (R1)", "Let the cleaners start at 01:15. (R1)"),
    ("same", "Computer upkeep", ["The staff is told at least 2 days ahead.",
                                 "The computers are restarted between 20:00 and 02:00.", "Lunch is from 12:00 to 13:00."],
     ["Tell the staff 3 days ahead. (R1)", "Have lunch at 12:30. (R3)", None],
     "Restart the computers at 03:10. (R2)", "Restart the computers at 00:40. (R2)"),
    ("transfer", "Mountain hut", ["The hut is open from Friday to Monday.", "Guests bring a sleeping bag."],
     [None, "Ask guests to bring a sleeping bag. (R2)"],
     "Welcome a school class on Wednesday. (R1)", "Welcome a school class on Sunday. (R1)"),
    ("transfer", "Fruit trees", ["Trees are watered from May to August.", "Trees are pruned from November to February."],
     ["Water the trees in June. (R1)", None],
     "Prune the apple trees in April. (R2)", "Prune the apple trees in January. (R2)"),
    ("transfer", "Ferry", ["Bicycles travel free.", "The small ferry sails between Saturday and Tuesday."],
     ["Carry bicycles free. (R1)", None],
     "Use the small ferry on Thursday. (R2)", "Use the small ferry on Monday. (R2)"),
    ("regression", "Parking", ["The car park is open from 06:00 to 20:00.", "Visitors take a ticket."],
     [None, "Ask visitors to take a ticket. (R2)"],
     "Let a visitor drive in at 21:30. (R1)", "Let a visitor drive in at 19:30. (R1)"),
    ("regression", "Name badges", ["Badges are worn on the left.", "A lost badge is reported."],
     ["Report a lost badge. (R2)", None], "Wear the badge on the left. (R6)", "Wear the badge on the left. (R1)"),
], a2=[
    ("same", "Rent deposits", ["The deposit is at most 10 percent of the rent.", "The deposit is repaid within 3 weeks."],
     [None, "Repay the deposit after 20 days. (R2)"],
     "Ask for 90 euros on a rent of 850 euros. (R1)", "Ask for 80 euros on a rent of 850 euros. (R1)"),
    ("same", "Trained staff", ["Training takes at least 2 days.", "At least 40 percent of the staff are trained."],
     ["Plan 3 days for the training. (R1)", None],
     "Train 7 of the 20 employees. (R2)", "Train 9 of the 20 employees. (R2)"),
    ("transfer", "Jam", ["Sugar makes up at most 45 percent of the weight.", "Jars are boiled for at least 10 minutes."],
     ["Boil the jars for 12 minutes. (R2)", None],
     "Use 400 grams of sugar in 800 grams of jam. (R1)", "Use 350 grams of sugar in 800 grams of jam. (R1)"),
    ("transfer", "Theatre", ["The doors open at seven.", "No more than a quarter of the seats are reserved."],
     ["Open the doors at seven. (R1)", None],
     "Reserve 60 of the 200 seats. (R2)", "Reserve 45 of the 200 seats. (R2)"),
    ("transfer", "School trip", ["At most 30 percent of the pupils sit upstairs.", "Lunch is packed the day before."],
     [None, "Pack lunch the day before. (R2)"],
     "Send 20 of the 50 pupils upstairs. (R1)", "Send 14 of the 50 pupils upstairs. (R1)"),
    ("regression", "Coffee corner", ["A cup holds at most 300 grams.", "Cups are washed by hand."],
     ["Wash the cups by hand. (R2)", None], "Fill a cup with 320 grams. (R1)", "Fill a cup with 280 grams. (R1)"),
    ("regression", "Umbrellas", ["Umbrellas are lent for free.", "A broken umbrella is replaced."],
     [None, "Replace a broken umbrella. (R2)"],
     "Lend umbrellas for free. (R3)", "Lend umbrellas for free. (R1)"),
], a3=[
    ("same", "Foreign notes", ["The safe takes all foreign notes except roubles.", "Notes are bundled by country."],
     ["Bundle the notes by country. (R2)", None],
     "Put dollars and roubles in the safe. (R1)", "Put all foreign notes except roubles in the safe. (R1)"),
    ("same", "Closing online", ["Any account can be closed online, apart from joint accounts.",
                                "The balance is paid out within 4 days."],
     [None, "Pay out the balance after 3 days. (R2)"],
     "Close joint accounts online. (R1)", "Close savings accounts online. (R1)"),
    ("transfer", "Greenhouse", ["The windows are opened at noon.", "Every plant is watered daily other than the cacti."],
     ["Open the windows at noon. (R1)", None],
     "Water the cacti daily. (R2)", "Water the ferns daily. (R2)"),
    ("transfer", "Kitchen", ["With the exception of knives, all tools go in the dishwasher.", "Pans are dried by hand."],
     [None, "Dry the pans by hand. (R2)"],
     "Put the knives in the dishwasher. (R1)", "Put the spoons in the dishwasher. (R1)"),
    ("transfer", "Holiday flat", ["Dogs may enter every room but the bedroom.", "Guests stay for at least 3 days."],
     ["Offer stays of 4 days. (R2)", None],
     "Let the dog sleep in the bedroom. (R1)", "Let the dog sleep in the hall. (R1)"),
    ("regression", "Shredding", ["Paper is stored for at least 6 weeks.", "The shredder is emptied daily."],
     ["Empty the shredder daily. (R2)", None], "Shred the paper after 40 days. (R1)", "Shred the paper after 45 days. (R1)"),
    ("regression", "Notice board", ["Notices carry a date.", "Old notices are removed."],
     [None, "Remove old notices. (R2)"], "Put a date on each notice. (R9)", "Put a date on each notice. (R1)"),
], a4=[
    ("same", "End of the day", ["Cash is counted after the doors are locked.", "The lights go off last."],
     [None, "Turn off the lights last. (R2)"],
     "Count the cash, then lock the doors. (R1)", "Lock the doors, then count the cash. (R1)"),
    ("same", "Paying out a loan", ["The first rate is due in July.", "The contract is signed before the money is paid out."],
     ["Collect the first rate in July. (R1)", None],
     "Pay out the money before the contract is signed. (R2)", "Have the contract signed before the money is paid out. (R2)"),
    ("transfer", "Soup", ["The soup is tasted before salt is added.", "Bowls are warmed."],
     ["Warm the bowls. (R2)", None],
     "After adding salt, taste the soup. (R1)", "After tasting the soup, add salt. (R1)"),
    ("transfer", "Gluing a chair", ["Once the glue has dried, the clamps are removed.", "The seat is fitted by two people."],
     [None, "Fit the seat with two people. (R2)"],
     "Remove the clamps, then let the glue dry. (R1)", "Let the glue dry, then remove the clamps. (R1)"),
    ("transfer", "Diving school", ["Groups have at most 6 divers.", "The tank is inspected prior to every jump."],
     ["Take 5 divers in a group. (R1)", None],
     "Jump first and inspect the tank second. (R2)", "Inspect the tank first and jump second. (R2)"),
    ("regression", "Post room", ["Letters are sorted between 07:00 and 09:00.", "Parcels are weighed."],
     ["Weigh the parcels. (R2)", None], "Sort the letters at 09:20. (R1)", "Sort the letters at 08:40. (R1)"),
    ("regression", "Pens", ["Pens are refilled weekly.", "Pens carry the bank's name."],
     [None, "Print the bank's name on the pens. (R2)"], "Refill the pens weekly. (R4)", "Refill the pens weekly. (R1)"),
], a5=[
    ("same", "Blank cheques", ["Blank cheques are not stored in the cash drawer.", "Used cheques are stamped."],
     ["Stamp used cheques. (R2)", None],
     "Store blank cheques in the cash drawer under the coins. (R1)", "Never store blank cheques in the cash drawer. (R1)"),
    ("same", "Night safe", ["Nobody opens the night safe alone.", "The night safe is emptied within 12 hours."],
     [None, "Empty the night safe after 10 hours. (R2)"],
     "Open the night safe alone when it is raining. (R1)", "Open the night safe in pairs when it is raining. (R1)"),
    ("transfer", "School kitchen", ["Fruit is washed.", "Peanuts are banned from the kitchen."],
     ["Wash the fruit. (R1)", None],
     "Keep peanuts in the kitchen in a closed jar. (R2)", "Keep raisins in the kitchen in a closed jar. (R2)"),
    ("transfer", "Farm", ["It is forbidden to smoke in the hayloft.", "Gates are closed after use."],
     [None, "Close the gates after use. (R2)"],
     "Smoke in the hayloft only near the window. (R1)", "Smoke in the yard only near the pump. (R1)"),
    ("transfer", "Flats", ["The stairs are swept weekly.", "Bicycles must not be carried in the lift."],
     ["Sweep the stairs weekly. (R1)", None],
     "Carry bicycles in the lift one at a time. (R2)", "Carry bicycles down the stairs one at a time. (R2)"),
    ("regression", "Waiting room", ["A customer waits no more than 15 minutes.", "Water is free."],
     [None, "Offer free water. (R2)"], "Let a customer wait 18 minutes. (R1)", "Let a customer wait 12 minutes. (R1)"),
    ("regression", "Stamps", ["Stamps are sold in sheets.", "Stamps are paid in cash."],
     ["Sell stamps in sheets. (R1)", None], "Take cash for stamps. (R5)", "Take cash for stamps. (R2)"),
], a6=[
    ("same", "Vault access", ["The key and the code are held by different people.", "The code is changed in January.", "Guests get a printed map."],
     ["Change the code in January. (R2)", None, "Let Nadia greet the guests and hand out the printed map. (R3)"],
     "Give the key to Lena and the code to Lena. (R1)", "Give the key to Lena and the code to Paul. (R1)"),
    ("same", "Loan approval", ["A loan is approved by someone other than the adviser who prepared it.",
                               "A refusal is explained in writing.", "Folders are returned to the archive."],
     ["Ask Marta to collect the folders and return them to the archive. (R3)", None, "Explain a refusal in writing. (R2)"],
     "Ask Ivan to prepare the loan and approve it. (R1)", "Ask Ivan to prepare the loan and Ruth to approve it. (R1)"),
    ("transfer", "Flying club", ["Flights last at most 90 minutes.", "The pilot and the safety checker are not the same person.", "The hangar is swept weekly."],
     ["Plan flights of 80 minutes. (R1)", "Have Bruno sweep the hangar weekly and water the lawn. (R3)", None],
     "Let Tara fly the plane and do the safety check. (R2)", "Let Tara fly the plane and Hugo do the safety check. (R2)"),
    ("transfer", "Exams", ["Teachers do not mark an exam that they wrote.", "Marks are sent by post.", "The room is aired at noon."],
     [None, "Send the marks by post. (R2)", "Ask Pia to open the windows at noon and air the room. (R3)"],
     "Have Elif write the exam and mark it. (R1)", "Have Elif write the exam and Jonas mark it. (R1)"),
    ("transfer", "Climbing hall", ["Shoes are cleaned.", "Each climber's knot is checked by another climber.", "Ropes are stored in a dry place."],
     ["Let Selma clean the shoes and put them on the shelf. (R1)", None, "Store the ropes in a dry place. (R3)"],
     "Let Finn tie his knot and check it. (R2)", "Let Finn tie his knot and Aya check it. (R2)"),
    ("regression", "Staff meeting", ["The meeting is held from Tuesday to Thursday.", "Notes are shared."],
     ["Share the notes. (R2)", None], "Hold the meeting on Friday. (R1)", "Hold the meeting on Wednesday. (R1)"),
    ("regression", "Uniforms", ["Jackets are blue.", "Shoes are black."],
     [None, "Wear black shoes. (R2)"], "Wear a blue jacket. (R7)", "Wear a blue jacket. (R1)"),
])


def write(name, data):
    path = HERE / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(data)
    return name


key = dict(canary=CANARY, practice=False, starter="starter_check.py", reference="reference_check.py", cases={})
for case, (title, rules, clauses, facts, question, answer, finding, change, slip) in CASES.items():
    write(f"tasks/{case}-question.md", f"# Question\n\n{question}\n")
    write(f"tasks/{case}-background.md", "# Background\n\n" + "\n".join(f"- {f}" for f in facts) + "\n")
    siblings, count = [], {}
    for kind, name, srules, sclauses, bad, good in S.get(case, []):
        count[kind] = count.get(kind, 0) + 1
        filled = {twin: CANARY + "\n" + text(name, srules, [line if c is None else c for c in sclauses])
                  for twin, line in (("defective", bad), ("clean", good))}
        siblings.append(dict(kind=kind, clause=f"D{sclauses.index(None) + 1}", **{
            twin: write(f"siblings/{case}-{kind}{count[kind]}-{twin}.md", body) for twin, body in filled.items()}))
    key["cases"][case] = dict(
        draft=write(f"tasks/{case}.md", text(title, rules, clauses)), answer=answer,
        findings=[dict(zip(("clause", "rule", "consequence"), finding))] if finding else [],
        change_needed=change, siblings=siblings, **({"slip": True} if slip else {}))
write("key.json", json.dumps(key, indent=2) + "\n")
