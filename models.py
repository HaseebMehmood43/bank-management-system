"""OOP domain models: Customer, Transaction, and BankAccount hierarchy."""

import hashlib, hmac, os, re, uuid
from abc import ABC, abstractmethod
from datetime import datetime

from config import (
    CURRENT_MAINTENANCE_FEE, CURRENT_OVERDRAFT_LIMIT, MIN_PASSWORD_LENGTH,
    SAVINGS_INTEREST_RATE, SAVINGS_MIN_BALANCE, SAVINGS_TX_LIMIT,
    STUDENT_INTEREST_RATE, STUDENT_TX_LIMIT, format_currency,
)


class BankingError(Exception):
    """Single clean exception for all banking validation and rule errors."""


def _hash_password(password, salt=None):
    salt = salt or os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${digest}"


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class Customer:
    """Encapsulates customer identity, contact info, and hashed password."""

    def __init__(self, full_name, username, email, phone, cnic="", role="customer",
                 customer_id=None, password=None, password_hash=None, created_at=None):
        self.customer_id = customer_id or f"CUST-{uuid.uuid4().hex[:6].upper()}"
        self.full_name = full_name
        clean_user = username.strip().lower()
        if len(clean_user) < 3 or not re.match(r"^[a-z0-9_.-]+$", clean_user):
            raise BankingError("Username must be at least 3 chars (letters, numbers, _, ., -).")
        self.username = clean_user
        self.email = email
        self.phone = phone
        self.cnic = cnic.strip()
        if role not in ("customer", "admin"):
            raise BankingError("Role must be 'customer' or 'admin'.")
        self.role = role
        self.created_at = created_at or _now()
        if password_hash:
            self._password_hash = password_hash
        elif password is not None:
            self.set_password(password)
        else:
            raise BankingError("A password is required.")

    @property
    def full_name(self): return self._full_name

    @full_name.setter
    def full_name(self, value):
        if len(value.strip()) < 2:
            raise BankingError("Full name must be at least 2 characters.")
        self._full_name = value.strip()

    @property
    def email(self): return self._email

    @email.setter
    def email(self, value):
        cleaned = value.strip().lower()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", cleaned):
            raise BankingError("Please provide a valid email address.")
        self._email = cleaned

    @property
    def phone(self): return self._phone

    @phone.setter
    def phone(self, value):
        if len(value.strip()) < 7:
            raise BankingError("Please provide a valid phone number.")
        self._phone = value.strip()

    def set_password(self, new_password):
        if len(new_password) < MIN_PASSWORD_LENGTH:
            raise BankingError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
        self._password_hash = _hash_password(new_password)

    def verify_password(self, password):
        try:
            salt, expected = self._password_hash.split("$", 1)
            return hmac.compare_digest(_hash_password(password, salt).split("$", 1)[1], expected)
        except ValueError:
            return False

    def to_dict(self):
        return {
            "customer_id": self.customer_id, "full_name": self._full_name,
            "username": self.username, "email": self._email, "phone": self._phone,
            "cnic": self.cnic, "role": self.role,
            "password_hash": self._password_hash, "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


class Transaction:
    """Stores a single banking transaction and prints formatted receipts."""

    def __init__(self, account_number, tx_type, amount, balance_after, description,
                 counterparty_account="", transaction_id=None, timestamp=None):
        self.transaction_id = transaction_id or f"TXN-{uuid.uuid4().hex[:8].upper()}"
        self.account_number = account_number
        self.tx_type = tx_type
        self.amount = round(float(amount), 2)
        self.balance_after = round(float(balance_after), 2)
        self.description = description.strip()
        self.counterparty_account = counterparty_account
        self.timestamp = timestamp or _now()

    def format_receipt(self, holder_name=""):
        lines = [
            "========================================",
            "         SUMMIT BANK RECEIPT            ",
            "========================================",
            f"Transaction ID : {self.transaction_id}",
            f"Date / Time    : {self.timestamp}",
            f"Account Number : {self.account_number}",
        ]
        if holder_name:
            lines.append(f"Account Holder : {holder_name}")
        lines += [f"Type           : {self.tx_type}", f"Amount         : {format_currency(self.amount)}"]
        if self.counterparty_account:
            lines.append(f"Counterparty   : {self.counterparty_account}")
        lines += [
            f"Balance After  : {format_currency(self.balance_after)}",
            f"Details        : {self.description}",
            "========================================",
        ]
        return "\n".join(lines)

    def to_dict(self):
        return dict(self.__dict__)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)


