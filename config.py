"""App settings, file paths, and account policy defaults."""

from pathlib import Path

BANK_NAME = "Summit Bank"
BANK_TAGLINE = "Object-Oriented Bank Management System"
GROUP_MEMBERS = ["Haseeb Mahmood", "Mohsin"]
COURSE_NAME = "Object-Oriented Programming (OOP)"
CURRENCY_CODE = "PKR"
CURRENCY_SYMBOL = "Rs."

DATA_DIR = Path(__file__).resolve().parent / "data"
CUSTOMERS_FILE = DATA_DIR / "customers.json"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
TRANSACTIONS_FILE = DATA_DIR / "transactions.json"

SAVINGS_INTEREST_RATE, SAVINGS_MIN_BALANCE, SAVINGS_TX_LIMIT = 8.5, 1000.0, 100000.0
CURRENT_OVERDRAFT_LIMIT, CURRENT_MAINTENANCE_FEE = 25000.0, 250.0
STUDENT_INTEREST_RATE, STUDENT_TX_LIMIT = 5.0, 25000.0
MAX_TRANSFER_LIMIT, MIN_PASSWORD_LENGTH = 250000.0, 4


def format_currency(amount):
    sign = "-" if amount < 0 else ""
    return f"{sign}{CURRENCY_SYMBOL} {abs(amount):,.2f}"
