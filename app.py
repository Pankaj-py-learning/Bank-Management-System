import html
import json
import random
import string

import streamlit as st

DATA_FILE = "data.json"


# ----------------------------------------------------------------------
# Backend (same logic and data keys: "Phone", "accountNo")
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
            st.warning(f"Could not read {self.filename}: {err}\n\nStarting with empty data.")
            return []

    def _update(self):
        with open(self.filename, "w") as fs:
            fs.write(json.dumps(self.data))

    def _generate_account(self):
        existing = {u.get("accountNo") for u in self.data}
        while True:
            digit = random.choices(string.digits, k=3)
            alpha = random.choices(string.ascii_letters, k=2)
            special = random.choices("!@#$%^&*()_", k=1)
            acc = digit + alpha + special
            random.shuffle(acc)
            acc = "".join(acc)
            if acc not in existing:
                return acc

    def find_user(self, account_no, pin):
        for u in self.data:
            if u.get("accountNo") == account_no and str(u.get("pin")) == str(pin):
                return u
        return None

    def create_account(self, name, age, phone, email, pin):
        info = {
            "name": name,
            "age": age,
            "Phone": phone,
            "email": email,
            "pin": pin,
            "accountNo": self._generate_account(),
            "balance": 0,
        }
        self.data.append(info)
        self._update()
        return info

    def deposit(self, user, amount):
        user["balance"] += amount
        self._update()

    def withdraw(self, user, amount):
        user["balance"] -= amount
        self._update()

    def update_details(self, user, changes):
        user.update(changes)
        self._update()

    def delete(self, user):
        self.data.remove(user)
        self._update()


# ----------------------------------------------------------------------
# Style: black and gold
# ----------------------------------------------------------------------
CSS = """
<style>
.stApp, [data-testid="stHeader"] { background:#000; color:#f2ead3; }
[data-testid="stSidebar"] { background:#0a0a0a; border-right:1px solid #3a2f12; }
h1, h2, h3 { color:#e6c35c !important; font-family:Georgia, serif; }
p, label, [data-testid="stWidgetLabel"] p, [data-testid="stSidebar"] * { color:#f2ead3 !important; }
[data-testid="stHeader"] button, [data-testid="stSidebarCollapsedControl"] * { color:#e6c35c !important; }

[data-testid="stForm"] {
    background:linear-gradient(145deg,#111,#070707);
    border:1px solid #4a3b14; border-radius:16px; padding:1.4rem;
}
[data-baseweb="input"], [data-baseweb="base-input"] {
    background:#151515 !important; border-color:#4a3b14 !important;
}
input { color:#fff !important; -webkit-text-fill-color:#fff !important; caret-color:#e6c35c; }
input::placeholder { color:#777 !important; -webkit-text-fill-color:#777 !important; }

[data-testid="stFormSubmitButton"] button {
    width:100%; border:0; border-radius:10px; min-height:2.9rem;
    background:linear-gradient(135deg,#8c6a1c,#f5d77a,#b88a28);
}
[data-testid="stFormSubmitButton"] button p { color:#000 !important; font-weight:700; }
[data-testid="stFormSubmitButton"] button:hover { filter:brightness(1.12); }

.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; }
.card {
    background:linear-gradient(145deg,#141414,#080808);
    border:1px solid #4a3b14; border-radius:16px; padding:1.1rem; margin-bottom:6px;
    overflow-wrap:anywhere;
}
.card small { color:#a8975f; text-transform:uppercase; letter-spacing:1px; }
.card div { color:#f5d77a; font-size:1.25rem; margin-top:6px; }
code, pre { background:#151515 !important; color:#f5d77a !important; }
</style>
"""


