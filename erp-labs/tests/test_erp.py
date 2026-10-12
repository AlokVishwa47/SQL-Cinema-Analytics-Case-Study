import sys
import sqlite3
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "settlement-dashboard"))
from erp_core import ERP, seed_demo
from dashboard import report_rows, money


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.erp = seed_demo(ERP())

    def tearDown(self):
        self.erp.close()

    def test_full_lifecycle(self):
        self.assertEqual(self.erp.stock("ITEM-01"),65)
        self.assertEqual(self.erp.balance("SB-001")["due_paise"],350000)
        self.assertEqual(self.erp.balance("PB-001")["due_paise"],800000)
        self.assertEqual(self.erp.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0],18)

    def test_operator_cannot_approve_or_pay(self):
        with self.assertRaises(PermissionError):
            self.erp.approve("operator-demo","PO-001")
        with self.assertRaises(PermissionError):
            self.erp.record_payment("operator-demo","X","SB-001",100)

    def test_pending_and_duplicate_approval_do_not_change_stock(self):
        self.erp.submit("operator-demo","SR-002","school_return","SCH-01","ITEM-01",2,source_id="SB-001")
        self.assertEqual(self.erp.stock("ITEM-01"),65)
        with self.assertRaises(ValueError):
            self.erp.approve("admin-demo","DN-001")
        self.assertEqual(self.erp.stock("ITEM-01"),65)

    def test_competing_returns_rechecked_on_approval(self):
        for doc in ("SR-002","SR-003"):
            self.erp.submit("operator-demo",doc,"school_return","SCH-01","ITEM-01",20,source_id="SB-001")
        self.erp.approve("admin-demo","SR-002")
        with self.assertRaises(ValueError):
            self.erp.approve("admin-demo","SR-003")
        self.assertEqual(self.erp.get("SR-003")["state"],"pending")
        self.assertEqual(self.erp.stock("ITEM-01"),85)

    def test_negative_stock_blocked_transactionally(self):
        self.erp.submit("operator-demo","SO-002","sales_order","SCH-01","ITEM-01",70,30000)
        self.erp.approve("admin-demo","SO-002")
        self.erp.submit("operator-demo","DN-002","delivery_note","SCH-01","ITEM-01",70,source_id="SO-002")
        before = self.erp.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0]
        with self.assertRaises(ValueError):
            self.erp.approve("admin-demo","DN-002")
        self.assertEqual(self.erp.stock("ITEM-01"),65)
        self.assertEqual(self.erp.db.execute("SELECT COUNT(*) FROM audit").fetchone()[0],before)

    def test_approved_source_required(self):
        self.erp.submit("operator-demo","SO-002","sales_order","SCH-01","ITEM-01",2,30000)
        with self.assertRaises(ValueError):
            self.erp.submit("operator-demo","DN-002","delivery_note","SCH-01","ITEM-01",2,source_id="SO-002")

    def test_duplicate_bill_blocked(self):
        self.erp.submit("operator-demo","SB-002","sales_bill","SCH-01","ITEM-01",30,source_id="DN-001")
        with self.assertRaises(ValueError):
            self.erp.approve("admin-demo","SB-002")

    def test_payment_limits_and_duplicate_references(self):
        with self.assertRaises(ValueError):
            self.erp.record_payment("admin-demo","OVERPAY","SB-001",350001)
        with self.assertRaises(sqlite3.IntegrityError):
            self.erp.record_payment("admin-demo","DEMO-SCHOOL-PAY-001","SB-001",100)
        self.assertEqual(self.erp.balance("SB-001")["due_paise"],350000)

    def test_credit_after_payment_is_explicit(self):
        self.erp.record_payment("admin-demo","FINAL","SB-001",350000)
        self.erp.submit("operator-demo","SR-002","school_return","SCH-01","ITEM-01",1,source_id="SB-001")
        self.erp.approve("admin-demo","SR-002")
        self.assertEqual(self.erp.balance("SB-001")["due_paise"],-30000)
        row = next(r for r in report_rows(self.erp,"2026-02-10") if r["bill"] == "SB-001")
        self.assertEqual(row["overdue_days"],0)

    def test_aging_money_and_date_validation(self):
        rows = report_rows(self.erp,"2026-02-10")
        self.assertEqual(rows[0]["overdue_days"],10)
        self.assertEqual(money(-12345),"-123.45")
        with self.assertRaises(ValueError):
            self.erp.submit("operator-demo","BAD","sales_order","SCH-01","ITEM-01",1,30000,
                            issued_on="2026-02-01",due_on="2026-01-01")


if __name__ == "__main__":
    unittest.main()
