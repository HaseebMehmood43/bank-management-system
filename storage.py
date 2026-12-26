"""JSON file handling for customers, accounts, and transactions."""

import json
from pathlib import Path

from config import ACCOUNTS_FILE, CUSTOMERS_FILE, DATA_DIR, TRANSACTIONS_FILE
from models import BankAccount, Customer, Transaction


class JSONStorage:
    def __init__(self, data_dir=DATA_DIR, customers_file=CUSTOMERS_FILE,
                 accounts_file=ACCOUNTS_FILE, transactions_file=TRANSACTIONS_FILE):
        self.data_dir = Path(data_dir)
        self.customers_file = Path(customers_file)
        self.accounts_file = Path(accounts_file)
        self.transactions_file = Path(transactions_file)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _read(path):
        if not path.exists():
            return []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    @staticmethod
    def _write(path, records):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(records, indent=2), encoding="utf-8")
        tmp.replace(path)

    def load_all(self):
        customers = {d["customer_id"]: Customer.from_dict(d) for d in self._read(self.customers_file)}
        accounts = {d["account_number"]: BankAccount.from_dict(d) for d in self._read(self.accounts_file)}
        transactions = [Transaction.from_dict(d) for d in self._read(self.transactions_file)]
        return customers, accounts, transactions

    def save_all(self, customers, accounts, transactions):
        self._write(self.customers_file, [c.to_dict() for c in customers.values()])
        self._write(self.accounts_file, [a.to_dict() for a in accounts.values()])
        self._write(self.transactions_file, [t.to_dict() for t in transactions])
