import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# --------------------- DATABASE SETUP ---------------------
def init_db():
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY,
            category TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL,
            date TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_next_id():
    """Finds the smallest missing ID (to reuse gaps)."""
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("SELECT id FROM expenses ORDER BY id ASC")
    ids = [row[0] for row in cur.fetchall()]
    conn.close()

    next_id = 1
    for i in ids:
        if i == next_id:
            next_id += 1
        else:
            break
    return next_id


def insert_expense(category, description, amount, date):
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    next_id = get_next_id()
    cur.execute("INSERT INTO expenses (id, category, description, amount, date) VALUES (?, ?, ?, ?, ?)",
                (next_id, category, description, amount, date))
    conn.commit()
    conn.close()


def view_expenses():
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM expenses ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return rows


def delete_expense(expense_id):
    conn = sqlite3.connect("expenses.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()


# --------------------- GUI SETUP ---------------------
class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("💵 Smart Expense Tracker")
        self.root.geometry("800x600")
        self.root.config(bg="#0E1117")  # Dark mode

        title = tk.Label(root, text="💵 Smart Expense Tracker",
                         font=("Segoe UI", 22, "bold"),
                         fg="#00C2CB", bg="#0E1117")
        title.pack(pady=15)

        # ---------- Form Section ----------
        form_frame = tk.Frame(root, bg="#0E1117")
        form_frame.pack(pady=5)

        label_color = "#E0E6F1"
        tk.Label(form_frame, text="Category:", font=("Segoe UI", 12), fg=label_color, bg="#0E1117").grid(row=0, column=0, padx=5, pady=5)
        tk.Label(form_frame, text="Description:", font=("Segoe UI", 12), fg=label_color, bg="#0E1117").grid(row=0, column=2, padx=5, pady=5)
        tk.Label(form_frame, text="Amount:", font=("Segoe UI", 12), fg=label_color, bg="#0E1117").grid(row=1, column=0, padx=5, pady=5)
        tk.Label(form_frame, text="Date (DD-MM-YYYY):", font=("Segoe UI", 12), fg=label_color, bg="#0E1117").grid(row=1, column=2, padx=5, pady=5)

        self.category = ttk.Combobox(form_frame, values=["Food", "Travel", "Shopping", "Bills", "Health", "Entertainment", "Other"], width=17)
        self.category.grid(row=0, column=1, padx=5)
        self.category.current(0)

        self.description = tk.Entry(form_frame, width=20, bg="#1A1F2B", fg="#E0E6F1", insertbackground="#E0E6F1", relief="flat")
        self.description.grid(row=0, column=3, padx=5)

        self.amount = tk.Entry(form_frame, width=20, bg="#1A1F2B", fg="#E0E6F1", insertbackground="#E0E6F1", relief="flat")
        self.amount.grid(row=1, column=1, padx=5)

        self.date = tk.Entry(form_frame, width=20, bg="#1A1F2B", fg="#E0E6F1", insertbackground="#E0E6F1", relief="flat")
        self.date.grid(row=1, column=3, padx=5)

        # Auto insert '-' in date field
        self.date.bind("<KeyRelease>", self.auto_format_date)

        # Press Enter in date field to add expense
        self.date.bind("<Return>", lambda event: self.add_expense())

        # ---------- Buttons ----------
        btn_frame = tk.Frame(root, bg="#0E1117")
        btn_frame.pack(pady=15)

        self.add_btn = tk.Button(btn_frame, text="➕ Add Expense", width=16, bg="#0E1117", fg="#00C2CB", bd=0,
                                 activebackground="#00C2CB", activeforeground="#0E1117", command=self.add_expense)
        self.view_btn = tk.Button(btn_frame, text="📋 View All", width=16, bg="#0E1117", fg="#00C2CB", bd=0,
                                  activebackground="#00C2CB", activeforeground="#0E1117", command=self.load_expenses)
        self.del_btn = tk.Button(btn_frame, text="🗑️ Delete Selected", width=16, bg="#0E1117", fg="#00C2CB", bd=0,
                                 activebackground="#00C2CB", activeforeground="#0E1117", command=self.delete_selected)

        self.add_btn.grid(row=0, column=0, padx=15)
        self.view_btn.grid(row=0, column=1, padx=15)
        self.del_btn.grid(row=0, column=2, padx=15)

        # Hover effects
        for btn in [self.add_btn, self.view_btn, self.del_btn]:
            btn.bind("<Enter>", self.on_enter)
            btn.bind("<Leave>", self.on_leave)

        # ---------- Table ----------
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Treeview",
                        background="#1A1F2B",
                        foreground="#DDE3EC",
                        rowheight=25,
                        fieldbackground="#1A1F2B",
                        font=("Segoe UI", 10))

        style.configure("Treeview.Heading",
                        background="#00C2CB",
                        foreground="#FFFFFF",
                        font=("Segoe UI", 10, "bold"))

        style.map("Treeview",
                  background=[('selected', '#00C2CB')],
                  foreground=[('selected', '#0E1117')])

        self.tree = ttk.Treeview(root, columns=("ID", "Category", "Description", "Amount", "Date"),
                                 show='headings', height=10)
        self.tree.pack(pady=10, fill=tk.BOTH, expand=True)

        for col in ("ID", "Category", "Description", "Amount", "Date"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, width=130)

        # ---------- Total Label ----------
        self.total_label = tk.Label(root, text="Total: ₹0.00", 
                                    font=("Segoe UI", 12, "bold"), 
                                    fg="#00C2CB", bg="#0E1117")
        self.total_label.pack(pady=5)

        # Load initial data
        self.load_expenses()

    # ---------------------- Auto-format Date ----------------------
    def auto_format_date(self, event):
        value = self.date.get().replace("-", "")
        new_value = ""
        if len(value) > 2 and value[2] != '-':
            value = value[:2] + '-' + value[2:]
        if len(value) > 5 and value[5] != '-':
            value = value[:5] + '-' + value[5:]
        new_value = value[:10]
        self.date.delete(0, tk.END)
        self.date.insert(0, new_value)

    # ---------------------- Hover Effects ----------------------
    def on_enter(self, e):
        e.widget.config(fg="#FFFFFF")

    def on_leave(self, e):
        e.widget.config(fg="#00C2CB")

    # ---------------------- Core Functions ----------------------
    def add_expense(self):
        category = self.category.get()
        desc = self.description.get()
        amt = self.amount.get()
        date = self.date.get()

        if not category or not amt or not date:
            messagebox.showwarning("⚠️ Input Error", "Please fill all required fields.")
            return

        try:
            formatted_date = datetime.strptime(date, "%d-%m-%Y").strftime("%d-%m-%Y")
        except ValueError:
            messagebox.showerror("❌ Error", "Date format should be DD-MM-YYYY.")
            return

        try:
            amt = float(amt)
        except ValueError:
            messagebox.showerror("❌ Error", "Amount must be a number.")
            return

        insert_expense(category, desc, amt, formatted_date)
        self.clear_fields()
        self.load_expenses()
        messagebox.showinfo("✅ Success", "Expense added successfully!")

    def load_expenses(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        total = 0.0
        for row in view_expenses():
            self.tree.insert("", tk.END, values=row)
            total += row[3]  # amount column

        self.total_label.config(text=f"Total: ₹{total:.2f}")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("⚠️ Selection Error", "Please select a record to delete.")
            return
        item = self.tree.item(selected[0])
        expense_id = item["values"][0]
        delete_expense(expense_id)
        self.load_expenses()
        messagebox.showinfo("🗑️ Deleted", "Expense deleted successfully.")

    def clear_fields(self):
        self.description.delete(0, tk.END)
        self.amount.delete(0, tk.END)
        self.date.delete(0, tk.END)


# --------------------- MAIN EXECUTION ---------------------
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
