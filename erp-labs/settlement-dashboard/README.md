# School Receivable & Publisher Payable Dashboard

A second AMV Company portfolio project: a readable, offline HTML report generated from the ERP Labs approved ledger. It shows what a school owes and what is owed to a publisher after approved returns and payments.

## Run

From the repository root:

```bash
python erp-labs/settlement-dashboard/dashboard.py --output demo-output --as-of 2026-02-10
```

Open `demo-output/index.html` in any browser. The CSV is written alongside it. No server, login, database upload or paid API is required.

## Included

- Bill-level gross amounts, approved returns, payments and outstanding balances.
- Separate positive totals for school receivables and publisher payables.
- Overdue days based on the requested aging date.
- Responsive layout with a scrollable table and escaped HTML text.
- Downloadable CSV with amounts stored as integer paise.
- Explicit display of negative due amounts as credits/refunds to resolve.

The sample yields INR 3,500 receivable and INR 8,000 payable. Both unpaid sample bills are 10 days overdue on 10 February 2026.

`--as-of` changes the aging calculation only: this is the **current ledger balance**, not a historical balance as of that date. These amounts are fictional and do not represent AMV or client finances. Data is shared with the [operations demo](../operations/) through [erp_core.py](../erp_core.py).

**Status: local reporting demonstration.** Live bank reconciliation, payment processing, accounting compliance and refund settlement are not implemented.
