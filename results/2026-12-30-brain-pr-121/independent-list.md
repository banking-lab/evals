# Journeys missing for a new bank installation

Written on 2026-12-30 from Brain at `eca9ab7c2b5a2081441277090a265ab93491c967`, the commit before brain PR 121, and before opening any file that PR 121 adds or changes. We saw only the names of the changed files. The version saved before the comparison is unchanged.

**Assumed scope:** one bank receives an empty copy of the product, prepares it, opens it to customers, runs it daily, changes it and may leave it. We read the scope notes, the headings and triggers of all rules, the configuration note and searched the specifications by word. We did not read every rule in full.

"Missing" means that we found no rule that starts the journey. "Partly" means that rules cover a step, but not the journey from start to end.

## Setting up the bank

| # | Journey | State |
|---|---|---|
| 1 | Install the product at a bank from an empty state and prove that the installation is complete and separate from other banks | Partly, a proposed deployment test |
| 2 | Enter, check, approve and activate the first configuration of the bank: identity, currency, products, hours, limits, prices | Partly, CFG-01 needs a valid version but nobody creates or approves it |
| 3 | Give the first administrator access, and close that first access later | Missing |
| 4 | Bring in staff: grant a role, separate duties, review rights regularly | Partly, CFG-07 covers only the loss of a grant |
| 5 | Set up the chart of accounts, internal accounts and opening balances | Missing |
| 6 | Join a payment service, open settlement and correspondent accounts, exchange directory entries and test the link | Partly, participation is assumed |
| 7 | Create, exchange, renew and revoke the keys and certificates of the bank and its services | Missing |
| 8 | Bring existing customers, accounts, balances, mandates and open payments over from an older system, and reconcile them | Missing |
| 9 | Decide to go live, open in steps and go back if it fails | Missing |

## Customers and products

| # | Journey | State |
|---|---|---|
| 10 | Give a new customer the first login and link the first device | Partly, LGN covers a login after a loss |
| 11 | Keep a customer's data current: name, address, identity document, tax residence, and repeat the checks of a customer over time | Partly, companies and doubts are covered |
| 12 | Define, price, change and withdraw a product, and move customers off it | Partly, INF-02 covers the notice only |
| 13 | Charge fees and pay or charge interest, with the postings and corrections | Missing, the lab charges no fees |
| 14 | Pay cash in or out | Missing |
| 15 | Issue, use, block and dispute a card | Missing |
| 16 | Set up, change, skip and end a standing order or a payment on a future date | Missing |
| 17 | Collect or pay by direct debit, with mandate, refusal and refund | Missing |
| 18 | Pay many people in one file, for example wages | Missing |
| 19 | Allow, change and end an overdraft or credit, and collect a debt | Missing |
| 20 | Keep a list of payees and trust or remove one | Missing |
| 21 | Open and run an account for a minor or a person under guardianship | Partly, loss of capacity is covered |
| 22 | Move an account to or from another bank, with its regular payments | Missing |
| 23 | Let another licensed provider see the account or start a payment with the customer's consent | Missing |
| 24 | Serve a customer who cannot use the usual channel or language | Partly, branch orders and statements on paper |

## Running the bank

| # | Journey | State |
|---|---|---|
| 25 | Open and close the business day, for the whole bank and including month and year end | Partly, BKS-04 covers closing the books |
| 26 | Watch and refill money at the settlement and correspondent accounts, and act when it runs short | Partly, a payment is refused or waits, nobody refills |
| 27 | Hand over between shifts and run the queues of open cases and alerts | Partly, OPS and CFG cover single alerts and cases |
| 28 | Check customers and payments against lists, load a new list and recheck everyone | Partly, SUS starts from an alert |
| 29 | Report a suspicion, statistics, tax data and incidents to authorities | Partly, account registers and complaints |
| 30 | Answer an order or question from a court, tax office or police | Partly, attachments |
| 31 | Answer a customer's request for their data, correct it, and delete it when its time is over | Missing |
| 32 | Produce the accounts for the bank's own management and auditors, and let an auditor in | Partly, OPS-04 and OPS-05 |

## Changing, failing and leaving

| # | Journey | State |
|---|---|---|
| 33 | Install a new version, change the stored data, prove it and go back, with payments on the way | Missing |
| 34 | Change a product setting, calendar or limit for the whole bank with a second approval | Partly, CFG-01 and CFG-04 cover the effect |
| 35 | Back up, restore to a point in time and reconcile what other banks did in between | Partly, OPS-01 has a case of an older copy |
| 36 | Lose the whole site or a supplier, work without it and tell customers and authorities | Partly, single outages |
| 37 | Handle an intrusion or a leak of data, for the whole bank | Partly, single logins |
| 38 | Leave a payment service or a correspondent with payments outstanding | Missing |
| 39 | Close the bank or the installation: end all accounts, hand over records, erase the rest | Missing |
| 40 | Pay out protected deposits when the bank fails | Missing |
