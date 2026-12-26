"""Summit Bank — Simplified Streamlit Web UI (same features, cleaner code)."""

import html

import altair as alt
import pandas as pd
import streamlit as st

from bank_service import ACCOUNT_TYPES, BankService
from config import (
    BANK_NAME, BANK_TAGLINE, COURSE_NAME, CURRENCY_CODE,
    GROUP_MEMBERS, format_currency,
)
from models import BankingError, CurrentAccount, SavingsAccount, StudentAccount

st.set_page_config(page_title=f"{BANK_NAME} — Bank Management System", page_icon="🏦", layout="wide")

CSS = """<style>
.stApp { background: #F3F6FA; }
.block-container { padding-top: 3.25rem; padding-bottom: 2rem; max-width: 1200px; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0B1F33, #0F2D4A); }
section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] small,
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color: #E2E8F0 !important; }
section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255,255,255,.08); color: #FFF; border: 1px solid rgba(255,255,255,.2); border-radius: 10px;
}
.hero { background: linear-gradient(135deg, #0B1F33, #0F766E); border-radius: 16px; padding: 1.5rem 1.8rem; color: #FFF; margin-bottom: 1.2rem; }
.hero h1 { margin: 0 0 .25rem 0; font-size: 1.8rem; color: #FFF; }
.hero p { margin: 0; opacity: .9; }
.pill { display: inline-block; background: rgba(255,255,255,.18); border-radius: 99px; padding: .18rem .65rem; font-size: .72rem; font-weight: 700; margin-bottom: .45rem; }
.kpi { background: #FFF; border: 1px solid #E2E8F0; border-radius: 13px; padding: .95rem 1.1rem; margin-bottom: .6rem; }
.kpi-lbl { font-size: .74rem; font-weight: 600; color: #64748B; text-transform: uppercase; }
.kpi-val { font-size: 1.4rem; font-weight: 700; color: #0F2942; margin: .2rem 0; }
.kpi-emerald .kpi-val { color: #059669; } .kpi-rose .kpi-val { color: #E11D48; }
.kpi-sub { font-size: .76rem; color: #64748B; }
.vcard { border-radius: 15px; padding: 1.2rem 1.35rem; color: #FFF; margin-bottom: .9rem; box-shadow: 0 6px 18px rgba(15,23,42,.13); }
.vc-savings { background: linear-gradient(135deg, #065F46, #0D9488); }
.vc-current { background: linear-gradient(135deg, #0F2942, #1E4976); }
.vc-student { background: linear-gradient(135deg, #3730A3, #6366F1); }
.vc-frozen { background: linear-gradient(135deg, #475569, #64748B); }
.vc-row { display: flex; justify-content: space-between; align-items: center; }
.vc-badge { font-size: .72rem; font-weight: 700; text-transform: uppercase; background: rgba(255,255,255,.18); padding: .2rem .6rem; border-radius: 99px; }
.vc-bal { font-size: 1.55rem; font-weight: 700; margin: .7rem 0 .1rem 0; }
.vc-foot { display: flex; justify-content: space-between; border-top: 1px solid rgba(255,255,255,.18); margin-top: .75rem; padding-top: .55rem; font-size: .82rem; }
.oop-box { background: #FFF; border: 1px solid #E2E8F0; border-left: 4px solid #0F766E; border-radius: 10px; padding: .8rem 1rem; margin-bottom: .6rem; }
.oop-box h4 { margin: 0 0 .2rem 0; color: #0F2942; font-size: .96rem; } .oop-box p { margin: 0; color: #475569; font-size: .86rem; }
.receipt { background: #0F172A; color: #E2E8F0; font-family: monospace; font-size: .8rem; padding: .95rem 1.1rem; border-radius: 12px; white-space: pre-wrap; }
.chip { display: inline-block; background: #E6F4F1; color: #0F766E; font-size: .75rem; font-weight: 600; padding: .24rem .65rem; border-radius: 99px; margin: .15rem .2rem; }
.user-box { background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.16); border-radius: 11px; padding: .75rem .9rem; margin: .5rem 0 1rem 0; }
div[data-testid="stForm"] { background: #FFF; border: 1px solid #E2E8F0; border-radius: 13px; padding: 1.1rem 1.25rem; }
</style>"""
st.markdown(CSS, unsafe_allow_html=True)


