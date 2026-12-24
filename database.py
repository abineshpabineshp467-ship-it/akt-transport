import sqlite3

def get_conn():
    return sqlite3.connect("transport.db")

# ---------- TRUCKS ----------
def init_db():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS trucks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        truck_no TEXT,
        driver TEXT,
        capacity REAL)""")
    conn.commit()
    conn.close()

def add_truck(truck_no, driver, capacity):
    conn = get_conn()
    conn.execute("INSERT INTO trucks (truck_no, driver, capacity) VALUES (?, ?, ?)",
                 (truck_no, driver, capacity))
    conn.commit()
    conn.close()

def get_trucks():
    conn = get_conn()
    rows = conn.execute("SELECT id, truck_no, driver, capacity FROM trucks").fetchall()
    conn.close()
    return rows

def delete_truck(truck_id):
    conn = get_conn()
    conn.execute("DELETE FROM trucks WHERE id = ?", (truck_id,))
    conn.commit()
    conn.close()

# ---------- CUSTOMERS ----------
def init_customers():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        phone TEXT,
        address TEXT)""")
    conn.commit()
    conn.close()

def add_customer(name, phone, address):
    conn = get_conn()
    conn.execute("INSERT INTO customers (name, phone, address) VALUES (?, ?, ?)",
                 (name, phone, address))
    conn.commit()
    conn.close()

def get_customers():
    conn = get_conn()
    rows = conn.execute("SELECT id, name, phone, address FROM customers").fetchall()
    conn.close()
    return rows

def delete_customer(customer_id):
    conn = get_conn()
    conn.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
    conn.commit()
    conn.close()

# ---------- BOOKINGS ----------
def init_bookings():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer TEXT,
        truck_no TEXT,
        pickup TEXT,
        drop_loc TEXT,
        goods TEXT,
        weight REAL,
        date TEXT,
        status TEXT)""")
    conn.commit()
    conn.close()

def add_booking(customer, truck_no, pickup, drop_loc, goods, weight, date):
    conn = get_conn()
    conn.execute("""INSERT INTO bookings
        (customer, truck_no, pickup, drop_loc, goods, weight, date, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')""",
        (customer, truck_no, pickup, drop_loc, goods, weight, date))
    conn.commit()
    conn.close()

def get_bookings():
    conn = get_conn()
    rows = conn.execute("""SELECT id, customer, truck_no, pickup, drop_loc,
        goods, weight, date, status FROM bookings ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def get_free_trucks():
    conn = get_conn()
    rows = conn.execute("""SELECT id, truck_no, driver, capacity FROM trucks
        WHERE truck_no NOT IN
        (SELECT truck_no FROM bookings WHERE status != 'Completed')""").fetchall()
    conn.close()
    return rows

def update_booking_status(booking_id, status):
    conn = get_conn()
    conn.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
    conn.commit()
    conn.close()

def delete_booking(booking_id):
    conn = get_conn()
    conn.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
    conn.commit()
    conn.close()

# ---------- TRIPS ----------
def init_trips():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS trips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER,
        truck_no TEXT,
        driver TEXT,
        route TEXT,
        distance REAL,
        status TEXT)""")
    conn.commit()
    conn.close()

def get_pending_bookings():
    conn = get_conn()
    rows = conn.execute("""SELECT b.id, b.customer, b.truck_no, b.pickup,
        b.drop_loc, t.driver FROM bookings b
        LEFT JOIN trucks t ON t.truck_no = b.truck_no
        WHERE b.status = 'Pending'
        AND b.id NOT IN (SELECT booking_id FROM trips)""").fetchall()
    conn.close()
    return rows

def start_trip(booking_id, truck_no, driver, route, distance):
    conn = get_conn()
    conn.execute("""INSERT INTO trips (booking_id, truck_no, driver, route,
        distance, status) VALUES (?, ?, ?, ?, ?, 'On the Way')""",
        (booking_id, truck_no, driver, route, distance))
    conn.execute("UPDATE bookings SET status = 'On the Way' WHERE id = ?",
                 (booking_id,))
    conn.commit()
    conn.close()

