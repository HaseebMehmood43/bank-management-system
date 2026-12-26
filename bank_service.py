"""Banking service layer coordinating OOP models and JSON storage."""

import random

from config import MAX_TRANSFER_LIMIT, format_currency
from models import (
    BankAccount, BankingError, CurrentAccount, Customer,
    SavingsAccount, StudentAccount, Transaction,
)
from storage import JSONStorage

ACCOUNT_TYPES = {"Savings": SavingsAccount, "Current": CurrentAccount, "Student": StudentAccount}


class BankService:
    def __init__(self, storage=None, seed_demo=True):
        self.storage = storage or JSONStorage()
        self.customers, self.accounts, self.transactions = self.storage.load_all()
        if seed_demo and not self.customers:
            self._seed_demo()

    def _save(self):
        self.storage.save_all(self.customers, self.accounts, self.transactions)

    def _log(self, account, tx_type, amount, desc, counterparty=""):
        tx = Transaction(account.account_number, tx_type, amount, account.balance, desc, counterparty)
        self.transactions.append(tx)
        return tx

    def _new_account_no(self):
        while True:
            num = f"SM-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}"
            if num not in self.accounts:
                return num

    def _seed_demo(self):
        admin = Customer("Bank Administrator", "admin", "admin@summitbank.pk", "0300-0000001", "35202-0000000-1", "admin", "CUST-ADMIN1", "admin123")
        haseeb = Customer("Haseeb Mahmood", "haseeb", "haseeb@summitbank.pk", "0300-1234567", "35202-1111111-3", "customer", "CUST-100001", "1234")
        mohsin = Customer("Mohsin Sajjad", "mohsin", "mohsin@summitbank.pk", "0301-7654321", "35202-2222222-5", "customer", "CUST-100002", "1234")
        for c in (admin, haseeb, mohsin):
            self.customers[c.customer_id] = c

        hs = SavingsAccount("SM-1001-2001", haseeb.customer_id)
        hc = CurrentAccount("SM-1001-2002", haseeb.customer_id)
        mt = StudentAccount("SM-1002-3001", mohsin.customer_id)
        ms = SavingsAccount("SM-1002-3002", mohsin.customer_id)
        for a in (hs, hc, mt, ms):
            self.accounts[a.account_number] = a

        for acc, kind, amt, note in [
            (hs, "Deposit", 85000, "Initial opening deposit"),
            (hs, "Withdrawal", 12000, "ATM cash withdrawal"),
            (hs, "Deposit", 22000, "Freelance project payout"),
            (hc, "Deposit", 45000, "Opening business deposit"),
            (hc, "Withdrawal", 8500, "Utility bill payment"),
            (mt, "Deposit", 28000, "Scholarship credit"),
            (mt, "Withdrawal", 4500, "Semester books purchase"),
            (ms, "Deposit", 52000, "Initial savings deposit"),
        ]:
            acc.deposit(amt) if kind == "Deposit" else acc.withdraw(amt)
            self._log(acc, kind, amt, note)

        hs.withdraw(5000)
        mt.deposit(5000)
        self._log(hs, "Transfer Out", 5000, "Transfer to Mohsin Sajjad", mt.account_number)
        self._log(mt, "Transfer In", 5000, "Received from Haseeb Mahmood", hs.account_number)
        self._save()

    # --- Auth & Customers ---
    def register(self, full_name, username, email, phone, password, cnic="", acc_type="Savings", initial_deposit=0.0):
        u, e = username.strip().lower(), email.strip().lower()
        if any(c.username == u for c in self.customers.values()):
            raise BankingError(f"Username '{u}' is already taken.")
        if any(c.email == e for c in self.customers.values()):
            raise BankingError(f"Email '{e}' is already registered.")
        cust = Customer(full_name, u, e, phone, cnic, "customer", password=password)
        self.customers[cust.customer_id] = cust
        acc = self.create_account(cust.customer_id, acc_type, initial_deposit, save=False) if acc_type else None
        self._save()
        return cust, acc

    def login(self, username, password):
        u = username.strip().lower()
        for c in self.customers.values():
            if c.username == u and c.verify_password(password):
                return c
        raise BankingError("Invalid username or password.")

    def get_customer(self, customer_id):
        if customer_id not in self.customers:
            raise BankingError("Customer not found.")
        return self.customers[customer_id]

    def update_profile(self, customer_id, full_name, email, phone, cnic):
        c = self.get_customer(customer_id)
        e = email.strip().lower()
        if any(o.customer_id != customer_id and o.email == e for o in self.customers.values()):
            raise BankingError(f"Email '{e}' is already in use.")
        c.full_name, c.email, c.phone, c.cnic = full_name, e, phone, cnic
        self._save()

    def change_password(self, customer_id, old_pw, new_pw):
        c = self.get_customer(customer_id)
        if not c.verify_password(old_pw):
            raise BankingError("Current password is incorrect.")
        c.set_password(new_pw)
        self._save()

    # --- Accounts ---
    def create_account(self, customer_id, acc_type, initial_deposit=0.0, save=True):
        self.get_customer(customer_id)
        if acc_type not in ACCOUNT_TYPES:
            raise BankingError(f"Unsupported account type: {acc_type}")
        if initial_deposit < 0:
            raise BankingError("Initial deposit cannot be negative.")
        if acc_type == "Savings" and 0 < initial_deposit < 1000:
            raise BankingError("Savings Account requires at least Rs. 1,000.00 to open with funds.")
        acc = ACCOUNT_TYPES[acc_type](self._new_account_no(), customer_id)
        self.accounts[acc.account_number] = acc
        if initial_deposit > 0:
            acc.deposit(initial_deposit)
            self._log(acc, "Deposit", initial_deposit, f"Initial opening deposit ({acc_type} Account)")
        if save:
            self._save()
        return acc

    def get_account(self, account_number):
        key = account_number.strip().upper()
        if key not in self.accounts:
            raise BankingError(f"Account '{account_number}' was not found.")
        return self.accounts[key]

    def holder_name(self, account_number):
        return self.get_customer(self.get_account(account_number).customer_id).full_name

    def customer_accounts(self, customer_id):
        return [a for a in self.accounts.values() if a.customer_id == customer_id]

    def set_status(self, account_number, status):
        if status not in ("Active", "Frozen"):
            raise BankingError("Status must be 'Active' or 'Frozen'.")
        self.get_account(account_number).status = status
        self._save()

    # --- Operations ---
    def deposit(self, account_number, amount, note="Cash deposit"):
        acc = self.get_account(account_number)
        acc.deposit(amount)
        tx = self._log(acc, "Deposit", amount, note or "Cash deposit")
        self._save()
        return tx

    def withdraw(self, account_number, amount, note="Cash withdrawal"):
        acc = self.get_account(account_number)
        acc.withdraw(amount)
        tx = self._log(acc, "Withdrawal", amount, note or "Cash withdrawal")
        self._save()
        return tx

    def transfer(self, src_no, dst_no, amount, note=""):
        src, dst = self.get_account(src_no), self.get_account(dst_no)
        if src.account_number == dst.account_number:
            raise BankingError("Cannot transfer money to the same account.")
        if dst.status != "Active":
            raise BankingError(f"Recipient account {dst.account_number} is frozen.")
        val = BankAccount.validate_amount(amount)
        if val > MAX_TRANSFER_LIMIT:
            raise BankingError(f"Transfer exceeds limit of {format_currency(MAX_TRANSFER_LIMIT)}.")
        src.withdraw(val)
        dst.deposit(val)
        suffix = f" — {note.strip()}" if note.strip() else ""
        tx_out = self._log(src, "Transfer Out", val, f"Sent to {self.holder_name(dst.account_number)}{suffix}", dst.account_number)
        tx_in = self._log(dst, "Transfer In", val, f"Received from {self.holder_name(src.account_number)}{suffix}", src.account_number)
        self._save()
        return tx_out, tx_in

    def run_monthly_cycle(self):
        applied = []
        for acc in self.accounts.values():
            tx_type, amount, desc = acc.apply_monthly_adjustment()
            if amount > 0:
                applied.append(self._log(acc, tx_type, amount, desc))
        if applied:
            self._save()
        return applied

    # --- Queries & Summaries ---
    def customer_transactions(self, customer_id):
        owned = {a.account_number for a in self.customer_accounts(customer_id)}
        return [t for t in reversed(self.transactions) if t.account_number in owned]

    def all_transactions(self):
        return list(reversed(self.transactions))

    def customer_summary(self, customer_id):
        accs = self.customer_accounts(customer_id)
        txs = self.customer_transactions(customer_id)
        in_types = ("Deposit", "Transfer In", "Profit")
        out_types = ("Withdrawal", "Transfer Out", "Fee")
        return {
            "balance": round(sum(a.balance for a in accs), 2),
            "accounts": len(accs),
            "inflow": round(sum(t.amount for t in txs if t.tx_type in in_types), 2),
            "outflow": round(sum(t.amount for t in txs if t.tx_type in out_types), 2),
            "count": len(txs),
        }

    def bank_summary(self):
        accs = list(self.accounts.values())
        return {
            "customers": sum(1 for c in self.customers.values() if c.role == "customer"),
            "accounts": len(accs),
            "active": sum(1 for a in accs if a.status == "Active"),
            "holdings": round(sum(a.balance for a in accs), 2),
            "count": len(self.transactions),
        }

    def reset_demo(self):
        self.customers.clear()
        self.accounts.clear()
        self.transactions.clear()
        self._seed_demo()