# --- Small UI Helpers ---
def get_service():
    if "bank_service" not in st.session_state:
        st.session_state["bank_service"] = BankService(seed_demo=True)
    return st.session_state["bank_service"]


def hero(pill, title, subtitle):
    st.markdown(f'<div class="hero"><div class="pill">{html.escape(pill)}</div>'
                f'<h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></div>', unsafe_allow_html=True)


def kpi(label, value, sub="", tone="navy"):
    st.markdown(f'<div class="kpi kpi-{tone}"><div class="kpi-lbl">{html.escape(label)}</div>'
                f'<div class="kpi-val">{html.escape(value)}</div>'
                f'<div class="kpi-sub">{html.escape(sub)}</div></div>', unsafe_allow_html=True)


def account_card(acc, holder):
    cls = "vc-frozen" if acc.status != "Active" else f"vc-{acc.account_type.lower()}"
    dot = "● Active" if acc.status == "Active" else "■ Frozen"
    st.markdown(
        f'<div class="vcard {cls}"><div class="vc-row">'
        f'<span class="vc-badge">{html.escape(acc.account_type)} Account</span>'
        f'<span class="vc-badge">{dot}</span></div>'
        f'<div class="vc-bal">{html.escape(format_currency(acc.balance))}</div>'
        f'<div style="font-size:.75rem;opacity:.82;">Withdrawable: {html.escape(format_currency(acc.available_balance()))}</div>'
        f'<div class="vc-foot"><span><b>{html.escape(holder)}</b></span>'
        f'<span style="font-family:monospace;font-weight:700;">{html.escape(acc.account_number)}</span></div></div>',
        unsafe_allow_html=True,
    )


def acc_label(acc):
    return f"{acc.account_number} · {acc.account_type} ({format_currency(acc.balance)}) [{acc.status}]"


def tx_df(txs):
    cols = ["Transaction ID", "Date & Time", "Account", "Type", "Amount", "Balance After", "Counterparty", "Description"]
    rows = [{
        "Transaction ID": t.transaction_id, "Date & Time": t.timestamp, "Account": t.account_number,
        "Type": t.tx_type, "Amount": t.amount, "Balance After": t.balance_after,
        "Counterparty": t.counterparty_account or "—", "Description": t.description,
    } for t in txs]
    return pd.DataFrame(rows, columns=cols)


def show_tx_table(df, height=None):
    styled = df.style.format({c: format_currency for c in ("Amount", "Balance After") if c in df.columns})
    kwargs = {"width": "stretch", "hide_index": True}
    if height:
        kwargs["height"] = height
    st.dataframe(styled, **kwargs)


def show_last_receipt():
    text = st.session_state.get("last_receipt")
    if text:
        st.divider()
        st.markdown("#### Latest Transaction Receipt")
        st.markdown(f'<div class="receipt">{html.escape(text)}</div>', unsafe_allow_html=True)
        st.download_button("Download Receipt (.txt)", text,
                           f"{st.session_state.get('last_receipt_id', 'receipt')}.txt", "text/plain")


def save_receipt(tx, holder):
    st.session_state["last_receipt"] = tx.format_receipt(holder)
    st.session_state["last_receipt_id"] = tx.transaction_id


