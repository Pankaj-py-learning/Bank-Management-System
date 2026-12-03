"""
Bank Management System - complete single-file Streamlit app.

Layout of this file
  1. Setup            imports, page config, data.json check
  2. Your Bank class  your original main.py code, unchanged
  3. Bridge           feeds the web forms into your Bank methods' input() calls
  4. User interface   the dashboard (styles, components, pages, navigation)

Install:  pip install streamlit pandas altair
Run:      streamlit run app.py
"""
from __future__ import annotations

import base64
import builtins
import contextlib
import functools
import html
import io
import json
import os
import random
import re
import string
import threading
from dataclasses import dataclass, field

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Bank Management System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CURRENCY = "₹"  # change to "$", "€", "" ... to taste

# ======================================================================
# 1. SETUP - data.json
# ======================================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")
os.chdir(BASE_DIR)  # your Bank class opens "data.json" relative to the working directory


def _read_text(path: str) -> str:
    with open(path, "r") as fs:
        return fs.read()


LOAD_ERROR = None
try:
    if not os.path.exists(DATA_FILE) or not _read_text(DATA_FILE).strip():
        with open(DATA_FILE, "w") as _fs:  # first run: start with an empty database
            _fs.write("[]")
    json.loads(_read_text(DATA_FILE))
except Exception as exc:  # e.g. corrupt data.json
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"

if LOAD_ERROR:
    st.error(
        "Could not load the bank data. Check that **data.json** is valid JSON "
        f"and matches the format used by the Bank class.\n\n`{LOAD_ERROR}`",
        icon=":material/error:",
    )
    st.stop()


# ======================================================================
# 2. YOUR ORIGINAL BANK CLASS (unchanged, from main.py)
# ======================================================================
class Bank:
    database="data.json"
    data=[]#dummy data

    with open("data.json","r") as fs:
        data=json.loads(fs.read())



    @classmethod
    def __update(cls):
        with open(cls.database,"w") as fs:
            fs.write(json.dumps(Bank.data))

    @classmethod
    def __generate_account(cls):
        digit=random.choices(string.digits,k=3)
        alpha=random.choices(string.ascii_letters,k=2)
        special=random.choices("!@#$%^&*()_",k=1)
        all=digit+alpha+special

        random.shuffle(all)
        return "".join(all)




    def CreateAccount(self):
        info={
            "name":input("Enter the name ="),
            "age":int(input("Enter your age=")),
            "Phone":int(input("Enter the contact number=")),
            "email":input("Enter your email id ="),
            "pin":int(input("Enter the pin=")),
            "accountNo":Bank.__generate_account(),
            "balance":0
               
        }
    
        if info["age"]>18 or len(str(info["pin"]))!=4:
            print("Bank account cannot be created....") 
        else:
            print("Bank account has beem created succesfully")

        for keys ,value in  info.items() :
            print(f"{keys} :{value}")
        Bank.data.append(info)
        Bank.__update()
        
    def DepositeMoney(self):
        accountno=input("Enter the account number=")
        pin  =int(input("Enter the pin="))

        user=[i for i in Bank.data if i["accountNo"]==accountno and i["pin"]==pin]

        if user==False:
            print("User do not exists")

        else:
            amount=int(input("Enter amount to be deposited ="))
            if amount>10000 or amount<0:
                print("Sorry the amount is too much to deposit")

            else:
                user[0]["balance"]+=amount
                Bank.__update()
                print("Amount deposited succesfully")


    def WithdrawMoney(self):
            accountno=input("Enter the account number=")
            pin  =int(input("Enter the pin="))
    
            user=[i for i in Bank.data if i["accountNo"]==accountno and i["pin"]==pin]
    
            if user==False:
                print("User do not exists")
    
            else:
                amount=int(input("Enter amount to withdraw ="))
                if user[0]["balance"]<amount:
                    print("Insufficient funds")
    
                else:
                    user[0]["balance"]-=amount
                    Bank.__update()
                    print("Amount withdrawn succesfully")

    def ShowDetails(self):
        accountno=input("Enter the account number=")
        pin  =int(input("Enter the pin=")) 

        # user=[i for i in Bank.data  if i["accountNo"]==accountno and i["pin"]==pin]
        # print(user)
        user=[]
        for i in Bank.data:
            if i["accountNo"]==accountno and i["pin"]==pin:
                user.append(i)
        if user==False:
            print("No such user exists")

        else:
            for  key,value in user[0].items():
                print(f"{key} : {value}")

    def UpdateDetails(self):
        accountno=input("Enter the account number=")
        pin  =int(input("Enter the pin=")) 
                
                       
        user=[]
        for i in Bank.data:
            if i["accountNo"]==accountno and i["pin"]==pin:
                    user.append(i)
        if user==[]:
            print("No such user exists")

        else:
            print("You cannot change your account number and balance")

            print("Fill the details for change or leave it empty if no change ")

            new_info={
                "name": input("Enter your new name :"),
                "age":input("Enter your new age :"),
                "email":input("Enter your updated email:"),
                "pin":input("ENter your new Pin:"),
                "Phone":input("Enter your new contact :")

            }
            if new_info["name"]=="":
                new_info["name"]=user[0]["name"]

            if new_info["age"]=="":
                new_info["age"]=user[0]["age"]

            if new_info["email"]=="":
                new_info["email"]=user[0]["email"]

            if new_info["pin"]=="":
                 new_info["pin"]=user[0]["pin"]

            if new_info["Phone"]=="":
                new_info["Phone"]=user[0]["Phone"]

            new_info["accountNo"]=user[0]["accountNo"]
            new_info["balance"]=user[0]["balance"]

            if type(new_info["age"])==str:
                new_info["age"]=int(new_info["age"])

            if type(new_info["pin"])==str:
                new_info["pin"]=int(new_info["pin"])

            if type(new_info["Phone"])==str:
                new_info["Phone"]=int(new_info["Phone"])

            for i in new_info:
                if new_info[i]==user[0][i]:
                    continue
                else:
                    user[0][i]=new_info[i]


            Bank.__update()
            print("Details got updated succesfully...")



               
    def DeleteUser(self):
        accountno=input("Enter the account number=")
        pin  =int(input("Enter the pin=")) 
        
               
        user=[]
        for i in Bank.data:
            if i["accountNo"]==accountno and i["pin"]==pin:
                user.append(i)
        if user==False:
            print("No such user exists")

        else:
            check=input("Do you really want to delete your account (Y/N)")
            if check=="N" or check=="n":
                print("Bypassed")

            else:
                Bank.data.remove(user[0])
                print("User account deleted succesfully")
                Bank.__update()


