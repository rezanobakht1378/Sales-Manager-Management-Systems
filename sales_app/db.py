import sqlite3
from contextlib import contextmanager
from .config import DB_PATH
from .security import hash_password, verify_password
from .config import INITIAL_ADMIN_USERNAME, INITIAL_ADMIN_PASSWORD

@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL, password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS units(
            id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS employees(
            id INTEGER PRIMARY KEY, name TEXT NOT NULL,
            unit_id INTEGER NOT NULL REFERENCES units(id),
            active INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id),
            order_date TEXT NOT NULL, price INTEGER NOT NULL CHECK(price >= 0),
            target INTEGER NOT NULL, image_path TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_orders_date ON orders(order_date);
        CREATE INDEX IF NOT EXISTS idx_orders_employee ON orders(employee_id);
        """)
        if not c.execute("SELECT 1 FROM users LIMIT 1").fetchone():
            salt, pw_hash = hash_password(INITIAL_ADMIN_PASSWORD)
            c.execute("INSERT INTO users(username,salt,password_hash) VALUES(?,?,?)",
                      (INITIAL_ADMIN_USERNAME, salt, pw_hash))

def login(username, password):
    with connect() as c:
        row = c.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    return bool(row and verify_password(password, row["salt"], row["password_hash"]))

def change_password(username, password):
    salt, pw_hash = hash_password(password)
    with connect() as c:
        c.execute("UPDATE users SET salt=?,password_hash=? WHERE username=?",
                  (salt, pw_hash, username))

def add_unit(name):
    with connect() as c: c.execute("INSERT INTO units(name) VALUES(?)", (name.strip(),))
def units():
    with connect() as c: return c.execute("SELECT * FROM units ORDER BY name").fetchall()
def delete_unit(uid):
    with connect() as c: c.execute("DELETE FROM units WHERE id=?", (uid,))
def add_employee(name, unit_id):
    with connect() as c: c.execute("INSERT INTO employees(name,unit_id) VALUES(?,?)", (name.strip(), unit_id))
def employees(active_only=False):
    sql = """SELECT e.*,u.name unit_name FROM employees e JOIN units u ON u.id=e.unit_id"""
    if active_only: sql += " WHERE e.active=1"
    sql += " ORDER BY e.name"
    with connect() as c: return c.execute(sql).fetchall()
def set_employee_active(eid, active):
    with connect() as c: c.execute("UPDATE employees SET active=? WHERE id=?", (int(active),eid))
def add_order(employee_id, order_date, price, target, image_path=None):
    with connect() as c:
        cur = c.execute("INSERT INTO orders(employee_id,order_date,price,target,image_path) VALUES(?,?,?,?,?)",
                        (employee_id,order_date,price,target,image_path))
        return cur.lastrowid
def set_order_image(order_id, path):
    with connect() as c: c.execute("UPDATE orders SET image_path=? WHERE id=?", (path,order_id))
def orders(start=None, end=None, employee_id=None):
    sql = """SELECT o.*,e.name employee_name,u.name unit_name
             FROM orders o JOIN employees e ON e.id=o.employee_id
             JOIN units u ON u.id=e.unit_id WHERE 1=1"""
    args=[]
    if start: sql += " AND o.order_date>=?"; args.append(start)
    if end: sql += " AND o.order_date<=?"; args.append(end)
    if employee_id: sql += " AND o.employee_id=?"; args.append(employee_id)
    sql += " ORDER BY o.order_date DESC,o.id DESC"
    with connect() as c: return c.execute(sql,args).fetchall()
def delete_order(oid):
    with connect() as c: c.execute("DELETE FROM orders WHERE id=?", (oid,))