class BankAccount(ABC):
    """Abstract base class demonstrating Abstraction & Encapsulation."""

    def __init__(self, account_number, customer_id, balance=0.0, status="Active", created_at=None):
        self.account_number = account_number
        self.customer_id = customer_id
        self._balance = round(float(balance), 2)   # Protected: read-only via @property
        if status not in ("Active", "Frozen"):
            raise BankingError("Account status must be 'Active' or 'Frozen'.")
        self.status = status
        self.created_at = created_at or _now()

    @property
    def balance(self):
        return self._balance

    @property
    @abstractmethod
    def account_type(self): pass

    def _check_active(self):
        if self.status != "Active":
            raise BankingError(f"Account {self.account_number} is frozen.")

    @staticmethod
    def validate_amount(amount):
        val = round(float(amount), 2)
        if val <= 0:
            raise BankingError("Amount must be greater than zero.")
        return val

    def deposit(self, amount):
        self._check_active()
        self._balance = round(self._balance + self.validate_amount(amount), 2)
        return self._balance

    def available_balance(self):
        return max(0.0, self._balance)

    @abstractmethod
    def withdraw(self, amount): pass

    @abstractmethod
    def apply_monthly_adjustment(self): pass

    @abstractmethod
    def get_policy_summary(self): pass

    def to_dict(self):
        return {
            "account_number": self.account_number, "customer_id": self.customer_id,
            "account_type": self.account_type, "balance": self._balance,
            "status": self.status, "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, d):
        data = dict(d)
        acc_type = data.pop("account_type", "Savings")
        subclasses = {"Savings": SavingsAccount, "Current": CurrentAccount, "Student": StudentAccount}
        if acc_type not in subclasses:
            raise BankingError(f"Unknown account type: {acc_type}")
        return subclasses[acc_type](**data)


class SavingsAccount(BankAccount):
    """Inheritance + Polymorphism: earns profit and keeps a minimum balance."""

    account_type = "Savings"

    def __init__(self, account_number, customer_id, balance=0.0, status="Active", created_at=None,
                 interest_rate=SAVINGS_INTEREST_RATE, min_balance=SAVINGS_MIN_BALANCE, tx_limit=SAVINGS_TX_LIMIT):
        super().__init__(account_number, customer_id, balance, status, created_at)
        self.interest_rate, self.min_balance, self.tx_limit = float(interest_rate), float(min_balance), float(tx_limit)

    def available_balance(self):
        return max(0.0, round(self._balance - self.min_balance, 2))

    def withdraw(self, amount):
        self._check_active()
        val = self.validate_amount(amount)
        if val > self.tx_limit:
            raise BankingError(f"Exceeds Savings limit of {format_currency(self.tx_limit)}.")
        if self._balance - val < self.min_balance:
            raise BankingError(f"Min balance is {format_currency(self.min_balance)}. Max withdrawable: {format_currency(self.available_balance())}.")
        self._balance = round(self._balance - val, 2)
        return self._balance

    def apply_monthly_adjustment(self):
        profit = round(self._balance * (self.interest_rate / 100 / 12), 2) if self.status == "Active" and self._balance > 0 else 0.0
        self._balance = round(self._balance + profit, 2)
        return ("Profit", profit, f"Monthly profit ({self.interest_rate:.1f}% p.a.)")

    def get_policy_summary(self):
        return {
            "Profit Rate": f"{self.interest_rate:.1f}% p.a.", "Min. Balance": format_currency(self.min_balance),
            "Overdraft": "Not allowed", "Per-Tx Limit": format_currency(self.tx_limit), "Monthly Fee": "None",
        }

    def to_dict(self):
        return {**super().to_dict(), "interest_rate": self.interest_rate, "min_balance": self.min_balance, "tx_limit": self.tx_limit}


class CurrentAccount(BankAccount):
    """Inheritance + Polymorphism: supports overdraft and charges a monthly fee."""

    account_type = "Current"

    def __init__(self, account_number, customer_id, balance=0.0, status="Active", created_at=None,
                 overdraft_limit=CURRENT_OVERDRAFT_LIMIT, maintenance_fee=CURRENT_MAINTENANCE_FEE):
        super().__init__(account_number, customer_id, balance, status, created_at)
        self.overdraft_limit, self.maintenance_fee = float(overdraft_limit), float(maintenance_fee)

    def available_balance(self):
        return max(0.0, round(self._balance + self.overdraft_limit, 2))

    def withdraw(self, amount):
        self._check_active()
        val = self.validate_amount(amount)
        if self._balance - val < -self.overdraft_limit:
            raise BankingError(f"Exceeds overdraft limit ({format_currency(self.overdraft_limit)}). Available: {format_currency(self.available_balance())}.")
        self._balance = round(self._balance - val, 2)
        return self._balance

    def apply_monthly_adjustment(self):
        fee = self.maintenance_fee if self.status == "Active" else 0.0
        self._balance = round(self._balance - fee, 2)
        return ("Fee", fee, "Monthly maintenance fee")

    def get_policy_summary(self):
        return {
            "Profit Rate": "0.0% (Non-interest)", "Min. Balance": format_currency(0),
            "Overdraft": format_currency(self.overdraft_limit), "Per-Tx Limit": "Balance + Overdraft",
            "Monthly Fee": format_currency(self.maintenance_fee),
        }

    def to_dict(self):
        return {**super().to_dict(), "overdraft_limit": self.overdraft_limit, "maintenance_fee": self.maintenance_fee}


class StudentAccount(BankAccount):
    """Inheritance + Polymorphism: zero fees with a lower per-transaction limit."""

    account_type = "Student"

    def __init__(self, account_number, customer_id, balance=0.0, status="Active", created_at=None,
                 interest_rate=STUDENT_INTEREST_RATE, tx_limit=STUDENT_TX_LIMIT):
        super().__init__(account_number, customer_id, balance, status, created_at)
        self.interest_rate, self.tx_limit = float(interest_rate), float(tx_limit)

    def withdraw(self, amount):
        self._check_active()
        val = self.validate_amount(amount)
        if val > self.tx_limit:
            raise BankingError(f"Exceeds Student limit of {format_currency(self.tx_limit)}.")
        if val > self._balance:
            raise BankingError(f"Insufficient balance. Available: {format_currency(self.available_balance())}.")
        self._balance = round(self._balance - val, 2)
        return self._balance

    def apply_monthly_adjustment(self):
        profit = round(self._balance * (self.interest_rate / 100 / 12), 2) if self.status == "Active" and self._balance > 0 else 0.0
        self._balance = round(self._balance + profit, 2)
        return ("Profit", profit, f"Monthly student profit ({self.interest_rate:.1f}% p.a.)")

    def get_policy_summary(self):
        return {
            "Profit Rate": f"{self.interest_rate:.1f}% p.a.", "Min. Balance": format_currency(0),
            "Overdraft": "Not allowed", "Per-Tx Limit": format_currency(self.tx_limit), "Monthly Fee": "Free (Student waiver)",
        }

    def to_dict(self):
        return {**super().to_dict(), "interest_rate": self.interest_rate, "tx_limit": self.tx_limit}