# --- Auth Screen ---
def auth_page(service):
    hero(f"OOP PYTHON PROJECT · {COURSE_NAME.upper()}", f"🏦 {BANK_NAME}",
         f"{BANK_TAGLINE} — developed by {' & '.join(GROUP_MEMBERS)}")
    left, right = st.columns([1, 1.15], gap="large")

    with left:
        st.markdown("### Banking, structured with clean OOP")
        st.write("Built with Python **Classes, Encapsulation, Abstraction, Inheritance, Polymorphism**, and **JSON file handling**.")
        chips = ["✓ Registration", "✓ Savings / Current / Student", "✓ Deposit & Withdraw", "✓ Transfers", "✓ Receipts", "✓ Admin Panel"]
        st.markdown("".join(f'<span class="chip">{c}</span>' for c in chips), unsafe_allow_html=True)
        st.markdown("#### Quick Demo Access")
        c1, c2, c3 = st.columns(3)
        for col, label, u, p in [(c1, "Haseeb (User)", "haseeb", "1234"), (c2, "Mohsin (User)", "mohsin", "1234"), (c3, "Staff Admin", "admin", "admin123")]:
            if col.button(label, width="stretch"):
                st.session_state["prefill"] = (u, p)
                st.rerun()
        st.info("**Demo Credentials:** `haseeb` / `1234` · `mohsin` / `1234` · `admin` / `admin123`")

    with right:
        t_in, t_reg = st.tabs(["Sign In", "Register New Customer"])
        pu, pp = st.session_state.get("prefill", ("", ""))
        with t_in:
            with st.form("login_form"):
                u = st.text_input("Username", value=pu, placeholder="e.g. haseeb")
                p = st.text_input("Password", value=pp, type="password")
                if st.form_submit_button("Sign In", type="primary", width="stretch"):
                    try:
                        user = service.login(u, p)
                        st.session_state.update(user_id=user.customer_id, prefill=("", ""), last_receipt=None)
                        st.rerun()
                    except BankingError as e:
                        st.error(str(e))
        with t_reg:
            with st.form("reg_form"):
                name = st.text_input("Full Name")
                c1, c2 = st.columns(2)
                ru, rp = c1.text_input("Username"), c2.text_input("Phone")
                c3, c4 = st.columns(2)
                re_mail, cnic = c3.text_input("Email"), c4.text_input("CNIC (optional)")
                c5, c6 = st.columns(2)
                pw, pw2 = c5.text_input("Password", type="password"), c6.text_input("Confirm Password", type="password")
                c7, c8 = st.columns(2)
                atype = c7.selectbox("Account Type", list(ACCOUNT_TYPES))
                dep = c8.number_input(f"Initial Deposit ({CURRENCY_CODE})", min_value=0.0, value=2000.0, step=500.0)
                if st.form_submit_button("Register & Open Account", type="primary", width="stretch"):
                    if pw != pw2:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            cust, _ = service.register(name, ru, re_mail, rp, pw, cnic, atype, dep)
                            st.session_state["user_id"] = cust.customer_id
                            st.rerun()
                        except BankingError as e:
                            st.error(str(e))


# --- Authenticated Pages ---
def overview_page(service, user):
    hero(f"DASHBOARD · {user.customer_id}", f"Welcome back, {user.full_name}",
         "Manage your accounts, track cash flow, and perform instant transfers.")
    s = service.customer_summary(user.customer_id)
    accs = service.customer_accounts(user.customer_id)
    txs = service.customer_transactions(user.customer_id)

    for col, args in zip(st.columns(4), [
        ("Total Balance", format_currency(s["balance"]), f"Across {s['accounts']} account(s)", "navy"),
        ("Total Inflow", format_currency(s["inflow"]), "Deposits, transfers in & profit", "emerald"),
        ("Total Outflow", format_currency(s["outflow"]), "Withdrawals, transfers out & fees", "rose"),
        ("Transactions", str(s["count"]), "Recorded in JSON ledger", "navy"),
    ]):
        with col:
            kpi(*args)

    st.markdown("### Your Accounts")
    if accs:
        cols = st.columns(min(len(accs), 3))
        for i, a in enumerate(accs):
            with cols[i % 3]:
                account_card(a, user.full_name)
    else:
        st.info("No accounts yet. Open one in **My Accounts**.")

    st.markdown("### Activity Insights")
    c_chart, c_tbl = st.columns([1.05, 1.35], gap="large")
    with c_chart:
        st.markdown("**Cash Flow by Type**")
        if txs:
            grouped = tx_df(txs).groupby("Type", as_index=False)["Amount"].sum()
            colors = alt.Scale(domain=["Deposit", "Transfer In", "Profit", "Withdrawal", "Transfer Out", "Fee"],
                               range=["#059669", "#0D9488", "#10B981", "#E11D48", "#F97316", "#64748B"])
            chart = alt.Chart(grouped).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
                x=alt.X("Type:N", sort="-y", title=None, axis=alt.Axis(labelAngle=-20)),
                y=alt.Y("Amount:Q", title=CURRENCY_CODE),
                color=alt.Color("Type:N", scale=colors, legend=None),
                tooltip=["Type", alt.Tooltip("Amount:Q", format=",.2f")],
            ).properties(height=260)
            st.altair_chart(chart, width="stretch")
        else:
            st.info("No transactions yet.")
    with c_tbl:
        st.markdown("**Recent Transactions**")
        show_tx_table(tx_df(txs[:6])[["Date & Time", "Account", "Type", "Amount", "Description"]], height=260) if txs else st.info("No transactions yet.")


