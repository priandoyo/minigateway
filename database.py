"""SQLite setup and sample data for MiniGateway."""
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).with_name("bank.db")

CUSTOMERS = [
    ("C001", "Adi", "adi@example.com", "0812-1000-0001", "Jakarta", "2026-01-01", "active"),
    ("C002", "Budi", "budi@example.com", "0812-1000-0002", "Bandung", "2026-01-02", "active"),
    ("C003", "Citra", "citra@example.com", "0812-1000-0003", "Surabaya", "2026-01-03", "active"),
    ("C004", "Dedi", "dedi@example.com", "0812-1000-0004", "Cirebon", "2026-01-04", "active"),
    ("C005", "Eko", "eko@example.com", "0812-1000-0005", "Semarang", "2026-01-05", "active"),
    ("C006", "Fitri", "fitri@example.com", "0812-1000-0006", "Yogyakarta", "2026-01-06", "active"),
    ("C007", "Gunawan", "gunawan@example.com", "0812-1000-0007", "Medan", "2026-01-07", "active"),
    ("C008", "Hendra", "hendra@example.com", "0812-1000-0008", "Makassar", "2026-01-08", "active"),
    ("C009", "Indah", "indah@example.com", "0812-1000-0009", "Denpasar", "2026-01-09", "active"),
    ("C010", "Joko", "joko@example.com", "0812-1000-0010", "Palembang", "2026-01-10", "active"),
]

# Two customers have two accounts, demonstrating a one-to-many relationship.
ACCOUNTS = [
    ("AC001", "C001", "1000000001", "Savings", 15_000_000, "IDR", "active"),
    ("AC002", "C001", "1000000002", "Current", 25_000_000, "IDR", "active"),
    ("AC003", "C002", "1000000003", "Savings", 25_000_000, "IDR", "active"),
    ("AC004", "C003", "1000000004", "Savings", 8_000_000, "IDR", "active"),
    ("AC005", "C003", "1000000005", "Deposit", 22_000_000, "IDR", "active"),
    ("AC006", "C004", "1000000006", "Savings", 12_000_000, "IDR", "active"),
    ("AC007", "C005", "1000000007", "Savings", 30_000_000, "IDR", "active"),
    ("AC008", "C006", "1000000008", "Savings", 5_000_000, "IDR", "active"),
    ("AC009", "C007", "1000000009", "Savings", 18_000_000, "IDR", "active"),
    ("AC010", "C008", "1000000010", "Savings", 22_000_000, "IDR", "active"),
    ("AC011", "C009", "1000000011", "Savings", 10_000_000, "IDR", "active"),
    ("AC012", "C010", "1000000012", "Savings", 40_000_000, "IDR", "active"),
]


def connect():
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    """Create the database and load the sample dataset once."""
    with connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS accounts (
                account_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL REFERENCES customers(customer_id),
                account_number TEXT NOT NULL UNIQUE,
                account_type TEXT NOT NULL,
                balance INTEGER NOT NULL CHECK(balance >= 0),
                currency TEXT NOT NULL DEFAULT 'IDR',
                status TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY,
                from_account_id TEXT NOT NULL REFERENCES accounts(account_id),
                to_account_id TEXT NOT NULL REFERENCES accounts(account_id),
                amount INTEGER NOT NULL CHECK(amount > 0),
                transaction_type TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
        """)
        if conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0] == 0:
            conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?)", CUSTOMERS)
        if conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 0:
            conn.executemany("INSERT INTO accounts VALUES (?, ?, ?, ?, ?, ?, ?)", ACCOUNTS)
        if conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0] == 0:
            account_ids = [row[0] for row in ACCOUNTS]
            amounts = [100_000, 250_000, 500_000, 750_000, 1_000_000]
            base_time = datetime(2026, 12, 1, 9, 0)
            sample_transactions = []
            for index in range(30):
                sender = account_ids[index % len(account_ids)]
                receiver = account_ids[(index + 3) % len(account_ids)]
                status = "failed" if index in (8, 21) else "success"
                created = base_time + timedelta(days=index // 3, hours=(index % 3) * 2)
                sample_transactions.append((
                    f"TX{index + 1:03d}", sender, receiver,
                    amounts[index % len(amounts)], "transfer", status,
                    created.isoformat(timespec="minutes")
                ))
            conn.executemany(
                "INSERT INTO transactions VALUES (?, ?, ?, ?, ?, ?, ?)",
                sample_transactions
            )


if __name__ == "__main__":
    init_db()
    print(f"Database initialized: {DB_PATH}")
