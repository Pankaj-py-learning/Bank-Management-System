"""Aurum Private Bank: a Streamlit UI on top of the Bank class in main.py.

Keep app.py and main.py in the same folder, then run:
python -m streamlit run app.py --theme.base dark --theme.primaryColor "#D4AF37"
"""
import ast
import html
import json
import os
from pathlib import Path

import streamlit as st

FOLDER = Path(__file__).resolve().parent


# ========================== BACKEND BRIDGE ==========================
def load_backend():
    """Load the Bank class from main.py without running its console menu."""
    os.chdir(FOLDER)  # main.py reads "data.json" from the current folder
    data_file = FOLDER / "data.json"
    if not data_file.exists() or not data_file.read_text().strip():
        data_file.write_text("[]")

    tree = ast.parse((FOLDER / "main.py").read_text(encoding="utf-8"))
    tree.body = [node for node in tree.body
                 if isinstance(node, (ast.Import, ast.ImportFrom, ast.ClassDef))]
    namespace = {"__name__": "bank_backend"}
    exec(compile(tree, "main.py", "exec"), namespace)
    return namespace


def run(method_name, *answers):
    """Call a Bank method, answering its input() calls and capturing print()."""
    replies = iter(str(a) for a in answers)
    output = []
    backend["input"] = lambda prompt="": next(replies)
    backend["print"] = lambda *args, **kwargs: output.append(" ".join(map(str, args)))
    getattr(Bank(), method_name)()
    return "\n".join(output)


def find_user(account_no, pin):
    """Check the login first, because main.py crashes on a wrong one."""
    if not is_number(pin):
        return None
    for user in Bank.data:
        if user["accountNo"] == account_no and user["pin"] == int(pin):
            return user
    return None


# ============================== HELPERS =============================
def is_number(text):
    return text.isascii() and text.isdigit()


def valid_pin(pin):
    # main.py stores the PIN as a number, so it cannot start with 0
    return is_number(pin) and len(pin) == 4 and pin[0] != "0"


def money(value):
    return f"₹{value:,}"


def header(eyebrow, title):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>'
                f'<div class="title">{title}</div><div class="rule"></div>',
                unsafe_allow_html=True)


def stat(column, label, value):
    column.markdown(f'<div class="card"><div class="label">{label}</div>'
                    f'<div class="value">{value}</div></div>', unsafe_allow_html=True)


def login_fields():
    left, right = st.columns(2)
    account_no = left.text_input("Account number").strip()
    pin = right.text_input("PIN", type="password", max_chars=10)
    return account_no, pin


def wrong_login():
    st.error("Wrong account number or PIN.")


