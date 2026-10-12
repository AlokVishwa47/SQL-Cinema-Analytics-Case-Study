"""Run from any working directory: python erp-labs/operations/demo.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from erp_core import ERP, seed_demo

if __name__ == "__main__":
    erp = seed_demo(ERP())
    print("AMV Company | ERP Operations Demo | Fictional sample data")
    for row in erp.db.execute("SELECT id,kind,qty,state FROM documents ORDER BY rowid"):
        print(f"{row['id']:8} {row['kind']:16} {row['qty']:3} {row['state']}")
    print(f"Closing inventory: {erp.stock('ITEM-01')} copies")
    for bill in ("SB-001", "PB-001"):
        print(f"{bill} balance: INR {erp.balance(bill)['due_paise']/100:.2f}")
    print("Audit events:", erp.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0])
    erp.close()