def cards(items):
    """items = list of (label, value). Values are escaped before display."""
    body = "".join(
        f'<div class="card"><small>{html.escape(str(k))}</small>'
        f'<div>{html.escape(str(v))}</div></div>'
        for k, v in items
    )
    st.markdown(f'<div class="grid">{body}</div>', unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------
def valid_pin(pin):
    # PINs are saved as int, so a leading 0 would be lost and login would fail
    return pin.isdecimal() and len(pin) == 4 and not pin.startswith("0")


def login_fields(pin_label="PIN"):
    acc = st.text_input("Account Number")
    pin = st.text_input(pin_label, type="password", max_chars=4)
    return acc, pin


def login(bank, acc, pin):
    acc, pin = acc.strip(), pin.strip()
    if not acc or not pin:
        st.error("Enter account number and PIN.")
        return None
    user = bank.find_user(acc, pin)
    if user is None:
        st.error("No such user exists.")
    return user


def parse_amount(text):
    try:
        amount = int(text.strip())
    except ValueError:
        st.error("Amount must be a whole number.")
        return None
    if amount <= 0:
        st.error("Amount must be greater than 0.")
        return None
    return amount


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------
def home_page(bank):
    st.header("Welcome")
    st.write("Choose a service from the sidebar.")
    cards([
        ("Create", "Open a new account"),
        ("Deposit", "Up to 10,000 at a time"),
        ("Withdraw", "From your balance"),
        ("Details", "View your account"),
        ("Update", "Edit your information"),
        ("Delete", "Close your account"),
    ])


def create_page(bank):
    st.header("Create Account")
    with st.form("create"):
        name = st.text_input("Name").strip()
        age = st.text_input("Age").strip()
        phone = st.text_input("Contact number").strip()
        email = st.text_input("Email ID").strip()
        pin = st.text_input("4-digit PIN (cannot start with 0)", type="password", max_chars=4).strip()
        submitted = st.form_submit_button("Create Account")

    if not submitted:
        return
    if not name:
        st.error("Name is required.")
    elif not age.isdecimal():
        st.error("Age must be a number.")
    elif int(age) < 18:
        st.error("Bank account cannot be created (must be 18 or above).")
    elif not phone.isdecimal():
        st.error("Contact number must be digits only.")
    elif "@" not in email:
        st.error("Enter a valid email.")
    elif not valid_pin(pin):
        st.error("PIN must be exactly 4 digits and cannot start with 0.")
    else:
        info = bank.create_account(name, int(age), int(phone), email, int(pin))
        st.success("Bank account created successfully.")
        st.write("Your account number (save it now):")
        st.code(info["accountNo"], language=None)
        cards([("Name", info["name"]), ("Balance", info["balance"])])


def deposit_page(bank):
    st.header("Deposit")
    with st.form("deposit"):
        acc, pin = login_fields()
        amount_text = st.text_input("Amount (max 10000)")
        submitted = st.form_submit_button("Deposit")

    if not submitted:
        return
    user = login(bank, acc, pin)
    if not user:
        return
    amount = parse_amount(amount_text)
    if amount is None:
        return
    if amount > 10000:
        st.error("Sorry, the amount is too much to deposit (max 10000).")
        return
    bank.deposit(user, amount)
    st.success("Amount deposited successfully.")
    cards([("New balance", user["balance"])])


def withdraw_page(bank):
    st.header("Withdraw")
    with st.form("withdraw"):
        acc, pin = login_fields()
        amount_text = st.text_input("Amount")
        submitted = st.form_submit_button("Withdraw")

    if not submitted:
        return
    user = login(bank, acc, pin)
    if not user:
        return
    amount = parse_amount(amount_text)
    if amount is None:
        return
    if user["balance"] < amount:
        st.error("Insufficient funds.")
        return
    bank.withdraw(user, amount)
    st.success("Amount withdrawn successfully.")
    cards([("New balance", user["balance"])])


def details_page(bank):
    st.header("Account Details")
    with st.form("details"):
        acc, pin = login_fields()
        submitted = st.form_submit_button("Show Details")

    if not submitted:
        return
    user = login(bank, acc, pin)
    if user:
        cards([(k, "****" if k == "pin" else v) for k, v in user.items()])


def update_page(bank):
    st.header("Update Details")
    st.caption("Leave a field empty if there is no change. Account number and balance cannot be changed.")
    with st.form("update"):
        acc, pin = login_fields("Current PIN")
        name = st.text_input("New Name").strip()
        age = st.text_input("New Age").strip()
        email = st.text_input("New Email").strip()
        new_pin = st.text_input("New PIN", type="password", max_chars=4).strip()
        phone = st.text_input("New Contact").strip()
        submitted = st.form_submit_button("Update")

    if not submitted:
        return
    user = login(bank, acc, pin)
    if not user:
        return

    changes = {}
    if name:
        changes["name"] = name
    if age:
        if not age.isdecimal() or int(age) < 18:
            st.error("Age must be a number, 18 or above.")
            return
        changes["age"] = int(age)
    if email:
        if "@" not in email:
            st.error("Enter a valid email.")
            return
        changes["email"] = email
    if new_pin:
        if not valid_pin(new_pin):
            st.error("New PIN must be exactly 4 digits and cannot start with 0.")
            return
        changes["pin"] = int(new_pin)
    if phone:
        if not phone.isdecimal():
            st.error("Contact must be digits only.")
            return
        changes["Phone"] = int(phone)

    if not changes:
        st.info("Nothing to update.")
        return
    bank.update_details(user, changes)
    st.success("Details got updated successfully.")


def delete_page(bank):
    st.header("Delete Account")
    with st.form("delete", clear_on_submit=True):
        acc, pin = login_fields()
        confirm = st.checkbox("I really want to delete my account")
        submitted = st.form_submit_button("Delete Account")

    if not submitted:
        return
    user = login(bank, acc, pin)
    if not user:
        return
    if not confirm:
        st.warning("Tick the confirmation box, then enter your details again.")
        return
    bank.delete(user)
    st.success("User account deleted successfully.")


# ----------------------------------------------------------------------
# App
# ----------------------------------------------------------------------
PAGES = {
    "🏛️ Home": home_page,
    "✨ Create Account": create_page,
    "💰 Deposit": deposit_page,
    "💸 Withdraw": withdraw_page,
    "📄 Details": details_page,
    "✏️ Update": update_page,
    "🗑️ Delete": delete_page,
}


def main():
    st.set_page_config(page_title="Private Bank", page_icon="🏦", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)
    st.title("🏦 Bank Management System")
    st.sidebar.title("Private Banking")
    choice = st.sidebar.radio("Menu", list(PAGES))
    PAGES[choice](Bank())


main()