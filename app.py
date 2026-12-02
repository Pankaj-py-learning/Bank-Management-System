import json
import os
import random
import string

import streamlit as st

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


# ----------------------------------------------------------------------
# Backend (your original logic, reading/writing the same data.json)
# ----------------------------------------------------------------------
class Bank:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename
        self.data = self._load()

    def _load(self):
        try:
            with open(self.filename, "r") as fs:
                return json.loads(fs.read())
        except FileNotFoundError:
            return []
        except Exception as err:
            st.warning(f"Could not read {self.filename}: {err}. Starting with empty data.")
            return []

    def _save(self):
        with open(self.filename, "w") as fs:
            fs.write(json.dumps(self.data))

    def _generate_accountno(self):
        existing = {u.get("accountNo.") for u in self.data}
        while True:
            digits = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()", k=2)
            acc = digits + alpha + special
            random.shuffle(acc)
            acc = "".join(acc)
            if acc not in existing:
                return acc

    def find_user(self, account_no, pin):
        for u in self.data:
            if u.get("accountNo.") == account_no and str(u.get("pin")) == str(pin):
                return u
        return None

    def create_account(self, name, age, contact, email, pin):
        info = {
            "name": name,
            "age": age,
            "contact": contact,
            "email": email,
            "pin": pin,
            "accountNo.": self._generate_accountno(),
            "balance": 0,
        }
        self.data.append(info)
        self._save()
        return info

    def deposit(self, user, amount):
        user["balance"] += amount
        self._save()

    def withdraw(self, user, amount):
        user["balance"] -= amount
        self._save()

    def update_details(self, user, changes):
        user.update(changes)
        self._save()

    def delete(self, user):
        self.data.remove(user)
        self._save()


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def valid_pin(pin: str) -> bool:
    return pin.isdigit() and len(pin) == 4


def login_fields(prefix: str, pin_label: str = "PIN"):
    acc = st.text_input("Account Number", key=f"{prefix}_acc")
    pin = st.text_input(pin_label, type="password", max_chars=4, key=f"{prefix}_pin")
    return acc.strip(), pin.strip()


def authenticate(bank: Bank, acc: str, pin: str):
    if not acc or not pin:
        st.error("Enter account number and PIN.")
        return None
    user = bank.find_user(acc, pin)
    if user is None:
        st.error("No such user exists.")
    return user


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------
def page_create(bank: Bank):
    st.subheader("Create Account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Name")
        age = st.number_input("Age", min_value=0, max_value=120, step=1, value=18)
        contact = st.text_input("Contact")
        email = st.text_input("Email ID")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create Account")

    if not submitted:
        return
    if not name.strip():
        st.error("Name is required.")
    elif age < 18:
        st.error("Bank account cannot be created (must be 18 or above).")
    elif not contact.strip().isdigit():
        st.error("Contact must be digits only.")
    elif "@" not in email:
        st.error("Enter a valid email.")
    elif not valid_pin(pin.strip()):
        st.error("PIN must be exactly 4 digits.")
    else:
        info = bank.create_account(
            name.strip(), int(age), int(contact.strip()), email.strip(), int(pin.strip())
        )
        st.success("Bank account created successfully.")
        st.info(f"Save your account number: **{info['accountNo.']}**")
        st.json({k: ("****" if k == "pin" else v) for k, v in info.items()})


def page_deposit(bank: Bank):
    st.subheader("Deposit Money")
    with st.form("deposit_form", clear_on_submit=True):
        acc, pin = login_fields("dep")
        amount = st.number_input("Amount (max 10000 per deposit)", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Deposit")

    if not submitted:
        return
    user = authenticate(bank, acc, pin)
    if not user:
        return
    if amount <= 0:
        st.error("Amount must be greater than 0.")
    elif amount > 10000:
        st.error("Sorry, too big an amount (max 10000 per deposit).")
    else:
        bank.deposit(user, int(amount))
        st.success(f"Money deposited successfully. New balance: {user['balance']}")


def page_withdraw(bank: Bank):
    st.subheader("Withdraw Money")
    with st.form("withdraw_form", clear_on_submit=True):
        acc, pin = login_fields("wd")
        amount = st.number_input("Amount", min_value=0, step=100, value=0)
        submitted = st.form_submit_button("Withdraw")

    if not submitted:
        return
    user = authenticate(bank, acc, pin)
    if not user:
        return
    if amount <= 0:
        st.error("Amount must be greater than 0.")
    elif user["balance"] < amount:
        st.error("Insufficient funds.")
    else:
        bank.withdraw(user, int(amount))
        st.success(f"Money withdrawn successfully. New balance: {user['balance']}")


def page_details(bank: Bank):
    st.subheader("Show Details")
    with st.form("details_form"):
        acc, pin = login_fields("det")
        submitted = st.form_submit_button("Show Details")

    if not submitted:
        return
    user = authenticate(bank, acc, pin)
    if not user:
        return
    st.metric("Balance", user["balance"])
    st.table({"Field": [k for k in user], "Value": ["****" if k == "pin" else str(v) for k, v in user.items()]})


def page_update(bank: Bank):
    st.subheader("Update Details")
    st.caption("Leave a field empty if there is no change. Account number and balance cannot be updated.")
    with st.form("update_form", clear_on_submit=False):
        acc, pin = login_fields("upd", "Current PIN")
        st.divider()
        name = st.text_input("New Name")
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        age = st.text_input("New Age")
        email = st.text_input("New Email")
        contact = st.text_input("New Contact")
        submitted = st.form_submit_button("Update")

    if not submitted:
        return
    user = authenticate(bank, acc, pin)
    if not user:
        return

    changes = {}
    name, new_pin, age, email, contact = (x.strip() for x in (name, new_pin, age, email, contact))
    if name:
        changes["name"] = name
    if new_pin:
        if not valid_pin(new_pin):
            return st.error("New PIN must be exactly 4 digits.")
        changes["pin"] = int(new_pin)
    if age:
        if not age.isdigit() or int(age) < 18:
            return st.error("Age must be a number, 18 or above.")
        changes["age"] = int(age)
    if email:
        if "@" not in email:
            return st.error("Enter a valid email.")
        changes["email"] = email
    if contact:
        if not contact.isdigit():
            return st.error("Contact must be digits only.")
        changes["contact"] = int(contact)

    if not changes:
        st.info("Nothing to update.")
    else:
        bank.update_details(user, changes)
        st.success("Details updated successfully.")


def page_delete(bank: Bank):
    st.subheader("Delete Account")
    with st.form("delete_form"):
        acc, pin = login_fields("del")
        confirm = st.checkbox("I really want to delete my account")
        submitted = st.form_submit_button("Delete Account")

    if not submitted:
        return
    user = authenticate(bank, acc, pin)
    if not user:
        return
    if not confirm:
        st.warning("Tick the confirmation box to delete the account.")
    else:
        bank.delete(user)
        st.success("User deleted successfully.")


# ----------------------------------------------------------------------
# App
# ----------------------------------------------------------------------
def main():
    st.set_page_config(page_title="Bank Management System", page_icon="🏦")
    st.title("🏦 Bank Management System")

    bank = Bank()  # reloaded from data.json on every interaction

    pages = {
        "Create Account": page_create,
        "Deposit Money": page_deposit,
        "Withdraw Money": page_withdraw,
        "Show Details": page_details,
        "Update Details": page_update,
        "Delete Account": page_delete,
    }
    choice = st.sidebar.radio("Menu", list(pages))
    pages[choice](bank)


main()