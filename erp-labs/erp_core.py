"""AMV ERP Labs: a small, auditable SQLite workflow demonstration.

Amounts are integer paise. All parties and users in seed_demo are fictional.
This local demo is not an authenticated service or a production accounting app.
"""
from datetime import date
import sqlite3

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY, role TEXT NOT NULL CHECK(role IN ('operator','admin'))
);
CREATE TABLE IF NOT EXISTS parties (
  id TEXT PRIMARY KEY, name TEXT NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN ('school','publisher'))
);
CREATE TABLE IF NOT EXISTS items (
  id TEXT PRIMARY KEY, name TEXT NOT NULL, school TEXT NOT NULL,
  class_name TEXT NOT NULL, publisher TEXT NOT NULL, unit TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS documents (
  id TEXT PRIMARY KEY, kind TEXT NOT NULL,
  party_id TEXT NOT NULL REFERENCES parties(id),
  item_id TEXT NOT NULL REFERENCES items(id),
  qty INTEGER NOT NULL CHECK(qty > 0),
  rate_paise INTEGER NOT NULL CHECK(rate_paise >= 0),
  amount_paise INTEGER NOT NULL CHECK(amount_paise >= 0),
  source_id TEXT REFERENCES documents(id),
  state TEXT NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','approved')),
  created_by TEXT NOT NULL REFERENCES users(id),
  issued_on TEXT NOT NULL, due_on TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS payments (
  reference TEXT PRIMARY KEY, bill_id TEXT NOT NULL REFERENCES documents(id),
  amount_paise INTEGER NOT NULL CHECK(amount_paise > 0),
  recorded_by TEXT NOT NULL REFERENCES users(id)
);
CREATE TABLE IF NOT EXISTS audit (
  id INTEGER PRIMARY KEY, actor TEXT NOT NULL REFERENCES users(id),
  action TEXT NOT NULL, document_id TEXT NOT NULL REFERENCES documents(id),
  occurred_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""
SOURCE_KIND = {
    "goods_receipt": "purchase_order", "publisher_bill": "goods_receipt",
    "purchase_return": "publisher_bill", "delivery_note": "sales_order",
    "sales_bill": "delivery_note", "school_return": "sales_bill",
}
SIDE = {k: "publisher" for k in
        ("purchase_order", "goods_receipt", "publisher_bill", "purchase_return")}
SIDE.update({k: "school" for k in
             ("sales_order", "delivery_note", "sales_bill", "school_return")})
STOCK_SIGN = {"goods_receipt": 1, "delivery_note": -1,
              "purchase_return": -1, "school_return": 1}
BILLS = ("sales_bill", "publisher_bill")
RETURNS = ("school_return", "purchase_return")


class ERP:
    def __init__(self, database=":memory:"):
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def _actor(self, actor, admin=False):
        row = self.db.execute("SELECT role FROM users WHERE id=?", (actor,)).fetchone()
        if not row or (admin and row["role"] != "admin"):
            raise PermissionError("An administrator is required." if admin else "Unknown demo user.")

    def get(self, document_id):
        row = self.db.execute("SELECT * FROM documents WHERE id=?", (document_id,)).fetchone()
        if not row:
            raise ValueError("Unknown document.")
        return row

    def stock(self, item_id):
        return self.db.execute("""SELECT COALESCE(SUM(CASE kind
          WHEN 'goods_receipt' THEN qty WHEN 'school_return' THEN qty
          WHEN 'delivery_note' THEN -qty WHEN 'purchase_return' THEN -qty ELSE 0 END),0)
          FROM documents WHERE item_id=? AND state='approved'""", (item_id,)).fetchone()[0]

    def submit(self, actor, document_id, kind, party_id, item_id, qty,
               rate_paise=0, source_id=None, issued_on="2026-01-01", due_on="2026-01-31"):
        self._actor(actor)
        if kind not in SIDE or type(qty) is not int or qty <= 0:
            raise ValueError("Use a supported kind and a positive integer quantity.")
        if type(rate_paise) is not int or rate_paise < 0:
            raise ValueError("Rate must be a non-negative integer in paise.")
        if date.fromisoformat(due_on) < date.fromisoformat(issued_on):
            raise ValueError("Due date cannot precede issue date.")
        party = self.db.execute("SELECT kind FROM parties WHERE id=?", (party_id,)).fetchone()
        if not party or party["kind"] != SIDE[kind]:
            raise ValueError("Party type does not match the workflow.")
        source = self.get(source_id) if source_id else None
        if kind in SOURCE_KIND:
            if not source or source["state"] != "approved" or source["kind"] != SOURCE_KIND[kind]:
                raise ValueError("An approved source document from the previous stage is required.")
            if source["party_id"] != party_id or source["item_id"] != item_id:
                raise ValueError("Party and item must match the source document.")
            rate_paise = source["rate_paise"]
        elif source_id:
            raise ValueError("Orders must not reference another document.")
        with self.db:
            self.db.execute("""INSERT INTO documents
              (id,kind,party_id,item_id,qty,rate_paise,amount_paise,source_id,created_by,issued_on,due_on)
              VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
              (document_id,kind,party_id,item_id,qty,rate_paise,qty*rate_paise,source_id,actor,issued_on,due_on))
            self.db.execute("INSERT INTO audit(actor,action,document_id) VALUES (?,?,?)",
                            (actor, "submitted", document_id))

    def approve(self, actor, document_id):
        self._actor(actor, admin=True)
        # One transaction protects stock and source-quantity checks from a competing approval.
        self.db.execute("BEGIN IMMEDIATE")
        try:
            doc = self.get(document_id)
            if doc["state"] == "approved":
                raise ValueError("Document is already approved; stock was not posted twice.")
            if doc["source_id"]:
                source = self.get(doc["source_id"])
                consumed = self.db.execute("""SELECT COALESCE(SUM(qty),0) FROM documents
                  WHERE source_id=? AND kind=? AND state='approved'""",
                  (doc["source_id"],doc["kind"])).fetchone()[0]
                if consumed + doc["qty"] > source["qty"]:
                    raise ValueError("Cumulative quantity exceeds the source document.")
                if doc["kind"] in BILLS and (consumed or doc["qty"] != source["qty"]):
                    raise ValueError("Each receipt or delivery has one bill for its full quantity.")
            effect = STOCK_SIGN.get(doc["kind"], 0) * doc["qty"]
            if self.stock(doc["item_id"]) + effect < 0:
                raise ValueError("Insufficient stock; approval would produce negative inventory.")
            self.db.execute("UPDATE documents SET state='approved' WHERE id=?", (document_id,))
            self.db.execute("INSERT INTO audit(actor,action,document_id) VALUES (?,?,?)",
                            (actor, "approved", document_id))
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def balance(self, bill_id):
        bill = self.get(bill_id)
        if bill["kind"] not in BILLS or bill["state"] != "approved":
            raise ValueError("Balance requires an approved bill.")
        credits = self.db.execute("""SELECT COALESCE(SUM(amount_paise),0) FROM documents
          WHERE source_id=? AND kind IN ('school_return','purchase_return') AND state='approved'""",
          (bill_id,)).fetchone()[0]
        paid = self.db.execute("SELECT COALESCE(SUM(amount_paise),0) FROM payments WHERE bill_id=?",
                               (bill_id,)).fetchone()[0]
        return {"gross_paise":bill["amount_paise"], "returns_paise":credits,
                "net_paise":bill["amount_paise"]-credits, "paid_paise":paid,
                "due_paise":bill["amount_paise"]-credits-paid}

    def record_payment(self, actor, reference, bill_id, amount_paise):
        self._actor(actor, admin=True)
        if type(amount_paise) is not int or amount_paise <= 0:
            raise ValueError("Payment must be a positive integer in paise.")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if amount_paise > self.balance(bill_id)["due_paise"]:
                raise ValueError("Payment exceeds the remaining bill balance.")
            self.db.execute("INSERT INTO payments VALUES (?,?,?,?)",
                            (reference,bill_id,amount_paise,actor))
            self.db.execute("INSERT INTO audit(actor,action,document_id) VALUES (?,?,?)",
                            (actor,"payment_recorded",bill_id))
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise


def seed_demo(erp):
    """Seed once into an empty demo database. No actual client records are used."""
    with erp.db:
        erp.db.executemany("INSERT INTO users VALUES (?,?)",
                          [("admin-demo","admin"),("operator-demo","operator")])
        erp.db.executemany("INSERT INTO parties VALUES (?,?,?)",
                          [("PUB-01","Demo Learning Publisher","publisher"),
                           ("SCH-01","Demo School A","school")])
        erp.db.execute("INSERT INTO items VALUES (?,?,?,?,?,?)",
                       ("ITEM-01","Demo School A Class 6 Computer Book","Demo School A","6","Demo Learning Publisher","copy"))
    for doc_id,kind,party,qty,rate,source in [
        ("PO-001","purchase_order","PUB-01",100,20000,None),
        ("GR-001","goods_receipt","PUB-01",100,0,"PO-001"),
        ("PB-001","publisher_bill","PUB-01",100,0,"GR-001"),
        ("SO-001","sales_order","SCH-01",30,30000,None),
        ("DN-001","delivery_note","SCH-01",30,0,"SO-001"),
        ("SB-001","sales_bill","SCH-01",30,0,"DN-001"),
        ("SR-001","school_return","SCH-01",5,0,"SB-001"),
        ("PR-001","purchase_return","PUB-01",10,0,"PB-001"),
    ]:
        erp.submit("operator-demo",doc_id,kind,party,"ITEM-01",qty,rate,source)
        erp.approve("admin-demo",doc_id)
    erp.record_payment("admin-demo","DEMO-SCHOOL-PAY-001","SB-001",400000)
    erp.record_payment("admin-demo","DEMO-PUBLISHER-PAY-001","PB-001",1000000)
    return erp
