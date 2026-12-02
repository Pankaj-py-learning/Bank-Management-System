import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "data.json"


# ----------------------------------------------------------------------
# Backend (your original logic, cleaned up so the UI can call it)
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
            messagebox.showwarning("Data file problem",
                                   f"Could not read {self.filename}: {err}\nStarting with empty data.")
            return []

    def _update(self):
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
# UI
# ----------------------------------------------------------------------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("520x500")
        self.minsize(480, 460)
        self.bank = Bank()

        style = ttk.Style(self)
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("TLabel", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=5)

        ttk.Label(self, text="Bank Management System", style="Title.TLabel").pack(pady=(12, 4))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_create(nb)
        self._build_deposit(nb)
        self._build_withdraw(nb)
        self._build_details(nb)
        self._build_update(nb)
        self._build_delete(nb)

    # ---------- helpers ----------
    @staticmethod
    def _field(parent, label, row, show=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=10, pady=6)
        entry = ttk.Entry(parent, width=30, show=show)
        entry.grid(row=row, column=1, padx=10, pady=6, sticky="ew")
        return entry

    @staticmethod
    def _frame(nb, title):
        f = ttk.Frame(nb, padding=10)
        f.columnconfigure(1, weight=1)
        nb.add(f, text=title)
        return f

    @staticmethod
    def _clear(*entries):
        for e in entries:
            e.delete(0, tk.END)

    @staticmethod
    def _valid_pin(pin):
        return pin.isdigit() and len(pin) == 4

    def _login(self, acc_entry, pin_entry):
        acc = acc_entry.get().strip()
        pin = pin_entry.get().strip()
        if not acc or not pin:
            messagebox.showerror("Error", "Enter account number and PIN.")
            return None
        user = self.bank.find_user(acc, pin)
        if user is None:
            messagebox.showerror("Error", "No such user exists.")
        return user

    @staticmethod
    def _parse_amount(text):
        try:
            amount = int(text.strip())
        except ValueError:
            messagebox.showerror("Error", "Amount must be a whole number.")
            return None
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than 0.")
            return None
        return amount

    # ---------- 1. Create account ----------
    def _build_create(self, nb):
        f = self._frame(nb, "Create")
        self.c_name = self._field(f, "Name", 0)
        self.c_age = self._field(f, "Age", 1)
        self.c_contact = self._field(f, "Contact", 2)
        self.c_email = self._field(f, "Email", 3)
        self.c_pin = self._field(f, "4-digit PIN", 4, show="*")
        ttk.Button(f, text="Create Account", command=self._create).grid(row=5, column=0, columnspan=2, pady=16)

    def _create(self):
        name = self.c_name.get().strip()
        age = self.c_age.get().strip()
        contact = self.c_contact.get().strip()
        email = self.c_email.get().strip()
        pin = self.c_pin.get().strip()

        if not name:
            return messagebox.showerror("Error", "Name is required.")
        if not age.isdigit():
            return messagebox.showerror("Error", "Age must be a number.")
        if int(age) < 18:
            return messagebox.showerror("Error", "Bank account cannot be created (must be 18+).")
        if not contact.isdigit():
            return messagebox.showerror("Error", "Contact must be digits only.")
        if "@" not in email:
            return messagebox.showerror("Error", "Enter a valid email.")
        if not self._valid_pin(pin):
            return messagebox.showerror("Error", "PIN must be exactly 4 digits.")

        info = self.bank.create_account(name, int(age), int(contact), email, int(pin))
        details = "\n".join(f"{k} : {v}" for k, v in info.items())
        messagebox.showinfo("Account Created Successfully", details)
        self._clear(self.c_name, self.c_age, self.c_contact, self.c_email, self.c_pin)

    # ---------- 2. Deposit ----------
    def _build_deposit(self, nb):
        f = self._frame(nb, "Deposit")
        self.d_acc = self._field(f, "Account Number", 0)
        self.d_pin = self._field(f, "PIN", 1, show="*")
        self.d_amt = self._field(f, "Amount (max 10000)", 2)
        ttk.Button(f, text="Deposit", command=self._deposit).grid(row=3, column=0, columnspan=2, pady=16)

    def _deposit(self):
        user = self._login(self.d_acc, self.d_pin)
        if not user:
            return
        amount = self._parse_amount(self.d_amt.get())
        if amount is None:
            return
        if amount > 10000:
            return messagebox.showerror("Error", "Sorry, too big an amount (max 10000 per deposit).")
        self.bank.deposit(user, amount)
        messagebox.showinfo("Success", f"Money deposited successfully.\nNew balance: {user['balance']}")
        self._clear(self.d_acc, self.d_pin, self.d_amt)

    # ---------- 3. Withdraw ----------
    def _build_withdraw(self, nb):
        f = self._frame(nb, "Withdraw")
        self.w_acc = self._field(f, "Account Number", 0)
        self.w_pin = self._field(f, "PIN", 1, show="*")
        self.w_amt = self._field(f, "Amount", 2)
        ttk.Button(f, text="Withdraw", command=self._withdraw).grid(row=3, column=0, columnspan=2, pady=16)

    def _withdraw(self):
        user = self._login(self.w_acc, self.w_pin)
        if not user:
            return
        amount = self._parse_amount(self.w_amt.get())
        if amount is None:
            return
        if user["balance"] < amount:
            return messagebox.showerror("Error", "Insufficient funds.")
        self.bank.withdraw(user, amount)
        messagebox.showinfo("Success", f"Money withdrawn successfully.\nNew balance: {user['balance']}")
        self._clear(self.w_acc, self.w_pin, self.w_amt)

    # ---------- 4. Show details ----------
    def _build_details(self, nb):
        f = self._frame(nb, "Details")
        self.s_acc = self._field(f, "Account Number", 0)
        self.s_pin = self._field(f, "PIN", 1, show="*")
        ttk.Button(f, text="Show Details", command=self._show).grid(row=2, column=0, columnspan=2, pady=10)
        self.s_out = tk.Text(f, height=9, width=40, state="disabled", font=("Consolas", 10))
        self.s_out.grid(row=3, column=0, columnspan=2, padx=10, sticky="nsew")

    def _show(self):
        user = self._login(self.s_acc, self.s_pin)
        if not user:
            return
        lines = []
        for k, v in user.items():
            if k == "pin":
                v = "****"
            lines.append(f"{k} -> {v}")
        self.s_out.config(state="normal")
        self.s_out.delete("1.0", tk.END)
        self.s_out.insert(tk.END, "\n".join(lines))
        self.s_out.config(state="disabled")

    # ---------- 5. Update details ----------
    def _build_update(self, nb):
        f = self._frame(nb, "Update")
        self.u_acc = self._field(f, "Account Number", 0)
        self.u_pin = self._field(f, "Current PIN", 1, show="*")
        ttk.Label(f, text="Leave a field empty if there is no change.\n"
                          "Account number and balance cannot be updated.",
                  foreground="gray").grid(row=2, column=0, columnspan=2, pady=6)
        self.u_name = self._field(f, "New Name", 3)
        self.u_newpin = self._field(f, "New PIN", 4, show="*")
        self.u_age = self._field(f, "New Age", 5)
        self.u_email = self._field(f, "New Email", 6)
        self.u_contact = self._field(f, "New Contact", 7)
        ttk.Button(f, text="Update", command=self._update).grid(row=8, column=0, columnspan=2, pady=12)

    def _update(self):
        user = self._login(self.u_acc, self.u_pin)
        if not user:
            return

        changes = {}
        name = self.u_name.get().strip()
        new_pin = self.u_newpin.get().strip()
        age = self.u_age.get().strip()
        email = self.u_email.get().strip()
        contact = self.u_contact.get().strip()

        if name:
            changes["name"] = name
        if new_pin:
            if not self._valid_pin(new_pin):
                return messagebox.showerror("Error", "New PIN must be exactly 4 digits.")
            changes["pin"] = int(new_pin)
        if age:
            if not age.isdigit() or int(age) < 18:
                return messagebox.showerror("Error", "Age must be a number, 18 or above.")
            changes["age"] = int(age)
        if email:
            if "@" not in email:
                return messagebox.showerror("Error", "Enter a valid email.")
            changes["email"] = email
        if contact:
            if not contact.isdigit():
                return messagebox.showerror("Error", "Contact must be digits only.")
            changes["contact"] = int(contact)

        if not changes:
            return messagebox.showinfo("No changes", "Nothing to update.")

        self.bank.update_details(user, changes)
        messagebox.showinfo("Success", "Details updated successfully.")
        self._clear(self.u_acc, self.u_pin, self.u_name, self.u_newpin,
                    self.u_age, self.u_email, self.u_contact)

    # ---------- 6. Delete ----------
    def _build_delete(self, nb):
        f = self._frame(nb, "Delete")
        self.x_acc = self._field(f, "Account Number", 0)
        self.x_pin = self._field(f, "PIN", 1, show="*")
        ttk.Button(f, text="Delete Account", command=self._delete).grid(row=2, column=0, columnspan=2, pady=16)

    def _delete(self):
        user = self._login(self.x_acc, self.x_pin)
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            self.bank.delete(user)
            messagebox.showinfo("Success", "User deleted successfully.")
            self._clear(self.x_acc, self.x_pin)


if __name__ == "__main__":
    BankApp().mainloop()