# ======================================================================
# 3. BRIDGE - connects the web forms to your Bank class
#    Your methods talk through input()/print(). The functions below feed
#    them the values typed into the forms and report what they really did.
# ======================================================================
bank = Bank()


@st.cache_resource
def _get_lock() -> threading.RLock:
    """One lock shared by every browser session (input()/print() are process-wide)."""
    return threading.RLock()


_LOCK = _get_lock()

MAX_DEPOSIT = 10000  # rule enforced by DepositeMoney (shown in the UI)


@dataclass
class Result:
    ok: bool
    message: str
    record: dict | None = None
    extra: dict = field(default_factory=dict)


def _reload() -> None:
    """Re-read data.json so each operation sees the latest saved data
    (several browser tabs/sessions can be open at once)."""
    Bank.data = json.loads(_read_text(DATA_FILE))


# ----------------------------------------------------------------------
# Running the original methods
# ----------------------------------------------------------------------
def _run(method, answers: list[str]) -> list[str]:
    """Call one of Bank's interactive methods with scripted answers.

    Returns the lines the method printed.
    """
    feed = iter(answers)
    out = io.StringIO()

    def fake_input(prompt: object = "") -> str:
        try:
            return next(feed)
        except StopIteration:  # the method asked for more than we planned for
            raise RuntimeError("the Bank class asked for more input than the form provided")

    with _LOCK:
        original_input = builtins.input
        builtins.input = fake_input
        try:
            with contextlib.redirect_stdout(out):
                method()
        finally:
            builtins.input = original_input
    return [ln.strip() for ln in out.getvalue().splitlines() if ln.strip()]


def _pin_int(pin: str) -> int | None:
    pin = (pin or "").strip()
    return int(pin) if pin.isdigit() else None


def _locate(account_no: str, pin: str) -> dict | None:
    """Same match rule as the Bank class: accountNo and pin must both be equal."""
    pin_value = _pin_int(pin)
    account_no = (account_no or "").strip()
    if pin_value is None or not account_no:
        return None
    with _LOCK:
        for rec in Bank.data:
            if rec.get("accountNo") == account_no and rec.get("pin") == pin_value:
                return rec
    return None


NOT_FOUND = "No account matches that account number and PIN."


# ----------------------------------------------------------------------
# Input rules (UI-side checks so the original int() calls never crash)
# ----------------------------------------------------------------------
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def check_pin(pin: str, label: str = "PIN") -> str | None:
    pin = (pin or "").strip()
    if not (pin.isdigit() and len(pin) == 4 and pin[0] != "0"):
        return f"{label} must be exactly 4 digits and cannot start with 0 (it is stored as a number)."
    return None


def check_phone(phone: str) -> str | None:
    phone = (phone or "").strip()
    if not (phone.isdigit() and 7 <= len(phone) <= 15 and phone[0] != "0"):
        return "Contact number must be 7-15 digits and cannot start with 0 (it is stored as a number)."
    return None


def check_email(email: str) -> str | None:
    if not _EMAIL.match((email or "").strip()):
        return "Enter a valid email address."
    return None


def check_age(age) -> str | None:
    if age is None or str(age).strip() == "":
        return "Enter your age."
    try:
        age = int(age)
    except (TypeError, ValueError):
        return "Age must be a whole number."
    if age < 18:
        return "You must be at least 18 years old to open an account."
    if age > 120:
        return "Enter a valid age."
    return None


# ----------------------------------------------------------------------
# Operations (one per menu option of the original program)
# ----------------------------------------------------------------------
def create_account(name: str, age, phone: str, email: str, pin: str) -> Result:
    name = (name or "").strip()
    phone = (phone or "").strip()
    email = (email or "").strip()
    pin = (pin or "").strip()
    error = (
        ("Enter your full name." if not name else None)
        or check_age(age)
        or check_phone(phone)
        or check_email(email)
        or check_pin(pin, "PIN")
    )
    if error:
        return Result(False, error)

    with _LOCK:
        _reload()
        before = len(Bank.data)
        _run(bank.CreateAccount, [name, str(int(age)), phone, email, pin])
        if len(Bank.data) <= before:
            return Result(False, "The account could not be created.")
        record = dict(Bank.data[-1])
    return Result(True, "Account created successfully.", record)


