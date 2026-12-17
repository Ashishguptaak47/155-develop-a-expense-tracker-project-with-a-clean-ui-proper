import sqlite3
from datetime import date, timedelta

def get_connection(db_path: str):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path: str):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT UNIQUE NOT NULL,
            monthly_limit REAL NOT NULL
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            expense_date TEXT NOT NULL,
            payment_method TEXT NOT NULL DEFAULT 'Credit Card',
            notes TEXT
        )
    ''')
    conn.commit()

    # Seed with initial demo data if empty
    cur.execute('SELECT COUNT(*) AS count FROM expenses')
    if cur.fetchone()['count'] == 0:
        _seed_initial_data(conn)

    conn.close()

def _seed_initial_data(conn: sqlite3.Connection):
    cur = conn.cursor()
    today = date.today()
    
    budgets = [
        ('Food & Dining', 600.0),
        ('Housing & Utilities', 1200.0),
        ('Transportation', 250.0),
        ('Entertainment', 200.0),
        ('Healthcare', 150.0),
        ('Shopping', 300.0)
    ]
    cur.executemany('INSERT OR IGNORE INTO budgets (category, monthly_limit) VALUES (?, ?)', budgets)

    sample_expenses = [
        ('Grocery Store', 114.50, 'Food & Dining', today.strftime('%Y-%m-%d'), 'Debit Card', 'Weekly essentials'),
        ('Electric Utility Bill', 84.20, 'Housing & Utilities', (today - timedelta(days=2)).strftime('%Y-%m-%d'), 'Bank Transfer', 'Monthly power bill'),
        ('Metro Pass', 65.00, 'Transportation', (today - timedelta(days=4)).strftime('%Y-%m-%d'), 'Credit Card', 'Monthly transit pass'),
        ('Cinema & Snacks', 32.50, 'Entertainment', (today - timedelta(days=6)).strftime('%Y-%m-%d'), 'Cash', 'Movie night'),
        ('Pharmacy', 28.15, 'Healthcare', (today - timedelta(days=8)).strftime('%Y-%m-%d'), 'Credit Card', 'Vitamins & cold medicine'),
        ('New Running Shoes', 129.99, 'Shopping', (today - timedelta(days=12)).strftime('%Y-%m-%d'), 'Credit Card', 'Sale deal'),
        ('Dinner with Friends', 78.40, 'Food & Dining', (today - timedelta(days=15)).strftime('%Y-%m-%d'), 'Credit Card', 'Italian bistro')
    ]
    cur.executemany('''
        INSERT INTO expenses (title, amount, category, expense_date, payment_method, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_expenses)
    conn.commit()
