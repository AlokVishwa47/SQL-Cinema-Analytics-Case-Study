# ERP Operations & Approval Workflow

A runnable local prototype of a school-book purchase and sales process, prepared for AMV Company's technical portfolio. It uses Python and SQLite, with no external dependencies.

## Business problem

Separate order, delivery, return and payment records can make stock and balances difficult to trace. This example connects those stages through source documents and administrator approval.

## Run

From the repository root:

```bash
python erp-labs/operations/demo.py
```

The script seeds fictional records, approves the purchase/sales chains, records returns and payments, then prints inventory and outstanding bill amounts. Expected results: **65 copies in stock, INR 3,500 school receivable, INR 8,000 publisher payable**.

## Inspect the implementation

- [Shared workflow core](../erp_core.py): typed document stages, source references, role checks and audit events.
- [Verification tests](../tests/test_erp.py): negative stock, excessive returns, double approval and payment guards.
- [Architecture and scope](../README.md): supported lifecycle and demo limitations.

Pending documents do not affect stock. Only receipt/delivery/return stages post stock; issuing a bill does not post stock again. Only approved bill records and their approved returns enter the financial balance.

**Status: local demonstration.** Authentication, multi-line invoices, tax, multi-store stock and OCR are not implemented. This is not a deployed client ERP or evidence of production scale.