def deposit(account_no: str, pin: str, amount) -> Result:
    with _LOCK:
        _reload()
        rec = _locate(account_no, pin)
        if rec is None:
            return Result(False, NOT_FOUND)
        before = rec["balance"]
        lines = _run(bank.DepositeMoney, [account_no.strip(), pin.strip(), str(int(amount))])
        if rec["balance"] == before + int(amount):
            return Result(True, "Amount deposited successfully.", dict(rec),
                          {"before": before, "after": rec["balance"]})
        return Result(False, lines[-1] if lines else "Deposit failed.")


def withdraw(account_no: str, pin: str, amount) -> Result:
    with _LOCK:
        _reload()
        rec = _locate(account_no, pin)
        if rec is None:
            return Result(False, NOT_FOUND)
        before = rec["balance"]
        lines = _run(bank.WithdrawMoney, [account_no.strip(), pin.strip(), str(int(amount))])
        if rec["balance"] == before - int(amount):
            return Result(True, "Amount withdrawn successfully.", dict(rec),
                          {"before": before, "after": rec["balance"]})
        return Result(False, lines[-1] if lines else "Withdrawal failed.")


def details(account_no: str, pin: str) -> Result:
    with _LOCK:
        _reload()
        rec = _locate(account_no, pin)
        if rec is None:
            return Result(False, NOT_FOUND)
        lines = _run(bank.ShowDetails, [account_no.strip(), pin.strip()])
        fields = []
        for ln in lines:
            if " : " in ln:
                key, value = ln.split(" : ", 1)
                fields.append((key, value))
        if not fields:  # defensive: fall back to the record itself
            fields = [(k, str(v)) for k, v in rec.items()]
        return Result(True, "Account found.", dict(rec), {"fields": fields})


def update_details(account_no: str, pin: str, name: str = "", age: str = "",
                   email: str = "", new_pin: str = "", phone: str = "") -> Result:
    name, age, email = (name or "").strip(), str(age or "").strip(), (email or "").strip()
    new_pin, phone = (new_pin or "").strip(), (phone or "").strip()

    if not any([name, age, email, new_pin, phone]):
        return Result(False, "Fill in at least one field you want to change.")
    error = (
        (check_age(age) if age else None)
        or (check_email(email) if email else None)
        or (check_pin(new_pin, "New PIN") if new_pin else None)
        or (check_phone(phone) if phone else None)
    )
    if error:
        return Result(False, error)

    with _LOCK:
        _reload()
        rec = _locate(account_no, pin)
        if rec is None:
            return Result(False, NOT_FOUND)
        before = dict(rec)
        # Answer order matches the input() calls in Bank.UpdateDetails.
        _run(bank.UpdateDetails,
             [account_no.strip(), pin.strip(), name, age, email, new_pin, phone])
        after = dict(rec)
        changed = [k for k in after if before.get(k) != after[k]]
    if not changed:
        return Result(True, "Nothing changed - the values were already the same.", after,
                      {"changed": []})
    return Result(True, "Details updated successfully.", after, {"changed": changed})


def delete_account(account_no: str, pin: str) -> Result:
    with _LOCK:
        _reload()
        rec = _locate(account_no, pin)
        if rec is None:
            return Result(False, NOT_FOUND)
        _run(bank.DeleteUser, [account_no.strip(), pin.strip(), "Y"])
        if any(r is rec for r in Bank.data):
            return Result(False, "The account could not be deleted.")
    return Result(True, "Account deleted successfully.")


