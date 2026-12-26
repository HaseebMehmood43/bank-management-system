"""Unit tests for the simplified OOP Bank Management System."""

import tempfile
import unittest
from pathlib import Path

from bank_service import BankService
from models import BankAccount, BankingError, CurrentAccount, SavingsAccount, StudentAccount
from storage import JSONStorage


class TestBankSystem(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.storage = JSONStorage(d, d / "c.json", d / "a.json", d / "t.json")
        self.service = BankService(self.storage, seed_demo=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_auth_and_demo_data(self):
        self.assertEqual(self.service.login("haseeb", "1234").full_name, "Haseeb Mahmood")
        self.assertEqual(self.service.login("admin", "admin123").role, "admin")
        with self.assertRaises(BankingError):
            self.service.login("haseeb", "wrong")

    def test_register_and_duplicates(self):
        _, acc = self.service.register("Ayesha Khan", "ayesha", "ayesha@x.com", "0321-5556667", "secret", acc_type="Savings", initial_deposit=5000)
        self.assertIsInstance(acc, SavingsAccount)
        self.assertEqual(acc.balance, 5000.0)
        with self.assertRaises(BankingError):
            self.service.register("Other", "ayesha", "o@x.com", "0300-1112223", "secret")

    def test_polymorphic_withdraw(self):
        sav = SavingsAccount("SM-1", "C-1", 5000)
        with self.assertRaises(BankingError):
            sav.withdraw(4500)  # Breaks Rs. 1,000 minimum balance
        self.assertEqual(sav.withdraw(4000), 1000.0)

        cur = CurrentAccount("SM-2", "C-1", 5000)
        self.assertEqual(cur.withdraw(15000), -10000.0)  # Uses overdraft
        with self.assertRaises(BankingError):
            cur.withdraw(20000)

        stu = StudentAccount("SM-3", "C-1", 40000)
        with self.assertRaises(BankingError):
            stu.withdraw(30000)  # Exceeds Rs. 25,000 tx limit
        self.assertEqual(stu.withdraw(20000), 20000.0)

        for a in (sav, cur, stu):
            self.assertIsInstance(a, BankAccount)

    def test_transfer_and_persistence(self):
        h = self.service.customer_accounts(self.service.login("haseeb", "1234").customer_id)[0]
        m = self.service.customer_accounts(self.service.login("mohsin", "1234").customer_id)[0]
        hb, mb = h.balance, m.balance
        self.service.transfer(h.account_number, m.account_number, 2500, "Test")
        reloaded = BankService(self.storage, seed_demo=False)
        self.assertEqual(reloaded.get_account(h.account_number).balance, hb - 2500)
        self.assertEqual(reloaded.get_account(m.account_number).balance, mb + 2500)

    def test_freeze_and_monthly_cycle(self):
        acc = self.service.customer_accounts(self.service.login("haseeb", "1234").customer_id)[0]
        self.service.set_status(acc.account_number, "Frozen")
        with self.assertRaises(BankingError):
            self.service.deposit(acc.account_number, 1000)
        self.service.set_status(acc.account_number, "Active")
        self.assertGreater(self.service.deposit(acc.account_number, 1000).amount, 0)
        tx_types = {t.tx_type for t in self.service.run_monthly_cycle()}
        self.assertEqual(tx_types, {"Profit", "Fee"})


if __name__ == "__main__":
    unittest.main()