def complete_trip(trip_id):
    conn = get_conn()
    row = conn.execute("SELECT booking_id FROM trips WHERE id = ?",
                       (trip_id,)).fetchone()
    if row:
        conn.execute("UPDATE trips SET status = 'Completed' WHERE id = ?",
                     (trip_id,))
        conn.execute("UPDATE bookings SET status = 'Completed' WHERE id = ?",
                     (row[0],))
    conn.commit()
    conn.close()

def get_trips():
    conn = get_conn()
    rows = conn.execute("""SELECT id, booking_id, truck_no, driver, route,
        distance, status FROM trips ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def delete_trip(trip_id):
    conn = get_conn()
    row = conn.execute("SELECT booking_id, status FROM trips WHERE id = ?",
                       (trip_id,)).fetchone()
    if row and row[1] != "Completed":
        conn.execute("UPDATE bookings SET status = 'Pending' WHERE id = ?",
                     (row[0],))
    conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
    conn.commit()
    conn.close()
# ---------- FINANCE ----------
def init_finance():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS finance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        trip_id INTEGER,
        truck_no TEXT,
        route TEXT,
        income REAL,
        diesel REAL,
        toll REAL,
        other REAL,
        profit REAL)""")
    conn.commit()
    conn.close()

def get_completed_trips():
    conn = get_conn()
    rows = conn.execute("""SELECT id, truck_no, route, distance FROM trips
        WHERE status = 'Completed'
        AND id NOT IN (SELECT trip_id FROM finance)""").fetchall()
    conn.close()
    return rows

def add_finance(trip_id, truck_no, route, income, diesel, toll, other):
    profit = income - (diesel + toll + other)
    conn = get_conn()
    conn.execute("""INSERT INTO finance
        (trip_id, truck_no, route, income, diesel, toll, other, profit)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (trip_id, truck_no, route, income, diesel, toll, other, profit))
    conn.commit()
    conn.close()

def get_finance():
    conn = get_conn()
    rows = conn.execute("""SELECT id, trip_id, truck_no, route, income, diesel,
        toll, other, profit FROM finance ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def get_finance_totals():
    conn = get_conn()
    row = conn.execute("""SELECT COALESCE(SUM(income), 0),
        COALESCE(SUM(diesel + toll + other), 0),
        COALESCE(SUM(profit), 0) FROM finance""").fetchone()
    conn.close()
    return row

def delete_finance(finance_id):
    conn = get_conn()
    conn.execute("DELETE FROM finance WHERE id = ?", (finance_id,))
    conn.commit()
    conn.close()
# ---------- DASHBOARD ----------
def get_stats():
    conn = get_conn()
    one = lambda q: conn.execute(q).fetchone()[0]
    stats = {
        "trucks": one("SELECT COUNT(*) FROM trucks"),
        "customers": one("SELECT COUNT(*) FROM customers"),
        "busy": one("""SELECT COUNT(DISTINCT truck_no) FROM bookings
                       WHERE status != 'Completed'"""),
        "pending": one("SELECT COUNT(*) FROM bookings WHERE status = 'Pending'"),
        "on_way": one("SELECT COUNT(*) FROM trips WHERE status = 'On the Way'"),
        "completed": one("SELECT COUNT(*) FROM trips WHERE status = 'Completed'"),
    }
    stats["free"] = stats["trucks"] - stats["busy"]
    conn.close()
    return stats

def get_profit_by_truck():
    conn = get_conn()
    rows = conn.execute("""SELECT truck_no, SUM(profit) FROM finance
        GROUP BY truck_no""").fetchall()
    conn.close()
    return rows
 # ---------- REPORTS ----------
def get_report(from_date, to_date):
    conn = get_conn()
    rows = conn.execute("""SELECT b.date, b.customer, f.truck_no, f.route,
        f.income, (f.diesel + f.toll + f.other), f.profit
        FROM finance f
        JOIN trips t ON t.id = f.trip_id
        JOIN bookings b ON b.id = t.booking_id
        WHERE b.date BETWEEN ? AND ?
        ORDER BY b.date DESC""", (from_date, to_date)).fetchall()
    conn.close()
    return rows
# ---------- USERS (SECURE LOGIN) ----------
import hashlib
import os

def hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    h = hashlib.pbkdf2_hmac("sha256", password.encode(),
                            bytes.fromhex(salt), 100000).hex()
    return f"{salt}${h}"

def check_password(password, stored):
    salt = stored.split("$")[0]
    return hash_password(password, salt) == stored

def init_users():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        name TEXT,
        phone TEXT)""")
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count == 0:
        conn.execute("INSERT INTO users (username, password, name, phone) VALUES (?, ?, ?, ?)",
                     ("PANDIYARAJ", hash_password("1234"), "PANDIYARAJ", "7904216042"))
    conn.commit()
    conn.close()

def login_user(username, password):
    conn = get_conn()
    row = conn.execute("SELECT password, name, phone FROM users WHERE username = ?",
                       (username,)).fetchone()
    conn.close()
    if row and check_password(password, row[0]):
        return {"name": row[1], "phone": row[2]}
    return None
# ---------- MILEAGE ----------
def init_mileage():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS mileage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        truck_no TEXT,
        date TEXT,
        start_km REAL,
        end_km REAL,
        distance REAL,
        diesel REAL,
        price REAL,
        cost REAL,
        mileage REAL,
        cost_per_km REAL)""")
    conn.commit()
    conn.close()