# ----------------------------------------------------------------------
# Read-only aggregate numbers for the dashboard (no per-account data)
# ----------------------------------------------------------------------
def stats() -> dict:
    with _LOCK:
        _reload()
        balances = [int(a.get("balance", 0) or 0) for a in Bank.data]
    count = len(balances)
    total = sum(balances)
    return {
        "count": count,
        "total": total,
        "average": (total // count) if count else 0,
        "largest": max(balances) if balances else 0,
        "balances": balances,
    }


# ======================================================================
# 4. USER INTERFACE
# ======================================================================
# ----------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------

LOGO_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" width="230" height="44" viewBox="0 0 230 44">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563EB"/><stop offset="1" stop-color="#38BDF8"/></linearGradient></defs>
<rect x="2" y="4" width="36" height="36" rx="10" fill="url(#g)"/>
<g transform="translate(9 11) scale(0.92)" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>
</g>
<text x="48" y="20" font-family="Inter, 'Segoe UI', Arial, sans-serif" font-size="15" font-weight="700" fill="#E8EEFA">Bank Management</text>
<text x="48" y="35" font-family="Inter, 'Segoe UI', Arial, sans-serif" font-size="11" fill="#8FA3C7">Secure banking console</text>
</svg>
"""

ICON_SVG = """
<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563EB"/><stop offset="1" stop-color="#38BDF8"/></linearGradient></defs>
<rect x="2" y="2" width="36" height="36" rx="10" fill="url(#g)"/>
<g transform="translate(9 9) scale(0.92)" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/><line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>
</g>
</svg>
"""

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{
  --bg:#0A1222; --card:rgba(20,34,63,.72); --line:#1F3157; --line-2:#2A4377;
  --text:#E8EEFA; --muted:#8FA3C7; --blue:#3B82F6; --blue-2:#60A5FA; --cyan:#22D3EE;
  --green:#34D399; --red:#F87171;
}
.stApp, .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp input, .stApp textarea,
.stApp button, .stApp li, .stApp td, .stApp th {font-family:'Inter',system-ui,-apple-system,'Segoe UI',Roboto,sans-serif;}
.stApp{
  background:
    radial-gradient(1100px 560px at 8% -12%, rgba(59,130,246,.20), transparent 60%),
    radial-gradient(900px 480px at 100% 0%, rgba(34,211,238,.10), transparent 55%),
    var(--bg);
  color:var(--text);
}
[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer, [data-testid="stDeployButton"]{display:none !important;}
[data-testid="stHeaderActionElements"]{display:none;}
.block-container{padding-top:2rem; padding-bottom:4rem; max-width:1180px;}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"]{
  background:linear-gradient(180deg,#0E1A33 0%,#091122 100%);
  border-right:1px solid #1B2C50;
}
[data-testid="stSidebarNavLink"]{border-radius:10px; margin:2px 0; padding:.45rem .7rem; transition:all .15s ease;}
[data-testid="stSidebarNavLink"]:hover{background:rgba(59,130,246,.12);}
[data-testid="stSidebarNavLink"][aria-current="page"]{
  background:linear-gradient(90deg,rgba(59,130,246,.30),rgba(59,130,246,.08));
  box-shadow:inset 3px 0 0 var(--blue); color:#fff; font-weight:600;
}
[data-testid="stSidebarNavSeparator"] span, [data-testid="stNavSectionHeader"]{
  color:var(--muted); letter-spacing:.08em; text-transform:uppercase; font-size:.7rem;
}

/* ---------- hero + headers ---------- */
.hero{
  position:relative; overflow:hidden; border:1px solid var(--line-2); border-radius:22px;
  padding:2rem 2rem 1.8rem; margin-bottom:1.2rem;
  background:linear-gradient(135deg, rgba(37,99,235,.35) 0%, rgba(14,26,51,.85) 55%, rgba(34,211,238,.14) 100%);
  box-shadow:0 24px 60px rgba(2,8,23,.45);
}
.hero:after{content:""; position:absolute; right:-80px; top:-80px; width:260px; height:260px; border-radius:50%;
  background:radial-gradient(circle, rgba(96,165,250,.35), transparent 65%);}
.hero-badge{display:inline-flex; align-items:center; gap:.45rem; padding:.28rem .7rem; border-radius:999px;
  background:rgba(59,130,246,.18); border:1px solid rgba(96,165,250,.35); color:#BFD7FF; font-size:.75rem; font-weight:600;}
.hero-title{font-size:2.1rem; font-weight:800; line-height:1.15; margin:.9rem 0 .4rem; letter-spacing:-.02em;}
.hero-sub{color:#B9C8E6; max-width:46ch; font-size:1rem; line-height:1.55;}
.page-head{display:flex; align-items:center; gap:1rem; margin-bottom:1.3rem;}
.page-head-icon{width:52px; height:52px; border-radius:16px; display:flex; align-items:center; justify-content:center;
  background:linear-gradient(135deg,#2563EB,#38BDF8); box-shadow:0 10px 26px rgba(37,99,235,.40); flex:0 0 auto;}
.ph-title{font-size:1.65rem; font-weight:800; letter-spacing:-.02em; line-height:1.2;}
.ph-sub{color:var(--muted); font-size:.95rem; margin-top:.15rem;}

/* ---------- cards ---------- */
.kpi-grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:1rem; margin:.2rem 0 1.2rem;}
.kpi{display:flex; gap:.9rem; align-items:center; background:var(--card); border:1px solid var(--line); border-radius:18px;
  padding:1.05rem 1.1rem; backdrop-filter:blur(6px); transition:transform .15s ease, border-color .15s ease;}
.kpi:hover{transform:translateY(-2px); border-color:var(--line-2);}
.kpi-icon{width:44px; height:44px; border-radius:13px; display:flex; align-items:center; justify-content:center; flex:0 0 auto;
  background:rgba(59,130,246,.16); border:1px solid rgba(96,165,250,.25);}
.kpi-label{color:var(--muted); font-size:.78rem; font-weight:600; text-transform:uppercase; letter-spacing:.06em;}
.kpi-value{font-size:1.55rem; font-weight:800; letter-spacing:-.02em; line-height:1.2; word-break:break-word;}
.kpi-hint{color:var(--muted); font-size:.78rem; margin-top:.1rem;}
.card{background:var(--card); border:1px solid var(--line); border-radius:18px; padding:1.2rem 1.3rem; margin-bottom:1rem;}
.card-title{display:flex; align-items:center; gap:.6rem; font-weight:700; font-size:1rem; margin-bottom:.7rem;}
.rule{display:flex; gap:.6rem; align-items:flex-start; color:#C5D3EE; font-size:.9rem; line-height:1.45; padding:.35rem 0;}
.rule b{color:#fff;}
.dot{width:7px; height:7px; border-radius:50%; background:var(--blue-2); margin-top:.5rem; flex:0 0 auto;}
.section-title{font-weight:700; font-size:1.05rem; margin:.2rem 0 .6rem;}
.st-key-chart_card, .st-key-actions_card{background:var(--card); border:1px solid var(--line); border-radius:18px; padding:1.1rem 1.3rem;}

/* ---------- profile ---------- */
.profile{background:var(--card); border:1px solid var(--line); border-radius:20px; padding:1.3rem; margin-top:.6rem;}
.profile-top{display:flex; gap:1rem; align-items:center; margin-bottom:1.1rem;}
.avatar{width:58px; height:58px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-weight:800;
  font-size:1.2rem; background:linear-gradient(135deg,#2563EB,#22D3EE); color:#fff; flex:0 0 auto;}
.profile-name{font-size:1.2rem; font-weight:700;}
.chip{display:inline-block; margin-top:.25rem; padding:.18rem .6rem; border-radius:999px; font-family:ui-monospace,Menlo,Consolas,monospace;
  background:rgba(59,130,246,.16); border:1px solid rgba(96,165,250,.3); color:#CFE0FF; font-size:.82rem;}
.kv-grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:.8rem;}
.kv{background:rgba(10,18,34,.55); border:1px solid var(--line); border-radius:12px; padding:.7rem .9rem;}
.kv-k{color:var(--muted); font-size:.74rem; text-transform:uppercase; letter-spacing:.06em; font-weight:600;}
.kv-v{font-weight:600; margin-top:.15rem; word-break:break-all;}
.mono{font-family:ui-monospace,Menlo,Consolas,monospace;}

/* ---------- inputs, buttons, forms ---------- */
[data-testid="stForm"]{background:var(--card); border:1px solid var(--line); border-radius:20px; padding:1.4rem 1.4rem 1.2rem;
  box-shadow:0 18px 44px rgba(2,8,23,.35);}
[data-testid="stWidgetLabel"] p{color:#BFD0EE; font-weight:500; font-size:.88rem;}
div[data-baseweb="input"], div[data-baseweb="base-input"]{background:#0C1629 !important; border-radius:10px !important;}
div[data-baseweb="input"]{border:1px solid #243A66 !important; transition:border-color .15s, box-shadow .15s;}
div[data-baseweb="input"]:focus-within{border-color:var(--blue) !important; box-shadow:0 0 0 3px rgba(59,130,246,.25);}
.stButton button, [data-testid="stFormSubmitButton"] button{width:100%; border-radius:12px; font-weight:600; padding:.62rem 1rem; transition:all .15s ease;}
button[kind="primary"], button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]{
  background:linear-gradient(135deg,#2563EB 0%,#3B82F6 55%,#38BDF8 100%) !important; color:#fff !important;
  border:1px solid rgba(96,165,250,.45) !important; box-shadow:0 10px 24px rgba(37,99,235,.38);
}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover,
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover{
  transform:translateY(-1px); box-shadow:0 14px 30px rgba(37,99,235,.5); filter:brightness(1.07);
}
.st-key-danger_zone button{
  background:linear-gradient(135deg,#B91C1C 0%,#DC2626 55%,#F87171 100%) !important; border:1px solid rgba(248,113,113,.5) !important;
  box-shadow:0 10px 24px rgba(220,38,38,.35) !important;
}
[data-testid="stPageLink"] a{display:flex; gap:.6rem; align-items:center; padding:.7rem .9rem; margin-bottom:.5rem;
  border:1px solid var(--line); border-radius:12px; background:rgba(10,18,34,.5); transition:all .15s ease;}
[data-testid="stPageLink"] a:hover{border-color:var(--blue); background:rgba(59,130,246,.14);}
[data-testid="stAlert"]{border-radius:14px;}
[data-testid="stCode"] pre, [data-testid="stCode"] code{background:#0C1629 !important;}
[data-testid="stCode"]{border:1px solid #243A66; border-radius:12px;}
[data-testid="stMetric"]{background:var(--card); border:1px solid var(--line); border-radius:16px; padding:.9rem 1rem;}

/* ---------- force the dark look even when Streamlit starts in a light theme ---------- */
[data-testid="stAppViewContainer"], [data-testid="stMain"]{background:transparent; color:var(--text);}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li, .stApp label,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stCaptionContainer"]{color:var(--text);}
.stApp [data-testid="stCaptionContainer"]{color:var(--muted);}
input, textarea{color:var(--text) !important; -webkit-text-fill-color:var(--text) !important; caret-color:var(--blue-2);}
input::placeholder, textarea::placeholder{color:#6F84AA !important; -webkit-text-fill-color:#6F84AA !important; opacity:1;}
[data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"]{background:#0C1629; color:var(--text);}
[data-testid="stSidebar"] *{color:#C8D6F0;}
[data-testid="stSidebarNavLink"][aria-current="page"] *{color:#fff;}
[data-testid="stHeader"] button, [data-testid="stSidebarCollapseButton"] button{color:#C8D6F0;}
[data-testid="stAlert"]{background:rgba(20,34,63,.85) !important; border:1px solid var(--line-2);}
[data-testid="stAlert"] *{color:var(--text) !important;}
[data-testid="stCheckbox"] label span{color:var(--text);}
[data-testid="stPageLink"] a, [data-testid="stPageLink"] a *{color:var(--text);}

/* ---------- responsive ---------- */
@media (max-width: 768px){
  .block-container{padding:1.1rem 1rem 3rem;}
  .hero{padding:1.4rem 1.2rem;}
  .hero-title{font-size:1.55rem;}
  .ph-title{font-size:1.35rem;}
  .page-head-icon{width:44px; height:44px; border-radius:13px;}
  .kpi-grid{grid-template-columns:1fr 1fr; gap:.7rem;}
  .kpi{padding:.8rem; gap:.65rem;}
  .kpi-icon{width:36px; height:36px; border-radius:10px;}
  .kpi-value{font-size:1.15rem;}
  [data-testid="stForm"]{padding:1rem;}
}
@media (max-width: 480px){
  .kpi-grid{grid-template-columns:1fr;}
}
"""


def html_block(markup: str) -> None:
    """Render raw HTML. Blank lines / indentation are stripped so markdown never
    mistakes the markup for a code block."""
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


_MD_ESCAPES = {ord("$"): "&#36;", ord("*"): "&#42;", ord("_"): "&#95;", ord("`"): "&#96;",
               ord("~"): "&#126;", ord("["): "&#91;", ord("]"): "&#93;"}


def esc(value: object) -> str:
    """HTML-escape user data (account numbers contain characters like $ * _ ...)."""
    return html.escape(str(value), quote=True).translate(_MD_ESCAPES)


def money(n: int) -> str:
    return f"{CURRENCY}{int(n):,}"


# ---- inline SVG icons (rendered as <img> data URIs: no extra font/CDN needed) ----
_ICON_PATHS = {
    "bank": '<line x1="3" x2="21" y1="22" y2="22"/><line x1="6" x2="6" y1="18" y2="11"/><line x1="10" x2="10" y1="18" y2="11"/>'
            '<line x1="14" x2="14" y1="18" y2="11"/><line x1="18" x2="18" y1="18" y2="11"/><polygon points="12 2 20 7 4 7"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "wallet": '<rect x="2" y="6" width="20" height="14" rx="3"/><path d="M16 13h2"/><path d="M2 10h20"/><path d="M5 6l11-3 2 3"/>',
    "trend": '<polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/>',
    "crown": '<path d="M3 8l4 4 5-7 5 7 4-4-2 11H5z"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "user-plus": '<circle cx="9" cy="8" r="4"/><path d="M2 21v-1a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v1"/><path d="M19 8v6"/><path d="M16 11h6"/>',
    "down": '<circle cx="12" cy="12" r="10"/><path d="M12 8v8"/><path d="M8 12l4 4 4-4"/>',
    "up": '<circle cx="12" cy="12" r="10"/><path d="M12 16V8"/><path d="M8 12l4-4 4 4"/>',
    "id": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M6 16c.5-1.5 1.7-2 3-2s2.5.5 3 2"/>'
          '<path d="M14 10h4"/><path d="M14 14h4"/>',
    "edit": '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    "trash": '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M6 6l1 14h10l1-14"/><path d="M10 11v6"/><path d="M14 11v6"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="M8 12l3 3 5-6"/>',
}


@functools.lru_cache(maxsize=None)
def icon(name: str, color: str = "#60A5FA", size: int = 22) -> str:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_ICON_PATHS[name]}</svg>'
    )
    b64 = base64.b64encode(svg.encode()).decode()
    return f'<img alt="" width="{size}" height="{size}" src="data:image/svg+xml;base64,{b64}"/>'