def accounts_page(service, user):
    st.markdown("## My Accounts & Balance Inquiry")
    accs = service.customer_accounts(user.customer_id)
    cols = st.columns(2, gap="large")
    for i, a in enumerate(accs):
        with cols[i % 2]:
            account_card(a, user.full_name)
            with st.expander(f"Policy & Balance Slip — {a.account_number}"):
                st.dataframe(pd.DataFrame(a.get_policy_summary().items(), columns=["Rule", "Value"]), width="stretch", hide_index=True)
                slip = (f"SUMMIT BANK — BALANCE INQUIRY\nHolder: {user.full_name}\nAccount: {a.account_number} ({a.account_type})\n"
                        f"Status: {a.status}\nBalance: {format_currency(a.balance)}\nWithdrawable: {format_currency(a.available_balance())}\n")
                st.download_button("Download Balance Slip", slip, f"balance_{a.account_number}.txt", "text/plain", key=f"s_{a.account_number}")

    st.divider()
    st.markdown("### Open a New Account")
    with st.form("open_acc"):
        c1, c2 = st.columns(2)
        atype = c1.selectbox("Account Type", list(ACCOUNT_TYPES))
        dep = c2.number_input(f"Initial Deposit ({CURRENCY_CODE})", min_value=0.0, value=1000.0, step=500.0)
        st.caption("Savings: 8.5% profit, Rs. 1,000 min · Current: Rs. 25,000 overdraft, Rs. 250 fee · Student: 5% profit, zero fee.")
        if st.form_submit_button("Create Account", type="primary"):
            try:
                acc = service.create_account(user.customer_id, atype, dep)
                st.success(f"Opened {acc.account_type} Account **{acc.account_number}** ({format_currency(acc.balance)}).")
                st.rerun()
            except BankingError as e:
                st.error(str(e))


def deposit_withdraw_page(service, user):
    st.markdown("## Deposit & Withdraw Funds")
    accs = service.customer_accounts(user.customer_id)
    if not accs:
        return st.warning("Open an account first from **My Accounts**.")
    acc_map = {acc_label(a): a for a in accs}
    t_dep, t_wd = st.tabs(["Deposit Money", "Withdraw Money"])
    for tab, is_dep in [(t_dep, True), (t_wd, False)]:
        tag = "dep" if is_dep else "wd"
        with tab:
            cols = st.columns(4)
            for col, amt in zip(cols, [1000, 5000, 10000, 25000]):
                if col.button(f"{'+ ' if is_dep else ''}{amt:,}", key=f"{tag}_{amt}", width="stretch"):
                    st.session_state[f"{tag}_amt"] = float(amt)
            with st.form(f"{tag}_form"):
                acc = acc_map[st.selectbox("Select Account", list(acc_map), key=f"{tag}_sel")]
                amt = st.number_input(f"Amount ({CURRENCY_CODE})", min_value=0.0,
                                      value=float(st.session_state.get(f"{tag}_amt", 5000 if is_dep else 2000)), step=500.0)
                note = st.text_input("Reference / Note", value="Cash deposit" if is_dep else "ATM cash withdrawal")
                info = (f"Projected balance: **{format_currency(acc.balance + amt)}**" if is_dep
                        else f"Available to withdraw: **{format_currency(acc.available_balance())}**")
                st.caption(info)
                if st.form_submit_button(f"Confirm {'Deposit' if is_dep else 'Withdrawal'}", type="primary"):
                    try:
                        tx = (service.deposit if is_dep else service.withdraw)(acc.account_number, amt, note)
                        save_receipt(tx, user.full_name)
                        st.success(f"{'Deposited' if is_dep else 'Withdrew'} {format_currency(tx.amount)}. New balance: {format_currency(tx.balance_after)}.")
                        st.rerun()
                    except BankingError as e:
                        st.error(str(e))
    show_last_receipt()