def get_last_km(truck_no):
    conn = get_conn()
    row = conn.execute("""SELECT end_km FROM mileage WHERE truck_no = ?
        ORDER BY id DESC LIMIT 1""", (truck_no,)).fetchone()
    conn.close()
    return row[0] if row else 0.0

def add_mileage(truck_no, date, start_km, end_km, diesel, price):
    distance = end_km - start_km
    cost = diesel * price
    mileage = distance / diesel
    cost_per_km = cost / distance
    conn = get_conn()
    conn.execute("""INSERT INTO mileage (truck_no, date, start_km, end_km,
        distance, diesel, price, cost, mileage, cost_per_km)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (truck_no, date, start_km, end_km, distance, diesel, price,
         cost, mileage, cost_per_km))
    conn.commit()
    conn.close()

def get_mileage():
    conn = get_conn()
    rows = conn.execute("""SELECT id, truck_no, date, start_km, end_km, distance,
        diesel, price, cost, mileage, cost_per_km
        FROM mileage ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def get_mileage_summary():
    conn = get_conn()
    rows = conn.execute("""SELECT truck_no, SUM(distance), SUM(diesel), SUM(cost),
        SUM(distance) / SUM(diesel), SUM(cost) / SUM(distance)
        FROM mileage GROUP BY truck_no""").fetchall()
    conn.close()
    return rows

def delete_mileage(mileage_id):
    conn = get_conn()
    conn.execute("DELETE FROM mileage WHERE id = ?", (mileage_id,))
    conn.commit()
    conn.close()
# ---------- EDIT ----------
import sqlite3

def update_truck(truck_id, truck_no, driver, capacity):
    conn = get_conn()
    old = conn.execute("SELECT truck_no FROM trucks WHERE id = ?",
                       (truck_id,)).fetchone()
    conn.execute("UPDATE trucks SET truck_no = ?, driver = ?, capacity = ? WHERE id = ?",
                 (truck_no, driver, capacity, truck_id))
    if old and old[0] != truck_no:
        for table in ("bookings", "trips", "finance", "mileage"):
            try:
                conn.execute(f"UPDATE {table} SET truck_no = ? WHERE truck_no = ?",
                             (truck_no, old[0]))
            except sqlite3.OperationalError:
                pass
    conn.commit()
    conn.close()

def update_customer(customer_id, name, phone, address):
    conn = get_conn()
    old = conn.execute("SELECT name FROM customers WHERE id = ?",
                       (customer_id,)).fetchone()
    conn.execute("UPDATE customers SET name = ?, phone = ?, address = ? WHERE id = ?",
                 (name, phone, address, customer_id))
    if old and old[0] != name:
        try:
            conn.execute("UPDATE bookings SET customer = ? WHERE customer = ?",
                         (name, old[0]))
        except sqlite3.OperationalError:
            pass
    conn.commit()
    conn.close()
# ---------- INVOICE ----------
def get_invoice_list():
    conn = get_conn()
    rows = conn.execute("""SELECT f.id, b.customer, f.truck_no, f.route,
        b.date, f.income FROM finance f
        JOIN trips t ON t.id = f.trip_id
        JOIN bookings b ON b.id = t.booking_id
        ORDER BY f.id DESC""").fetchall()
    conn.close()
    return rows

def get_invoice_detail(finance_id):
    conn = get_conn()
    row = conn.execute("""SELECT f.id, b.customer, COALESCE(c.phone, ''),
        COALESCE(c.address, ''), f.truck_no, COALESCE(t.driver, ''),
        b.pickup, b.drop_loc, b.goods, b.weight, b.date, t.distance, f.income
        FROM finance f
        JOIN trips t ON t.id = f.trip_id
        JOIN bookings b ON b.id = t.booking_id
        LEFT JOIN customers c ON c.name = b.customer
        WHERE f.id = ?""", (finance_id,)).fetchone()
    conn.close()
    return row
# ---------- PAYMENTS ----------
def init_payments():
    conn = get_conn()
    conn.execute("""CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        finance_id INTEGER,
        customer TEXT,
        amount REAL,
        mode TEXT,
        date TEXT)""")
    conn.commit()
    conn.close()

def get_payment_invoices():
    conn = get_conn()
    rows = conn.execute("""SELECT f.id, b.customer, f.route, f.income,
        COALESCE((SELECT SUM(p.amount) FROM payments p
                  WHERE p.finance_id = f.id), 0)
        FROM finance f
        JOIN trips t ON t.id = f.trip_id
        JOIN bookings b ON b.id = t.booking_id
        ORDER BY f.id DESC""").fetchall()
    conn.close()
    return rows

def add_payment(finance_id, customer, amount, mode, date):
    conn = get_conn()
    conn.execute("""INSERT INTO payments (finance_id, customer, amount, mode, date)
        VALUES (?, ?, ?, ?, ?)""", (finance_id, customer, amount, mode, date))
    conn.commit()
    conn.close()

def get_payments():
    conn = get_conn()
    rows = conn.execute("""SELECT id, finance_id, customer, amount, mode, date
        FROM payments ORDER BY id DESC""").fetchall()
    conn.close()
    return rows

def delete_payment(payment_id):
    conn = get_conn()
    conn.execute("DELETE FROM payments WHERE id = ?", (payment_id,))
    conn.commit()
    conn.close()
# ---------- USER MANAGEMENT ----------
def list_users():
    conn = get_conn()
    rows = conn.execute("SELECT id, username, name, phone FROM users ORDER BY id").fetchall()
    conn.close()
    return rows

def add_user(username, password, name, phone):
    conn = get_conn()
    conn.execute("INSERT INTO users (username, password, name, phone) VALUES (?, ?, ?, ?)",
                 (username, hash_password(password), name, phone))
    conn.commit()
    conn.close()

def change_password(username, new_password):
    conn = get_conn()
    conn.execute("UPDATE users SET password = ? WHERE username = ?",
                 (hash_password(new_password), username))
    conn.commit()
    conn.close()

def delete_user(user_id):
    conn = get_conn()
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()
def get_customer_phone(name):
    conn = get_conn()
    row = conn.execute("SELECT phone FROM customers WHERE name = ?", (name,)).fetchone()
    conn.close()
    return row[0] if row else ""
# ---------- DASHBOARD EXTRA ----------
def get_avg_mileage():
    conn = get_conn()
    row = conn.execute("SELECT SUM(distance), SUM(diesel) FROM mileage").fetchone()
    conn.close()
    if row and row[0] and row[1]:
        return row[0] / row[1]
    return 0.0