# ----------------------------------------------------------------------
# Reusable UI pieces
# ----------------------------------------------------------------------
def page_header(icon_name: str, title: str, subtitle: str) -> None:
    html_block(
        f'<div class="page-head"><div class="page-head-icon">{icon(icon_name, "#FFFFFF", 26)}</div>'
        f'<div><div class="ph-title">{esc(title)}</div><div class="ph-sub">{esc(subtitle)}</div></div></div>'
    )


def kpi_grid(items: list[tuple[str, str, str, str]]) -> None:
    """items: (icon, label, value, hint)"""
    cards = "".join(
        f'<div class="kpi"><div class="kpi-icon">{icon(ic)}</div><div>'
        f'<div class="kpi-label">{esc(label)}</div><div class="kpi-value">{esc(value)}</div>'
        f'<div class="kpi-hint">{esc(hint)}</div></div></div>'
        for ic, label, value, hint in items
    )
    html_block(f'<div class="kpi-grid">{cards}</div>')


def rules_card(title: str, rules: list[str], icon_name: str = "shield") -> None:
    rows = "".join(f'<div class="rule"><span class="dot"></span><span>{r}</span></div>' for r in rules)
    html_block(f'<div class="card"><div class="card-title">{icon(icon_name)} {esc(title)}</div>{rows}</div>')