def transfer_page(service, user):
    st.markdown("## Money Transfer")
    my_accs = service.customer_accounts(user.customer_id)
    if not my_accs:
        return st.warning("Open an account first from **My Accounts**.")
    my_map = {acc_label(a): a for a in my_accs}
    mode = st.radio("Destination", ["To another registered account", "Between my own accounts"], horizontal=True)

    with st.form("transfer_form"):
        src = my_map[st.selectbox("From Account", list(my_map))]
        if mode == "Between my own accounts":
            targets = {acc_label(a): a.account_number for a in my_accs if a.account_number != src.account_number}
            dst_no = targets[st.selectbox("To Account", list(targets))] if targets else ""
            if not targets:
                st.info("Open a second account to transfer between your own accounts.")
        else:
            others = {f"{a.account_number} — {service.holder_name(a.account_number)} ({a.account_type})": a.account_number
                      for a in service.accounts.values() if a.account_number != src.account_number}
            c1, c2 = st.columns([1.2, 1])
            pick = c1.selectbox("Quick Pick Recipient", ["Manual entry"] + list(others))
            manual = c2.text_input("Or Enter Account Number", placeholder="SM-1002-3001")
            dst_no = manual.strip().upper() if pick == "Manual entry" else others[pick]
        amt = st.number_input(f"Transfer Amount ({CURRENCY_CODE})", min_value=0.0, value=2500.0, step=500.0)
        note = st.text_input("Transfer Note (optional)")
        st.caption(f"Source withdrawable: **{format_currency(src.available_balance())}**")
        if st.form_submit_button("Send Money", type="primary"):
            try:
                tx_out, _ = service.transfer(src.account_number, dst_no, amt, note)
                save_receipt(tx_out, user.full_name)
                st.success(f"Transferred {format_currency(tx_out.amount)} to {dst_no}.")
                st.rerun()
            except BankingError as e:
                st.error(str(e))
    show_last_receipt()


def history_page(service, user):
    st.markdown("## Transaction History")
    df = tx_df(service.customer_transactions(user.customer_id))
    if df.empty:
        return st.info("No transactions yet.")
    accs = [a.account_number for a in service.customer_accounts(user.customer_id)]
    c1, c2, c3 = st.columns(3)
    fa = c1.selectbox("Account", ["All"] + accs)
    ft = c2.selectbox("Type", ["All"] + sorted(df["Type"].unique()))
    q = c3.text_input("Search", placeholder="ATM, transfer, TXN-...")
    if fa != "All":
        df = df[df["Account"] == fa]
    if ft != "All":
        df = df[df["Type"] == ft]
    if q.strip():
        df = df[df.apply(lambda r: q.lower() in f"{r['Transaction ID']} {r['Description']} {r['Counterparty']}".lower(), axis=1)]

    k1, k2, k3 = st.columns(3)
    with k1: kpi("Matching", str(len(df)), "Filtered entries")
    with k2: kpi("Total Credits", format_currency(df[df["Type"].isin(["Deposit", "Transfer In", "Profit"])]["Amount"].sum()), "Incoming", "emerald")
    with k3: kpi("Total Debits", format_currency(df[df["Type"].isin(["Withdrawal", "Transfer Out", "Fee"])]["Amount"].sum()), "Outgoing", "rose")
    show_tx_table(df)
    st.download_button("Export CSV", df.to_csv(index=False).encode(), f"{user.username}_transactions.csv", "text/csv")