# =============================== STYLE ==============================
st.set_page_config(page_title="Aurum Private Bank",
                   page_icon=":material/diamond:", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;700&family=Inter:wght@300;400;600&display=swap');

.stApp, [data-testid="stHeader"] { background:#000; }
.stApp p, .stApp label, .stApp input, .stApp button { font-family:'Inter',sans-serif; }
.stApp p, .stApp label { color:#EDE6D3; }
[data-testid="stIconMaterial"], span[role="img"][aria-label$="icon"] { color:#D4AF37 !important; }

/* sidebar */
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0d0b06,#000);
    border-right:1px solid rgba(212,175,55,.35); }
[data-testid="stSidebar"] [role="radiogroup"] { gap:6px; }
[data-testid="stSidebar"] [role="radiogroup"] label { width:100%; padding:10px 14px;
    border:1px solid transparent; border-radius:10px; transition:.25s; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { border-color:rgba(212,175,55,.5); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background:rgba(212,175,55,.14); border-color:#D4AF37; }
.brand { font-family:'Playfair Display',serif; font-size:30px; letter-spacing:6px;
    color:#D4AF37; text-align:center; }
.brand-sub { font-size:10px; letter-spacing:4px; color:#8f8777; text-align:center;
    margin-bottom:24px; }

/* headings */
.eyebrow { font-size:11px; letter-spacing:5px; text-transform:uppercase; color:#D4AF37; }
.title { font-family:'Playfair Display',serif; font-size:clamp(28px,4vw,44px); color:#FBF5E6; }
.rule { width:80px; height:2px; margin:8px 0 26px;
    background:linear-gradient(90deg,#F7E7A1,#8C6A1E); }

/* cards */
.card, [data-testid="stForm"] { background:linear-gradient(145deg,#13110b,#050505);
    border:1px solid rgba(212,175,55,.3); border-radius:18px; padding:22px;
    margin-bottom:16px; }
.card:hover { border-color:#D4AF37; box-shadow:0 0 28px rgba(212,175,55,.18); }
.label { font-size:11px; letter-spacing:3px; text-transform:uppercase; color:#8f8777; }
.value { font-family:'Playfair Display',serif; font-size:30px; color:#E9CC6B;
    overflow-wrap:anywhere; }

/* bank card on the dashboard */
.bankcard { max-width:440px; min-height:230px; border-radius:20px; padding:28px;
    margin:10px 0 20px; display:flex; flex-direction:column; justify-content:space-between;
    background:linear-gradient(125deg,#8C6A1E,#D4AF37 35%,#F7E7A1 50%,#B8902C 70%,#6E5214);
    box-shadow:0 18px 50px rgba(212,175,55,.25); }
.bankcard div { color:#1a1405; font-weight:600; letter-spacing:3px; }
.bankcard .big { font-family:'Playfair Display',serif; font-size:26px; }

/* inputs */
[data-baseweb="input"], [data-baseweb="base-input"] { background:#0c0c0c !important; }
.stApp input { color:#FBF5E6 !important; -webkit-text-fill-color:#FBF5E6; }

/* gold buttons */
[data-testid="stFormSubmitButton"] button, [data-testid="stNumberInput"] button:hover {
    background:linear-gradient(120deg,#8C6A1E,#D4AF37,#F7E7A1,#D4AF37); border:none; }
[data-testid="stFormSubmitButton"] button { width:100%; border-radius:12px;
    padding:12px; background-size:200% 100%; transition:.4s; }
[data-testid="stFormSubmitButton"] button:hover { background-position:100% 0;
    box-shadow:0 0 24px rgba(212,175,55,.45); }
[data-testid="stFormSubmitButton"] button p,
[data-testid="stFormSubmitButton"] button [data-testid="stIconMaterial"] {
    color:#120e03 !important; font-weight:600; letter-spacing:1px; }
</style>
""", unsafe_allow_html=True)

try:
    backend = load_backend()
    Bank = backend["Bank"]
except FileNotFoundError:
    st.error("main.py was not found. Put it in the same folder as app.py.")
    st.stop()
except json.JSONDecodeError:
    st.error("data.json is damaged. Please fix it before using the app.")
    st.stop()

# ============================== SIDEBAR =============================
PAGES = {
    ":material/diamond: Dashboard": "home",
    ":material/person_add: Open Account": "create",
    ":material/savings: Deposit": "deposit",
    ":material/payments: Withdraw": "withdraw",
    ":material/account_circle: My Portfolio": "details",
    ":material/edit: Update Profile": "update",
    ":material/delete: Close Account": "delete",
}

with st.sidebar:
    st.markdown('<div class="brand">AURUM</div>'
                '<div class="brand-sub">PRIVATE BANKING</div>', unsafe_allow_html=True)
    page = PAGES[st.radio("Menu", list(PAGES), label_visibility="collapsed")]

# =============================== PAGES ==============================
if page == "home":
    header("Private Banking", "Wealth, handled with distinction")
    c1, c2, c3 = st.columns(3)
    stat(c1, "Client accounts", len(Bank.data))
    stat(c2, "Total holdings", money(sum(u["balance"] for u in Bank.data)))
    stat(c3, "Limit per deposit", money(10000))
    left, right = st.columns([1.2, 1])
    left.markdown('<div class="bankcard"><div class="big">AURUM</div>'
                  '<div>••••&nbsp;&nbsp;••••&nbsp;&nbsp;••••</div>'
                  '<div>PRIVATE RESERVE</div></div>', unsafe_allow_html=True)
    right.markdown('<div class="card"><div class="label">Your concierge</div>'
                   '<p>Open an account, move funds or manage your profile '
                   'from the menu on the left.</p></div>', unsafe_allow_html=True)

elif page == "create":
    header("Membership", "Open an account")
    with st.form("create"):
        left, right = st.columns(2)
        name = left.text_input("Full name").strip()
        age = right.number_input("Age", min_value=1, max_value=120, value=18)
        phone = left.text_input("Contact number", max_chars=15)
        email = right.text_input("Email").strip()
        pin = st.text_input("4-digit PIN (cannot start with 0)", type="password", max_chars=4)
        submit = st.form_submit_button("Open account", icon=":material/person_add:")
    if submit:
        if not name or not email or not is_number(phone):
            st.error("Enter a name, an email and a numeric contact number.")
        elif age < 18:
            st.error("You must be at least 18 years old.")
        elif not valid_pin(pin):
            st.error("PIN must be 4 digits and cannot start with 0.")
        else:
            # order matches the input() calls in CreateAccount
            run("CreateAccount", name, int(age), phone, email, pin)
            st.success("Welcome to Aurum. Save your account number:")
            st.code(Bank.data[-1]["accountNo"], language=None)

elif page in ("deposit", "withdraw"):
    depositing = page == "deposit"
    title = "Deposit funds" if depositing else "Withdraw funds"
    icon = ":material/savings:" if depositing else ":material/payments:"
    header("Transactions", title)
    with st.form(page):
        account_no, pin = login_fields()
        amount = st.number_input("Amount (₹)", min_value=1, step=100,
                                 max_value=10000 if depositing else None)
        submit = st.form_submit_button(title, icon=icon)
    if submit:
        if find_user(account_no, pin) is None:
            wrong_login()
        else:
            method = "DepositeMoney" if depositing else "WithdrawMoney"
            message = run(method, account_no, pin, int(amount))
            if "succesfully" in message:  # spelling used in main.py
                st.success("Transaction completed.")
                stat(st, "Available balance", money(find_user(account_no, pin)["balance"]))
            else:
                st.error(message)

elif page == "details":
    header("Portfolio", "Your account")
    with st.form("details"):
        account_no, pin = login_fields()
        submit = st.form_submit_button("View portfolio", icon=":material/search:")
    if submit:
        if find_user(account_no, pin) is None:
            wrong_login()
        else:
            lines = run("ShowDetails", account_no, pin).splitlines()
            details = dict(line.split(" : ", 1) for line in lines if " : " in line)
            details.pop("pin", None)  # never show the PIN on screen
            columns = st.columns(2)
            for i, (key, value) in enumerate(details.items()):
                label = {"accountNo": "Account number"}.get(key, key.title())
                shown = money(int(value)) if key == "balance" else html.escape(value)
                stat(columns[i % 2], label, shown)

elif page == "update":
    header("Profile", "Update your details")
    with st.form("update"):
        account_no, pin = login_fields()
        st.caption("Leave a field empty to keep it unchanged.")
        left, right = st.columns(2)
        name = left.text_input("New name").strip()
        age = right.text_input("New age", max_chars=3)
        email = left.text_input("New email").strip()
        phone = right.text_input("New contact number", max_chars=15)
        new_pin = st.text_input("New PIN", type="password", max_chars=4)
        submit = st.form_submit_button("Save changes", icon=":material/save:")
    if submit:
        if find_user(account_no, pin) is None:
            wrong_login()
        elif not any([name, age, email, phone, new_pin]):
            st.warning("Nothing to update.")
        elif age and not (is_number(age) and 18 <= int(age) <= 120):
            st.error("Age must be a number from 18 to 120.")
        elif phone and not is_number(phone):
            st.error("Contact number must contain digits only.")
        elif new_pin and not valid_pin(new_pin):
            st.error("PIN must be 4 digits and cannot start with 0.")
        else:
            # order matches the input() calls in UpdateDetails
            run("UpdateDetails", account_no, pin, name, age, email, new_pin, phone)
            st.success("Your profile has been updated.")

elif page == "delete":
    header("Account closure", "Close your account")
    with st.form("delete"):
        account_no, pin = login_fields()
        confirm = st.checkbox("I understand that this cannot be undone")
        submit = st.form_submit_button("Close account", icon=":material/delete:")
    if submit:
        if find_user(account_no, pin) is None:
            wrong_login()
        elif not confirm:
            st.warning("Tick the confirmation box first.")
        else:
            run("DeleteUser", account_no, pin, "Y")
            st.success("Your account has been closed.")