def credential_fields(prefix: str) -> tuple[str, str]:
    c1, c2 = st.columns([1.5, 1])
    acc = c1.text_input("Account number", key=f"{prefix}_acc", placeholder="e.g. 4Q7!z9")
    pin = c2.text_input("PIN", type="password", max_chars=4, key=f"{prefix}_pin", placeholder="••••")
    return acc, pin


def show_error(message: str) -> None:
    st.error(message, icon=":material/error:")


def show_success(message: str) -> None:
    st.success(message, icon=":material/check_circle:")
    st.toast(message, icon="✅")


FIELD_LABELS = {"name": "Full name", "age": "Age", "Phone": "Contact number", "email": "Email",
                "pin": "PIN", "accountNo": "Account number", "balance": "Balance"}


def profile_card(fields: list[tuple[str, str]]) -> None:
    data = dict(fields)
    name = data.get("name", "Account holder")
    initials = "".join(w[0] for w in name.split()[:2]).upper() or "U"
    cells = []
    for key, value in fields:
        if key == "pin":
            shown = "••••"
        elif key == "balance":
            try:
                shown = money(int(value))
            except ValueError:
                shown = value
        else:
            shown = value
        extra = " mono" if key == "accountNo" else ""
        cells.append(
            f'<div class="kv"><div class="kv-k">{esc(FIELD_LABELS.get(key, key))}</div>'
            f'<div class="kv-v{extra}">{esc(shown)}</div></div>'
        )
    html_block(
        f'<div class="profile"><div class="profile-top"><div class="avatar">{esc(initials)}</div><div>'
        f'<div class="profile-name">{esc(name)}</div><div class="chip">{esc(data.get("accountNo", ""))}</div></div></div>'
        f'<div class="kv-grid">{"".join(cells)}</div></div>'
    )


def record_fields(record: dict) -> list[tuple[str, str]]:
    return [(k, str(v)) for k, v in record.items()]


