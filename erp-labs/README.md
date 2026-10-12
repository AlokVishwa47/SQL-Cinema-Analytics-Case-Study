# AMV ERP Labs

Two focused, inspectable ERP demonstrations for prospective clients and developers. Both use a shared Python/SQLite workflow core and fictional school-book records.

| Demo | Entry point | Output |
| --- | --- | --- |
| [Operations & approvals](operations/) | `python erp-labs/operations/demo.py` | Approved document chain, stock, balances and audit count |
| [Settlement dashboard](settlement-dashboard/) | `python erp-labs/settlement-dashboard/dashboard.py --output demo-output` | Offline responsive HTML and CSV |

## Workflow represented

```mermaid
flowchart TD
  PO[Purchase order] --> GR[Goods receipt]
  GR --> PB[Publisher bill]
  PB --> PR[Purchase return]
  PB --> PP[Publisher payment]
  SO[Sales order] --> DN[Delivery note]
  DN --> SB[Sales bill]
  SB --> SR[School return]
  SB --> SP[School payment]
```

Every document starts pending. A demo administrator must approve it before stock or bill balances change. A bill does not post inventory a second time. Approved returns reduce the original bill balance; the original bill stays intact for traceability. Final purchase/sales amounts are calculated as bill amount minus approved returns; a new final invoice is not issued in this demo.

## Verified fixture

| Metric | Calculation | Expected result |
| --- | --- | --- |
| Closing inventory | 100 received − 30 delivered + 5 returned by school − 10 returned to publisher | 65 copies |
| School receivable | INR 9,000 bill − INR 1,500 return − INR 4,000 payment | INR 3,500 |
| Publisher payable | INR 20,000 bill − INR 2,000 return − INR 10,000 payment | INR 8,000 |
| Audit events | 8 submissions + 8 approvals + 2 payments | 18 events |

Dates and parties are synthetic. Monetary values use integer paise; there is no floating-point arithmetic in the ledger.

## Architecture and checks

`erp_core.py` contains the schema, workflow validation, approval transactions, inventory query, bill balances and payment recording. Approval and payment checks run inside SQLite write transactions. The tests cover negative stock, double approval, excessive cumulative returns, invalid source stages, duplicate bills/payments, permissions and credits after payment.

```bash
python -m unittest discover -s erp-labs/tests -v
```

## Demo boundaries

- One item line per document; whole-number quantities, one aggregate stock pool and fixed unit rates. No discounts, tax, freight, batch valuation or multi-store allocation.
- User roles demonstrate business permissions only. They are not login authentication: a person with local database access can modify users and records. There is no public API, credential system or secure multi-user deployment.
- An approved return is treated as received/accepted stock. Damaged-stock inspection and separate return acceptance are future work.
- Payments have unique references but are not bank or gateway verified. The demo is not a tax invoice, statutory ledger or bank reconciliation system.
- A return after payment can produce a negative balance; the report displays that credit. Refund settlement and applying credits to another bill are future work.
- Data is in memory for the default runners. `ERP(database_path)` can persist the core, but the demo seeder expects an empty database. There is no migration or backup service.
- OCR, production AI, school/publisher integrations, bulk import and full user management are proposed extensions. No API keys or actual client data are included.

## Implementation roadmap for a client version

Agree the document lifecycle and permission matrix, add multi-line documents and stock locations, implement authentication and backups, then validate tax/invoice requirements and any OCR/payment integration against the agreed business process.

Developed & Managed by Alok Vishwakarma · AMV Company