def profile_oop_page(service, user):
    st.markdown("## Profile & OOP Concepts Lab")
    t_prof, t_oop = st.tabs(["My Profile & Security", "OOP Concepts Explorer"])
    with t_prof:
        c1, c2 = st.columns(2, gap="large")
        with c1:
            with st.form("prof_form"):
                name, mail = st.text_input("Full Name", user.full_name), st.text_input("Email", user.email)
                phone, cnic = st.text_input("Phone", user.phone), st.text_input("CNIC", user.cnic)
                if st.form_submit_button("Save Changes", type="primary"):
                    try:
                        service.update_profile(user.customer_id, name, mail, phone, cnic)
                        st.success("Profile updated.")
                        st.rerun()
                    except BankingError as e:
                        st.error(str(e))
        with c2:
            with st.form("pw_form"):
                old = st.text_input("Current Password", type="password")
                new, conf = st.text_input("New Password", type="password"), st.text_input("Confirm New Password", type="password")
                if st.form_submit_button("Update Password", type="primary"):
                    if new != conf:
                        st.error("Passwords do not match.")
                    else:
                        try:
                            service.change_password(user.customer_id, old, new)
                            st.success("Password updated.")
                        except BankingError as e:
                            st.error(str(e))
    with t_oop:
        for title, body in [
            ("1. Classes & Objects", "Customer, Transaction, BankAccount, SavingsAccount, CurrentAccount, StudentAccount, JSONStorage, BankService."),
            ("2. Encapsulation", "Protected fields (_balance, _password_hash) controlled via @property getters and validated setters."),
            ("3. Abstraction", "BankAccount(ABC) defines abstract methods: withdraw(), apply_monthly_adjustment(), get_policy_summary()."),
            ("4. Inheritance", "SavingsAccount, CurrentAccount, and StudentAccount extend BankAccount using super().__init__()."),
            ("5. Polymorphism", "withdraw() and apply_monthly_adjustment() behave differently per account subclass."),
            ("6. File Handling", "JSONStorage saves objects into data/customers.json, data/accounts.json, and data/transactions.json."),
        ]:
            st.markdown(f'<div class="oop-box"><h4>{title}</h4><p>{body}</p></div>', unsafe_allow_html=True)
        demo = [SavingsAccount("DEMO-SAV", "D", 10000), CurrentAccount("DEMO-CUR", "D", 10000), StudentAccount("DEMO-STU", "D", 10000)]
        rows = [{"Subclass": type(o).__name__, "Type": o.account_type, **o.get_policy_summary(),
                 "Withdrawable (Rs. 10,000)": format_currency(o.available_balance())} for o in demo]
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def admin_page(service):
    hero("ADMIN / STAFF PORTAL", "Bank Operations & Controls",
         "Monitor customers, freeze/unfreeze accounts, run polymorphic monthly cycles, and export the ledger.")
    s = service.bank_summary()
    for col, args in zip(st.columns(4), [
        ("Customers", str(s["customers"]), "Registered profiles", "navy"),
        ("Total Accounts", str(s["accounts"]), f"{s['active']} active", "navy"),
        ("Total Holdings", format_currency(s["holdings"]), "Combined balances", "emerald"),
        ("Ledger Entries", str(s["count"]), "All transactions", "navy"),
    ]):
        with col:
            kpi(*args)

    accs = list(service.accounts.values())
    c_chart, c_ops = st.columns([1.2, 1], gap="large")
    with c_chart:
        st.markdown("### Balances by Account Type")
        grp = pd.DataFrame([{"Type": a.account_type, "Balance": a.balance} for a in accs]).groupby("Type", as_index=False)["Balance"].sum()
        colors = alt.Scale(domain=["Savings", "Current", "Student"], range=["#0D9488", "#1E4976", "#6366F1"])
        st.altair_chart(alt.Chart(grp).mark_bar(cornerRadiusTopLeft=8, cornerRadiusTopRight=8).encode(
            x=alt.X("Type:N", title=None), y=alt.Y("Balance:Q", title=CURRENCY_CODE),
            color=alt.Color("Type:N", scale=colors, legend=None), tooltip=["Type", alt.Tooltip("Balance:Q", format=",.2f")],
        ).properties(height=240), width="stretch")
    with c_ops:
        st.markdown("### Polymorphic Monthly Cycle")
        st.write("Calls `account.apply_monthly_adjustment()` on every active account: credits profit on Savings/Student and charges fee on Current.")
        if st.button("Run Monthly Cycle Now", type="primary", width="stretch"):
            st.success(f"Applied adjustments to **{len(service.run_monthly_cycle())}** account(s).")
            st.rerun()
        st.divider()
        ok = st.checkbox("Confirm reset of all JSON data to starter demo records")
        if st.button("Reset Demo Data", disabled=not ok, width="stretch"):
            service.reset_demo()
            st.rerun()

    st.markdown("### Manage Accounts")
    adf = pd.DataFrame([{"Account": a.account_number, "Holder": service.holder_name(a.account_number),
                         "Type": a.account_type, "Balance": a.balance, "Status": a.status} for a in accs])
    st.dataframe(adf.style.format({"Balance": format_currency}), width="stretch", hide_index=True)
    with st.form("status_form"):
        c1, c2, c3 = st.columns([2, 1.2, 1])
        target = c1.selectbox("Account", [a.account_number for a in accs], format_func=lambda n: f"{n} — {service.holder_name(n)}")
        status = c2.selectbox("New Status", ["Active", "Frozen"])
        c3.markdown("<div style='height:1.7rem'></div>", unsafe_allow_html=True)
        if c3.form_submit_button("Update", type="primary", width="stretch"):
            service.set_status(target, status)
            st.rerun()

    t_cust, t_led = st.tabs(["Customer Directory", "Full Transaction Ledger"])
    with t_cust:
        cdf = pd.DataFrame([{"ID": c.customer_id, "Name": c.full_name, "Username": c.username, "Email": c.email,
                             "Phone": c.phone, "Role": c.role.title(), "Accounts": len(service.customer_accounts(c.customer_id))}
                            for c in service.customers.values()])
        st.dataframe(cdf, width="stretch", hide_index=True)
    with t_led:
        ldf = tx_df(service.all_transactions())
        show_tx_table(ldf)
        st.download_button("Export Full Ledger CSV", ldf.to_csv(index=False).encode(), "summit_bank_ledger.csv", "text/csv")


