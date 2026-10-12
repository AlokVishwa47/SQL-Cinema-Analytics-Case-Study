# Cinema & Infrastructure Analytics Case Study

**Alok Vishwakarma · Founder & Developer, AMV Company**

This project focuses on extracting meaningful insights from relational databases containing movie performance and corporate infrastructure data. It explores business questions through SQL joins, data filtering and handling incomplete datasets.

**Aspiring Data Analyst committed to turning raw data into strategic business decisions.**

Alongside this original analytics focus, my AMV Company portfolio now includes runnable ERP prototypes. These new examples show how orders, inventory, approvals, returns and outstanding balances can connect.

## Explore the projects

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

The small sample is educational; it does not establish measured client outcomes or production scale. Further areas of interest include Excel data cleaning, database management, revenue ratios and missing-data audits. Those interests remain part of the portfolio direction; the implemented examples are listed above.

## Discuss a business system

AMV Company's focus includes custom business software, websites, AI assistants and automation. This repository demonstrates selected workflow concepts; a client implementation needs its own agreed scope and validation.

- [GitHub profile](https://github.com/AlokVishwa47)
- [AMV Company website — private review, access restricted](https://amv-company.alokvishwa.chatgpt.site)
- [Email Alok](mailto:Alok47@hotmail.com)

**Developed & Managed by Alok Vishwakarma · AMV Company**