# ----------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------
BINS = [
    ("Zero", lambda b: b == 0),
    ("<1K", lambda b: 0 < b < 1_000),
    ("1K-5K", lambda b: 1_000 <= b < 5_000),
    ("5K-10K", lambda b: 5_000 <= b < 10_000),
    ("10K-50K", lambda b: 10_000 <= b < 50_000),
    ("50K+", lambda b: b >= 50_000),
]


def balance_chart(balances: list[int]) -> alt.Chart:
    df = pd.DataFrame({
        "Range": [label for label, _ in BINS],
        "Accounts": [sum(1 for b in balances if test(b)) for _, test in BINS],
    })
    return (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=7, cornerRadiusTopRight=7, size=36, color="#3B82F6")
        .encode(
            x=alt.X("Range:N", sort=[label for label, _ in BINS], title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Accounts:Q", title=None, axis=alt.Axis(tickMinStep=1)),
            tooltip=["Range", "Accounts"],
        )
        .properties(width="container", height=250)
        .configure_axis(domain=False, ticks=False, labelColor="#8FA3C7", labelFontSize=12, gridColor="#1F3157")
        .configure_view(stroke=None)
        .configure(background="transparent")
    )


def page_dashboard() -> None:
    s = stats()
    html_block(
        '<div class="hero"><span class="hero-badge">● Live · powered by your Bank class</span>'
        '<div class="hero-title">Bank Management System</div>'
        '<div class="hero-sub">Open accounts, move money and manage customer details from one secure, '
        'easy-to-use console.</div></div>'
    )
    kpi_grid([
        ("users", "Accounts", f"{s['count']:,}", "Registered customers"),
        ("wallet", "Total balance", money(s["total"]), "Across all accounts"),
        ("trend", "Average balance", money(s["average"]), "Per account"),
        ("crown", "Largest balance", money(s["largest"]), "Single account"),
    ])

    left, right = st.columns([1.6, 1], gap="large")
    with left:
        with st.container(key="chart_card"):
            html_block('<div class="section-title">Balance distribution</div>')
            if s["count"]:
                st.altair_chart(balance_chart(s["balances"]), theme=None)
            else:
                st.info("No accounts yet. Create the first one to see insights here.", icon=":material/insights:")
    with right:
        with st.container(key="actions_card"):
            html_block('<div class="section-title">Quick actions</div>')
            st.page_link(PAGE_CREATE, label="Create account", icon=":material/person_add:")
            st.page_link(PAGE_DEPOSIT, label="Deposit money", icon=":material/arrow_circle_down:")
            st.page_link(PAGE_WITHDRAW, label="Withdraw money", icon=":material/arrow_circle_up:")
            st.page_link(PAGE_DETAILS, label="View account details", icon=":material/badge:")


def page_create() -> None:
    page_header("user-plus", "Create account", "Open a new account - it only takes a minute.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.form("create_form", clear_on_submit=False):
            name = st.text_input("Full name", placeholder="e.g. Asha Rao")
            c1, c2 = st.columns(2)
            age = c1.number_input("Age", min_value=0, max_value=120, step=1, value=None, placeholder="18 or above")
            phone = c2.text_input("Contact number", placeholder="e.g. 9876543210")
            email = st.text_input("Email address", placeholder="name@example.com")
            pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4, placeholder="••••")
            go = st.form_submit_button("Create account", type="primary", icon=":material/person_add:")
        if go:
            res = create_account(name, age, phone, email, pin)
            if not res.ok:
                show_error(res.message)
            else:
                show_success(res.message)
                st.caption("Your account number - keep it safe:")
                st.code(res.record["accountNo"], language=None)
                profile_card(record_fields(res.record))
                st.info("You need the account number and your PIN for every transaction.", icon=":material/info:")
    with right:
        rules_card("Before you start", [
            "You must be <b>18 or older</b>.",
            "Your PIN is exactly <b>4 digits</b> and cannot start with 0.",
            "A unique <b>account number</b> is generated for you automatically.",
            "New accounts start with a balance of <b>0</b>.",
        ])