# --- Router ---
def main():
    service = get_service()
    uid = st.session_state.get("user_id")
    if not uid or uid not in service.customers:
        st.session_state["user_id"] = None
        return auth_page(service)

    user = service.get_customer(uid)
    routes = {
        **({"Admin Panel": lambda: admin_page(service)} if user.role == "admin" else {}),
        "Overview": lambda: overview_page(service, user),
        "My Accounts": lambda: accounts_page(service, user),
        "Deposit & Withdraw": lambda: deposit_withdraw_page(service, user),
        "Money Transfer": lambda: transfer_page(service, user),
        "Transaction History": lambda: history_page(service, user),
        "Profile & OOP Lab": lambda: profile_oop_page(service, user),
    }
    with st.sidebar:
        st.markdown(f'<h3 style="color:#FFF;margin:0;">🏦 {html.escape(BANK_NAME)}</h3>'
                    f'<small>OOP Bank Management System</small>'
                    f'<div class="user-box"><b>{html.escape(user.full_name)}</b><br/>'
                    f'<small>{html.escape(user.role.upper())} · @{html.escape(user.username)}</small></div>', unsafe_allow_html=True)
        choice = st.radio("Navigation", list(routes), label_visibility="collapsed")
        st.divider()
        st.caption(f"Team: {', '.join(GROUP_MEMBERS)}")
        if st.button("Sign Out", width="stretch"):
            st.session_state.update(user_id=None, last_receipt=None)
            st.rerun()
    routes[choice]()


if __name__ == "__main__":
    main()
