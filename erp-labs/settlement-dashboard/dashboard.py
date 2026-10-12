"""Generate an offline HTML and CSV report using the shared ERP demo ledger."""
import argparse
import csv
import html
import sys
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from erp_core import ERP, seed_demo


def money(paise):
    sign = "-" if paise < 0 else ""
    absolute = abs(paise)
    return f"{sign}{absolute//100:,}.{absolute%100:02d}"


def report_rows(erp, as_of):
    today = date.fromisoformat(as_of)
    rows = []
    for bill in erp.db.execute("""SELECT d.*,p.name FROM documents d
      JOIN parties p ON p.id=d.party_id WHERE d.kind IN ('sales_bill','publisher_bill')
      AND d.state='approved' ORDER BY p.name,d.id"""):
        amounts = erp.balance(bill["id"])
        rows.append({"party":bill["name"],"bill":bill["id"],
                     "direction":"Receivable" if bill["kind"] == "sales_bill" else "Payable",
                     "due_on":bill["due_on"], **amounts,
                     "overdue_days":max(0,(today-date.fromisoformat(bill["due_on"])).days)
                     if amounts["due_paise"] > 0 else 0})
    return rows


def export_report(rows, output, as_of):
    output.mkdir(parents=True, exist_ok=True)
    columns = ["party","bill","direction","due_on","gross_paise","returns_paise",
               "net_paise","paid_paise","due_paise","overdue_days"]
    with (output / "settlement.csv").open("w",newline="",encoding="utf-8") as target:
        writer = csv.DictWriter(target,fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    totals = {side:sum(max(0,row["due_paise"]) for row in rows if row["direction"] == side)
              for side in ("Receivable","Payable")}
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(value))}</td>" for value in
                  [r["party"],r["bill"],r["direction"],r["due_on"],
                   money(r["gross_paise"]),money(r["returns_paise"]),
                   money(r["paid_paise"]),money(r["due_paise"]),r["overdue_days"]]) + "</tr>"
                  for r in rows)
    document = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AMV ERP | Settlement Demo</title><style>
body{margin:0;background:#f3f6fa;color:#172943;font:16px system-ui}main{max-width:1120px;margin:auto;padding:32px 20px}
h1{font-size:clamp(26px,5vw,44px);letter-spacing:-1px}small{color:#53627a}.cards{display:flex;gap:16px;flex-wrap:wrap}
.card{padding:22px;background:white;border:1px solid #d9e3ef;border-radius:14px;flex:1;min-width:210px}
.card strong{display:block;font-size:30px;margin-top:12px}.table{overflow-x:auto;background:white;border-radius:14px;margin:24px 0}
table{border-collapse:collapse;width:100%;white-space:nowrap}td,th{text-align:left;padding:14px;border-bottom:1px solid #e6ebf2}
th{background:#eaf0f8}p{line-height:1.6}a{color:#1957bd}@media print{body{background:white}.table{overflow:visible}}
</style><main><small>AMV COMPANY / ERP LABS / FICTIONAL DEMO</small><h1>Understand what is due.</h1>
<p>School receivables and publisher payables after approved returns and payments.</p>
<div class="cards"><div class="card">School receivable<strong>INR RECEIVABLE</strong></div>
<div class="card">Publisher payable<strong>INR PAYABLE</strong></div></div>
<p>As of AS_OF. This is a current-balance aging view, not a historical ledger snapshot.</p>
<div class="table"><table><thead><tr><th>Party</th><th>Bill</th><th>Direction</th><th>Due date</th>
<th>Gross INR</th><th>Returns INR</th><th>Paid INR</th><th>Due INR</th><th>Days overdue</th></tr></thead><tbody>ROWS</tbody></table></div>
<a href="settlement.csv" download>Download CSV (money stored in paise)</a>
<p>Negative due means a credit or refund to resolve. Totals above include positive dues only.
This offline demonstration contains synthetic records and does not send data to any server.</p>
<small>Developed &amp; Managed by Alok Vishwakarma · AMV Company</small></main></html>"""
    for token, value in {"RECEIVABLE":money(totals["Receivable"]),"PAYABLE":money(totals["Payable"]),
                         "AS_OF":html.escape(as_of),"ROWS":body}.items():
        document = document.replace(token,value)
    (output / "index.html").write_text(document,encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("demo-output"))
    parser.add_argument("--as-of",default="2026-02-10")
    args = parser.parse_args()
    erp = seed_demo(ERP())
    export_report(report_rows(erp,args.as_of),args.output,args.as_of)
    print("Open", (args.output / "index.html").resolve())
    erp.close()