def page_deposit() -> None:
    page_header("down", "Deposit money", f"Add funds to an account - up to {money(MAX_DEPOSIT)} per deposit.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.form("deposit_form", clear_on_submit=True):
            acc, pin = credential_fields("dep")
            amount = st.number_input("Amount", min_value=1, step=100, value=None, format="%d",
                                     placeholder="Enter amount", key="dep_amount")
            go = st.form_submit_button("Deposit funds", type="primary", icon=":material/arrow_circle_down:")
        if go:
            if amount is None:
                show_error("Enter the amount to deposit.")
            else:
                res = deposit(acc, pin, amount)
                if not res.ok:
                    show_error(res.message)
                else:
                    show_success(res.message)
                    kpi_grid([("wallet", "Previous balance", money(res.extra["before"]), "Before this deposit"),
                              ("check", "New balance", money(res.extra["after"]), f"+{money(amount)} deposited")])
    with right:
        rules_card("Deposit rules", [
            f"Maximum <b>{money(MAX_DEPOSIT)}</b> per deposit.",
            "Your <b>account number and PIN</b> are required.",
            "The new balance is saved immediately.",
        ], "lock")


def page_withdraw() -> None:
    page_header("up", "Withdraw money", "Take funds out of an account.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.form("withdraw_form", clear_on_submit=True):
            acc, pin = credential_fields("wd")
            amount = st.number_input("Amount", min_value=1, step=100, value=None, format="%d",
                                     placeholder="Enter amount", key="wd_amount")
            go = st.form_submit_button("Withdraw funds", type="primary", icon=":material/arrow_circle_up:")
        if go:
            if amount is None:
                show_error("Enter the amount to withdraw.")
            else:
                res = withdraw(acc, pin, amount)
                if not res.ok:
                    show_error(res.message)
                else:
                    show_success(res.message)
                    kpi_grid([("wallet", "Previous balance", money(res.extra["before"]), "Before this withdrawal"),
                              ("check", "New balance", money(res.extra["after"]), f"-{money(amount)} withdrawn")])
    with right:
        rules_card("Withdrawal rules", [
            "You can only withdraw up to your <b>available balance</b>.",
            "Your <b>account number and PIN</b> are required.",
            "The new balance is saved immediately.",
        ], "lock")


def page_details() -> None:
    page_header("id", "Account details", "Look up an account with its number and PIN.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.form("details_form", clear_on_submit=True):
            acc, pin = credential_fields("det")
            go = st.form_submit_button("Show details", type="primary", icon=":material/badge:")
        if go:
            res = details(acc, pin)
            if not res.ok:
                show_error(res.message)
            else:
                kpi_grid([("wallet", "Current balance", money(res.record["balance"]), "Available now")])
                profile_card(res.extra["fields"])
    with right:
        rules_card("Privacy", [
            "Details are shown only after the <b>account number and PIN</b> match.",
            "Your PIN is always masked on screen.",
        ], "lock")


def page_update() -> None:
    page_header("edit", "Update details", "Change your name, age, email, PIN or contact number.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.form("update_form", clear_on_submit=False):
            acc, pin = credential_fields("upd")
            st.markdown("**New details** - leave a field empty to keep it as it is.")
            name = st.text_input("New name", key="upd_name")
            c1, c2 = st.columns(2)
            age = c1.text_input("New age", key="upd_age")
            phone = c2.text_input("New contact number", key="upd_phone")
            email = st.text_input("New email", key="upd_email")
            new_pin = st.text_input("New 4-digit PIN", type="password", max_chars=4, key="upd_newpin")
            go = st.form_submit_button("Save changes", type="primary", icon=":material/edit:")
        if go:
            res = update_details(acc, pin, name=name, age=age, email=email, new_pin=new_pin, phone=phone)
            if not res.ok:
                show_error(res.message)
            else:
                changed = [FIELD_LABELS.get(k, k) for k in res.extra["changed"]]
                if changed:
                    show_success(f"{res.message} Changed: {', '.join(changed)}.")
                else:
                    st.info(res.message, icon=":material/info:")
                profile_card(record_fields(res.record))
    with right:
        rules_card("Good to know", [
            "The <b>account number</b> and <b>balance</b> cannot be changed.",
            "If you change your PIN, use the new one from now on.",
            "Age must be 18 or above; the PIN is 4 digits.",
        ], "shield")


def page_delete() -> None:
    page_header("trash", "Delete account", "Permanently close an account and remove its record.")
    left, right = st.columns([1.5, 1], gap="large")
    with left:
        with st.container(key="danger_zone"):
            with st.form("delete_form", clear_on_submit=True):
                acc, pin = credential_fields("del")
                sure = st.checkbox("I understand this permanently deletes the account and cannot be undone.")
                go = st.form_submit_button("Delete account", type="primary", icon=":material/delete:")
        if go:
            if not sure:
                show_error("Tick the confirmation box to delete the account.")
            else:
                res = delete_account(acc, pin)
                show_success(res.message) if res.ok else show_error(res.message)
    with right:
        rules_card("Before you delete", [
            "Withdraw any remaining balance first - it is removed with the account.",
            "This action <b>cannot be undone</b>.",
        ], "trash")


# ----------------------------------------------------------------------
# App shell
# ----------------------------------------------------------------------
PAGE_HOME = st.Page(page_dashboard, title="Dashboard", icon=":material/dashboard:", url_path="dashboard", default=True)
PAGE_DEPOSIT = st.Page(page_deposit, title="Deposit", icon=":material/arrow_circle_down:", url_path="deposit")
PAGE_WITHDRAW = st.Page(page_withdraw, title="Withdraw", icon=":material/arrow_circle_up:", url_path="withdraw")
PAGE_CREATE = st.Page(page_create, title="Create account", icon=":material/person_add:", url_path="create-account")
PAGE_DETAILS = st.Page(page_details, title="Account details", icon=":material/badge:", url_path="details")
PAGE_UPDATE = st.Page(page_update, title="Update details", icon=":material/edit:", url_path="update")
PAGE_DELETE = st.Page(page_delete, title="Delete account", icon=":material/delete:", url_path="delete")


def main() -> None:
    html_block(f"<style>{CSS}</style>")
    try:  # sidebar logo (inline SVG, so no extra files are needed)
        st.logo(LOGO_SVG.strip(), icon_image=ICON_SVG.strip())
    except Exception:
        pass

    nav = st.navigation({
        "Overview": [PAGE_HOME],
        "Transactions": [PAGE_DEPOSIT, PAGE_WITHDRAW],
        "Accounts": [PAGE_CREATE, PAGE_DETAILS, PAGE_UPDATE, PAGE_DELETE],
    })
    with st.sidebar:
        html_block(
            f'<div class="card" style="margin-top:1rem"><div class="card-title">{icon("shield")} Secure by design</div>'
            '<div class="rule"><span class="dot"></span><span>Every action needs the <b>account number + PIN</b>.</span></div>'
            f'<div class="rule"><span class="dot"></span><span>Deposits up to <b>{money(MAX_DEPOSIT)}</b>.</span></div></div>'
        )
    nav.run()


main()