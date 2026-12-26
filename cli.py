"""Optional console interface reusing the same OOP BankService."""

from bank_service import BankService
from config import BANK_NAME, format_currency
from models import BankingError


def main():
    service = BankService()
    print(f"=== {BANK_NAME} (Console Mode) ===")
    try:
        user = service.login(input("Username (haseeb/mohsin): "), input("Password (1234): "))
    except BankingError as e:
        return print(f"Login failed: {e}")

    print(f"\nWelcome, {user.full_name}!")
    while True:
        choice = input("\n1.Accounts 2.Deposit 3.Withdraw 4.Transfer 5.History 0.Exit > ").strip()
        try:
            if choice == "1":
                for a in service.customer_accounts(user.customer_id):
                    print(f"- {a.account_number} | {a.account_type:7s} | {format_currency(a.balance)} | {a.status}")
            elif choice == "2":
                print(service.deposit(input("Account: "), float(input("Amount: "))).format_receipt(user.full_name))
            elif choice == "3":
                print(service.withdraw(input("Account: "), float(input("Amount: "))).format_receipt(user.full_name))
            elif choice == "4":
                tx, _ = service.transfer(input("From: "), input("To: "), float(input("Amount: ")))
                print(tx.format_receipt(user.full_name))
            elif choice == "5":
                for t in service.customer_transactions(user.customer_id)[:10]:
                    print(f"{t.timestamp} | {t.account_number} | {t.tx_type:12s} | {format_currency(t.amount)}")
            elif choice == "0":
                break
            else:
                print("Invalid option.")
        except (BankingError, ValueError) as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
