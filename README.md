# Summit Bank — Bank Management System (Python + Streamlit)

**Subject:** Object-Oriented Programming (OOP)  
**Group Members:** Haseeb Mahmood, Mohsin

A modern, presentation-ready Bank Management System built with **Python**, **Object-Oriented Programming (OOP)**, **JSON file handling**, and a **Streamlit** web dashboard.

---

## Features

- **Authentication & Registration:** Sign in, register new customers, and update profile or password. Passwords are stored securely with salted PBKDF2-SHA256 hashing.
- **Multiple Account Types (OOP Inheritance & Polymorphism):**
  - **Savings Account:** 8.5% p.a. profit, Rs. 1,000 minimum balance, Rs. 100,000 per-transaction limit.
  - **Current Account:** Rs. 25,000 overdraft limit, Rs. 250 monthly maintenance fee, no minimum balance.
  - **Student Account:** 5.0% p.a. profit, zero fees, Rs. 25,000 per-transaction limit.
- **Core Banking Operations:** Deposit, withdraw, balance inquiry, inter-account money transfer with recipient lookup, and downloadable transaction receipts.
- **Transaction History:** Searchable, filterable ledger with CSV export.
- **Admin / Staff Panel:** System-wide KPIs, account freeze/unfreeze controls, one-click **Run Monthly Cycle** (demonstrates polymorphism live), and demo data reset.
- **Interactive OOP Lab:** Inside the logged-in app, view how each OOP concept maps directly to classes and methods in `models.py`.
- **Optional Console Mode:** `cli.py` reuses the exact same `BankService` OOP backend.

---

## Demo Accounts

| Role | Username | Password | Holder |
| --- | --- | --- | --- |
| Customer | `haseeb` | `1234` | Haseeb Mahmood |
| Customer | `mohsin` | `1234` | Mohsin Sajjad |
| Admin / Staff | `admin` | `admin123` | Bank Administrator |

---

## How to Run

1. Open a terminal in the project folder:
   ```bash
   cd bank_management_system
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the Streamlit web UI:
   ```bash
   streamlit run app.py
   ```
4. *(Optional)* Run the unit tests:
   ```bash
   python3 -m unittest test_bank_system.py -v
   ```
5. *(Optional)* Run the console interface:
   ```bash
   python3 cli.py
   ```

---

## Project Structure

```text
bank_management_system/
├── app.py                # Streamlit web UI dashboard
├── config.py             # Bank branding, currency, paths, account policy defaults
├── models.py             # OOP models (Customer, Transaction, BankAccount subclasses)
├── storage.py            # JSON file-handling persistence layer
├── bank_service.py       # Business logic facade + demo data seeding
├── cli.py                # Optional terminal interface
├── test_bank_system.py   # Automated unit tests
├── requirements.txt      # Python dependencies
├── .streamlit/config.toml# Theme settings
└── data/                 # Auto-created JSON files (customers, accounts, transactions)
```

---

## OOP Concepts Implemented

| OOP Concept | Where It Is Implemented |
| --- | --- |
| **Classes & Objects** | `Customer`, `Transaction`, `BankAccount`, `SavingsAccount`, `CurrentAccount`, `StudentAccount`, `JSONStorage`, `BankService` |
| **Abstraction** | `BankAccount(ABC)` defines abstract methods (`withdraw`, `apply_monthly_adjustment`, `get_policy_summary`, `to_dict`) |
| **Encapsulation** | Protected/private attributes (`_balance`, `_password_hash`, `_status`) exposed via `@property` getters and validated setters |
| **Inheritance** | `SavingsAccount`, `CurrentAccount`, and `StudentAccount` inherit shared logic from `BankAccount` |
| **Polymorphism** | Each subclass overrides `withdraw()`, `apply_monthly_adjustment()`, and `available_balance()` with different rules |
| **Constructors** | `__init__` initializes and validates state on every domain object |
