# NavyBank: Streamlit UI for main.py.  Run with:  streamlit run app.py
import ast
import builtins
import html
import json
import threading
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="NavyBank", page_icon="🏦", layout="wide")

st.markdown("""
<style>
.stApp {background: radial-gradient(1200px 600px at 80% -10%, #14274e 0%, #0a1128 55%);}
[data-testid="stSidebar"] {background:#0d1633; border-right:1px solid #1f2d55;}
[data-testid="stHeader"] {background:transparent;}
.hero {padding:28px 32px; border-radius:20px; margin-bottom:22px;
       background:linear-gradient(120deg,#1d4ed8,#0ea5e9);}
.hero h1 {margin:0; padding:0; font-size:clamp(1.5rem,4vw,2.2rem); color:#fff;}
.hero p {margin:6px 0 0; color:#e0f2fe;}
.grid {display:grid; gap:16px; margin-bottom:22px;
       grid-template-columns:repeat(auto-fit,minmax(210px,1fr));}
.card {background:#111c3d; border:1px solid #233464; border-radius:16px; padding:20px;
       box-shadow:0 10px 30px rgba(0,0,0,.25); overflow-wrap:anywhere;}
.card span {display:block; color:#93a4cc; font-size:.85rem;}
.card strong {display:block; margin-top:6px; font-size:1.5rem; color:#f1f5ff;}
[data-testid="stForm"] {background:#111c3d; border:1px solid #233464; border-radius:16px; padding:24px;}
.stFormSubmitButton button {background:#2563eb; color:#fff; border:0; border-radius:10px;
       width:100%; font-weight:600;}
.stFormSubmitButton button:hover {background:#3b82f6; color:#fff;}
@media (max-width:640px) {.hero {padding:20px;} [data-testid="stForm"] {padding:16px;}}
</style>
""", unsafe_allow_html=True)


# ---------- connection to main.py (runs your Bank class unchanged) ----------
BASE = Path(__file__).resolve().parent
SOURCE = BASE / "main.py"
DATA = BASE / "data.json"
LOCK = threading.Lock()  # one read/write of data.json at a time


def _open(file, *args, **kwargs):
    # main.py uses the relative path "data.json"; keep it next to this file
    return builtins.open(BASE / file, *args, **kwargs)


def load_accounts():
    if not DATA.exists():
        DATA.write_text("[]", encoding="utf-8")
    return json.loads(DATA.read_text(encoding="utf-8"))


def run(method, answers):
    """Call Bank().<method>() with the given input() answers.

    Returns the printed lines, or None if main.py found no matching account.
    """
    with LOCK:
        load_accounts()  # make sure data.json exists
        replies = iter(str(a) for a in answers)
        printed = []
        env = {
            "__name__": "bank_main",
            "input": lambda prompt="": next(replies),
            "print": lambda *a, **k: printed.append(" ".join(map(str, a))),
            "open": _open,
        }
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        tree.body = [n for n in tree.body
                     if isinstance(n, (ast.Import, ast.ImportFrom, ast.ClassDef))]
        exec(compile(tree, str(SOURCE), "exec"), env)  # reloads data.json
        try:
            getattr(env["Bank"](), method)()
        except IndexError:  # main.py does user[0] on an empty match list
            return None
        return printed


def parse_fields(lines):
    """Turn printed 'key : value' lines into a dict."""
    pairs = (line.split(":", 1) for line in lines if ":" in line)
    return {k.strip(): v.strip() for k, v in pairs}


# ---------- helpers ----------
def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def cards(items):
    body = "".join(
        f'<div class="card"><span>{html.escape(str(k))}</span>'
        f'<strong>{html.escape(str(v))}</strong></div>'
        for k, v in items)
    st.markdown(f'<div class="grid">{body}</div>', unsafe_allow_html=True)


def credentials():
    acc = st.text_input("🔑 Account number").strip()
    pin = st.text_input("🔒 PIN", type="password", max_chars=4).strip()
    return acc, pin


def number_ok(text):
    return text.isascii() and text.isdigit()


def pin_ok(pin):
    # main.py stores the PIN as int, so a leading 0 would be lost
    return len(pin) == 4 and number_ok(pin) and pin[0] != "0"


def valid_login(acc, pin):
    if acc and number_ok(pin):
        return True
    st.error("Enter your account number and numeric PIN.")
    return False


def find(acc, pin):
    return any(a["accountNo"] == acc and a["pin"] == int(pin)
               for a in load_accounts())


NOT_FOUND = "No account matches that account number and PIN."


# ---------- pages ----------
def dashboard():
    hero("🏦 NavyBank", "Your banking dashboard")
    data = load_accounts()
    total = sum(a["balance"] for a in data)
    cards([("👥 Total accounts", len(data)),
           ("💰 Total deposits", f"₹{total:,}"),
           ("📊 Average balance", f"₹{total / len(data):,.0f}" if data else "₹0")])
    st.subheader("Accounts")
    if not data:
        st.info("No accounts yet. Open one from the sidebar.")
        return
    st.dataframe(
        [{"Name": a["name"], "Account": "••••" + a["accountNo"][-2:],
          "Balance (₹)": a["balance"]} for a in data],
        use_container_width=True, hide_index=True)


