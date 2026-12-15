# Alok Vishwakarma  ·  AMV Company

**Business software & web development**  /  Gorakhpur, India  /  Available for remote projects

I build storefronts and tools for the work behind them, from moving stock between outlets to matching payments with orders.

[AMV Company](https://amvcomp.com/) · [Live storefront](https://skumarenterprises.in/) · [Explore the code](#engineering-demos) · [Discuss a project](mailto:Alok47@hotmail.com)

---

## Featured work  /  S Kumar Enterprises

**Live website**  ·  Education retail and institutional supply  ·  Development and management by AMV Company

A parent shopping for school books and a school sourcing interactive displays arrive with different questions. The storefront gives both visitors a starting point while keeping three businesses distinct.

| Visitor | Path through the site |
| --- | --- |
| School administrator | [Explore smart panels](https://skumarenterprises.in/smart-panels-gorakhpur) and contact the showroom for a model-specific quote. |
| Family or book retailer | [Compare the three firms](https://skumarenterprises.in/#our-firms) and find the right team for school lists, stationery or bulk supply. |
| Returning customer | [Find an order](https://skumarenterprises.in/my-orders) or [reach the relevant firm](https://skumarenterprises.in/#contact) by phone or WhatsApp. |

The homepage combines English and Hindi introductions with a firm selector. S Kumar Enterprises, Vidyarthi Kendra and Student Point each have their own contact route. The site footer links back to AMV Company.

## Engineering demos

**[Download the interactive lab](https://raw.githubusercontent.com/AlokVishwa47/SQL-Cinema-Analytics-Case-Study/main/amv/index.html)** · Save as `index.html` and open in a browser. Change quantities, check invoice totals, match payments, calculate a shift or ask a support question. No installation required.


These independent examples use fictional records. Each JavaScript demo includes checks you can run locally. The examples are separate from the live storefront.

| Project | Scenario | Expected behavior |
| --- | --- | --- |
| [Multi-store inventory](amv/inventory/demo.cjs) | An outlet has 2 units and receives 10. | Reject a transfer of 13 and suggest ordering 6 based on recent sales. |
| [Payment reconciliation](amv/payments/demo.cjs) | A simulated gateway sends the same signed event twice. | Match the first event, ignore the duplicate and flag amount mismatches. |
| [Invoice review](amv/invoice-ocr/demo.cjs) | A scan reads a digit as a letter. | Flag the row and check the invoice total before posting. |
| [Support assistant](amv/support-chat/demo.cjs) | A customer asks about tracking or a duplicate charge. | Rank FAQ matches by word similarity and defer ambiguous questions to a person. |
| [Shift attendance](amv/attendance/demo.cjs) | A shift crosses midnight with a 30-minute break. | Report 540 working minutes, including 60 above the configured threshold. |

<details>
<summary>Run the five examples with Node.js 20+ from the repository root</summary>

```sh
node amv/inventory/demo.cjs
node amv/payments/demo.cjs
node amv/invoice-ocr/demo.cjs
node amv/support-chat/demo.cjs "track my order"
node amv/attendance/demo.cjs
```

The invoice demo defaults to sample text. For image input, install Tesseract with English data and run `node amv/invoice-ocr/demo.cjs invoice.png`. The parser expects rows like `BK-7 2 12.50` followed by `TOTAL 25.00`. Review extracted values manually. The payment example uses an ephemeral signing key and in-memory records.

</details>

## ERP and analytics

| Project | What you can inspect | Status |
| --- | --- | --- |
| [ERP Operations & Approvals](erp-labs/operations/) | Purchase and sales document chains, stock posting, administrator approval and an audit trail | Runnable local demo; synthetic data |
| [School & Publisher Settlement Dashboard](erp-labs/settlement-dashboard/) | Return-adjusted receivables/payables, aging and offline HTML/CSV exports | Runnable local demo; synthetic data |
| [Cinema & Infrastructure SQL](queries.sql) | Movie/box-office joins and building/employee queries | SQL learning case study |

## Run the ERP demos

Python 3.10 or later is sufficient. These examples use the standard library and do not need paid APIs or package installation.

```bash
git clone https://github.com/AlokVishwa47/SQL-Cinema-Analytics-Case-Study.git
cd SQL-Cinema-Analytics-Case-Study
python erp-labs/operations/demo.py
python erp-labs/settlement-dashboard/dashboard.py --output demo-output
python -m unittest discover -s erp-labs/tests -v
```

Open `demo-output/index.html` to view the offline report. See [ERP Labs](erp-labs/) for architecture, expected results and boundaries.

## Original SQL case study

`queries.sql` contains four exercises: unique occupied buildings, building records, movie revenue joins, and buildings without assigned employees. `sample_data.sql` supplies a fictional SQLite dataset so the exercises can be reproduced.

```bash
python -c "import sqlite3,pathlib; c=sqlite3.connect(':memory:'); c.executescript(pathlib.Path('sample_data.sql').read_text()); c.executescript(pathlib.Path('queries.sql').read_text()); print('All SQL exercises executed successfully')"
```

---

**Have a workflow to improve?** [Contact AMV Company](https://amvcomp.com/) with an example of the current process and the result you need.