def create():
    hero("➕ Open Account", "Fill in your details")
    with st.form("create"):
        left, right = st.columns(2)
        name = left.text_input("👤 Full name").strip()
        age = right.number_input("🎂 Age", 1, 120, 18)
        phone = left.text_input("📞 Contact number", max_chars=15).strip()
        email = right.text_input("✉️ Email").strip()
        pin = st.text_input("🔒 4-digit PIN (cannot start with 0)",
                            type="password", max_chars=4)
        submitted = st.form_submit_button("Create account")
    if not submitted:
        return
    if not (name and email and number_ok(phone) and pin_ok(pin)):
        st.error("Enter a name, email, numeric phone number and a valid 4-digit PIN.")
        return
    out = run("CreateAccount", [name, int(age), phone, email, pin])
    info = parse_fields(out)
    if "cannot be created" in out[0]:
        st.warning(f"main.py reported: “{out[0]}” but it still saved this record.")
    else:
        st.success(out[0])
    cards([("Account number (save this)", info["accountNo"]),
           ("Name", info["name"]), ("Balance", f"₹{info['balance']}")])


def money(title, method, label, limit):
    hero(title, "Verify your account and enter an amount")
    with st.form(method, clear_on_submit=True):
        acc, pin = credentials()
        amount = st.number_input("💵 Amount (₹)", min_value=1, max_value=limit,
                                 value=None, step=100)
        submitted = st.form_submit_button(label)
    if not submitted or not valid_login(acc, pin):
        return
    if amount is None:
        st.error("Enter an amount.")
        return
    if not find(acc, pin):
        st.error(NOT_FOUND)
        return
    out = run(method, [acc, pin, int(amount)])
    if out is None:
        st.error(NOT_FOUND)
    elif "succesfully" in out[-1]:
        st.success(out[-1])
    else:
        st.error(out[-1])


def details():
    hero("🪪 Account Details", "View your profile and balance")
    with st.form("details"):
        acc, pin = credentials()
        submitted = st.form_submit_button("Show details")
    if not submitted or not valid_login(acc, pin):
        return
    out = run("ShowDetails", [acc, pin])
    if out is None:
        st.error(NOT_FOUND)
        return
    d = parse_fields(out)
    cards([("💰 Balance", f"₹{d['balance']}"), ("👤 Name", d["name"]),
           ("🔑 Account number", d["accountNo"]), ("🎂 Age", d["age"]),
           ("📞 Phone", d["Phone"]), ("✉️ Email", d["email"])])


def update():
    hero("✏️ Update Details", "Leave a field empty to keep it unchanged")
    with st.form("update"):
        acc, pin = credentials()
        st.divider()
        name = st.text_input("👤 New name").strip()
        age = st.text_input("🎂 New age", max_chars=3).strip()
        email = st.text_input("✉️ New email").strip()
        new_pin = st.text_input("🔒 New PIN", type="password", max_chars=4).strip()
        phone = st.text_input("📞 New contact number", max_chars=15).strip()
        submitted = st.form_submit_button("Save changes")
    if not submitted or not valid_login(acc, pin):
        return
    if any(v and not number_ok(v) for v in (age, phone)) or (new_pin and not pin_ok(new_pin)):
        st.error("Age and phone must be numbers; PIN must be 4 digits, not starting with 0.")
        return
    out = run("UpdateDetails", [acc, pin, name, age, email, new_pin, phone])
    if out is None or "No such user exists" in out:
        st.error(NOT_FOUND)
    else:
        st.success(out[-1])


def delete():
    hero("🗑️ Delete Account", "This cannot be undone")
    with st.form("delete", clear_on_submit=True):
        acc, pin = credentials()
        sure = st.checkbox("I understand my account will be permanently deleted")
        submitted = st.form_submit_button("Delete account")
    if not submitted or not valid_login(acc, pin):
        return
    if not sure:
        st.warning("Tick the confirmation box first.")
        return
    out = run("DeleteUser", [acc, pin, "Y"])
    if out is None:
        st.error(NOT_FOUND)
    else:
        st.success(out[-1])


PAGES = {
    "🏠 Dashboard": dashboard,
    "➕ Open Account": create,
    "📥 Deposit": lambda: money("📥 Deposit", "DepositeMoney", "Deposit", 10000),
    "📤 Withdraw": lambda: money("📤 Withdraw", "WithdrawMoney", "Withdraw", None),
    "🪪 Details": details,
    "✏️ Update": update,
    "🗑️ Delete": delete,
}

st.sidebar.title("🏦 NavyBank")
PAGES[st.sidebar.radio("Navigation", list(PAGES), label_visibility="collapsed")]()