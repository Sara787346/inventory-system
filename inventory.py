
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

DB = "inventory.db"


# ---------- DATABASE ----------
def connect():
    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            quantity INTEGER,
            location TEXT,
            date_added TEXT
        )
    """)

    columns = [
        row[1] for row in
        conn.execute("PRAGMA table_info(items)").fetchall()
    ]

    if "date_added" not in columns:
        conn.execute(
            "ALTER TABLE items ADD COLUMN date_added TEXT"
        )

    conn.commit()
    return conn


# ---------- MAIN WINDOW ----------
root = tk.Tk()
root.title("Inventory Management System")
root.geometry("1100x650")
root.configure(bg="#f1f5f9")
root.resizable(True, True)


# ---------- STYLING ----------
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#1e293b",
    rowheight=30,
    fieldbackground="white",
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="#1e3a5f",
    foreground="white",
    font=("Arial", 10, "bold")
)

style.map(
    "Treeview",
    background=[("selected", "#bfdbfe")],
    foreground=[("selected", "#1e293b")]
)


# ---------- TITLE ----------
title = tk.Label(
    root,
    text="INVENTORY MANAGEMENT SYSTEM",
    font=("Arial", 22, "bold"),
    bg="#1e3a5f",
    fg="white",
    pady=18
)
title.pack(fill="x")


# ---------- MAIN CONTAINER ----------
main = tk.Frame(root, bg="#f1f5f9")
main.pack(fill="both", expand=True, padx=20, pady=15)


# ---------- LEFT FORM ----------
form = tk.LabelFrame(
    main,
    text=" Item Details ",
    font=("Arial", 12, "bold"),
    bg="white",
    fg="#1e3a5f",
    padx=15,
    pady=15
)
form.pack(side="left", fill="y", padx=(0, 15))


def create_label(text, row):
    tk.Label(
        form,
        text=text,
        font=("Arial", 10, "bold"),
        bg="white"
    ).grid(row=row, column=0, sticky="w", pady=8)


create_label("Item Name:", 0)
name_entry = tk.Entry(form, font=("Arial", 11), width=23)
name_entry.grid(row=0, column=1, pady=8)

create_label("Category:", 1)
category_combo = ttk.Combobox(
    form,
    values=["Book", "Game", "Equipment"],
    state="readonly",
    font=("Arial", 10),
    width=20
)
category_combo.grid(row=1, column=1, pady=8)
category_combo.set("Book")

create_label("Quantity:", 2)
quantity_entry = tk.Entry(form, font=("Arial", 11), width=23)
quantity_entry.grid(row=2, column=1, pady=8)

create_label("Location:", 3)
location_entry = tk.Entry(form, font=("Arial", 11), width=23)
location_entry.grid(row=3, column=1, pady=8)


# ---------- CLEAR FORM ----------
def clear_form():
    name_entry.delete(0, tk.END)
    quantity_entry.delete(0, tk.END)
    location_entry.delete(0, tk.END)
    category_combo.set("Book")
    search_entry.delete(0, tk.END)


# ---------- REFRESH TABLE ----------
def refresh_table(keyword=""):
    for row in tree.get_children():
        tree.delete(row)

    conn = connect()

    if keyword:
        rows = conn.execute("""
            SELECT id, name, category, quantity,
                   location, date_added
            FROM items
            WHERE name LIKE ?
            ORDER BY category
        """, (f"%{keyword}%",)).fetchall()
    else:
        rows = conn.execute("""
            SELECT id, name, category, quantity,
                   location, date_added
            FROM items
            ORDER BY category
        """).fetchall()

    conn.close()

    for row in rows:
        tag = "low" if row[3] <= 1 else "normal"
        tree.insert(
            "",
            tk.END,
            values=(
                row[0],
                row[1],
                row[2],
                row[3],
                row[4] or "",
                row[5] or "Unknown"
            ),
            tags=(tag,)
        )

    count_label.config(text=f"Total Items: {len(rows)}")


# ---------- ADD ITEM ----------
def add_item():
    name = name_entry.get().strip()
    category = category_combo.get()
    quantity = quantity_entry.get().strip()
    location = location_entry.get().strip()

    if not name or not quantity:
        messagebox.showwarning(
            "Missing Information",
            "Please enter item name and quantity!"
        )
        return

    try:
        quantity = int(quantity)

        if quantity < 0:
            messagebox.showwarning(
                "Invalid Quantity",
                "Quantity cannot be negative!"
            )
            return

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Quantity must be a number!"
        )
        return

    conn = connect()

    conn.execute("""
        INSERT INTO items
        (name, category, quantity, location, date_added)
        VALUES (?, ?, ?, ?, ?)
    """, (
        name,
        category,
        quantity,
        location,
        date.today().strftime("%Y-%m-%d")
    ))

    conn.commit()
    conn.close()

    messagebox.showinfo("Success", "Item added successfully!")

    clear_form()
    refresh_table()


# ---------- GET SELECTED ITEM ----------
def get_selected():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning(
            "No Selection",
            "Please select an item from the table!"
        )
        return None

    return tree.item(selected[0])["values"]


# ---------- SELECT ITEM ----------
def select_item(event):
    selected = get_selected()

    if selected is None:
        return

    clear_form()

    name_entry.insert(0, selected[1])
    category_combo.set(selected[2])
    quantity_entry.insert(0, selected[3])
    location_entry.insert(0, selected[4])


tree = None


# ---------- UPDATE QUANTITY ----------
def update_quantity():
    selected = get_selected()

    if selected is None:
        return

    try:
        new_qty = int(quantity_entry.get())

        if new_qty < 0:
            messagebox.showwarning(
                "Invalid Quantity",
                "Quantity cannot be negative!"
            )
            return

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Please enter a valid quantity!"
        )
        return

    conn = connect()

    cursor = conn.execute(
        "UPDATE items SET quantity=? WHERE id=?",
        (new_qty, selected[0])
    )

    conn.commit()
    conn.close()

    if cursor.rowcount:
        messagebox.showinfo(
            "Success",
            "Quantity updated successfully!"
        )

    clear_form()
    refresh_table()


# ---------- DELETE ITEM ----------
def delete_item():
    selected = get_selected()

    if selected is None:
        return

    confirm = messagebox.askyesno(
        "Confirm Delete",
        f"Are you sure you want to delete {selected[1]}?"
    )

    if confirm:
        conn = connect()

        conn.execute(
            "DELETE FROM items WHERE id=?",
            (selected[0],)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Deleted",
            "Item deleted successfully!"
        )

        clear_form()
        refresh_table()


# ---------- SEARCH ----------
def search_items():
    keyword = search_entry.get().strip()
    refresh_table(keyword)


# ---------- SHOW ALL ----------
def show_all():
    search_entry.delete(0, tk.END)
    refresh_table()


# ---------- BUTTONS ----------
def create_button(parent, text, color, command):
    return tk.Button(
        parent,
        text=text,
        bg=color,
        fg="white",
        activebackground=color,
        activeforeground="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        cursor="hand2",
        width=15,
        pady=8,
        command=command
    )


create_button(
    form, "ADD ITEM", "#16a34a", add_item
).grid(row=4, column=0, columnspan=2, pady=(20, 8))

create_button(
    form, "UPDATE QUANTITY", "#2563eb", update_quantity
).grid(row=5, column=0, columnspan=2, pady=8)

create_button(
    form, "DELETE ITEM", "#dc2626", delete_item
).grid(row=6, column=0, columnspan=2, pady=8)

create_button(
    form, "CLEAR FORM", "#64748b", clear_form
).grid(row=7, column=0, columnspan=2, pady=8)


# ---------- RIGHT INVENTORY SECTION ----------
right = tk.Frame(main, bg="#f1f5f9")
right.pack(side="right", fill="both", expand=True)


# ---------- SEARCH BAR ----------
search_frame = tk.LabelFrame(
    right,
    text=" Search Inventory ",
    font=("Arial", 11, "bold"),
    bg="white",
    padx=10,
    pady=10
)
search_frame.pack(fill="x", pady=(0, 12))

search_entry = tk.Entry(
    search_frame,
    font=("Arial", 11)
)
search_entry.pack(
    side="left",
    fill="x",
    expand=True,
    padx=5
)

create_button(
    search_frame, "SEARCH", "#2563eb", search_items
).pack(side="left", padx=5)

create_button(
    search_frame, "SHOW ALL", "#64748b", show_all
).pack(side="left", padx=5)


# ---------- INVENTORY TABLE ----------
table_frame = tk.Frame(right, bg="white")
table_frame.pack(fill="both", expand=True)

columns = (
    "ID",
    "Name",
    "Category",
    "Quantity",
    "Location",
    "Date Added"
)

tree = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings"
)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=100)

tree.column("ID", width=45)
tree.column("Name", width=130)
tree.column("Category", width=100)
tree.column("Quantity", width=75)
tree.column("Location", width=110)
tree.column("Date Added", width=105)

tree.tag_configure(
    "low",
    background="#fee2e2",
    foreground="#991b1b"
)

tree.tag_configure(
    "normal",
    background="white",
    foreground="#1e293b"
)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=tree.yview
)

tree.configure(yscrollcommand=scrollbar.set)

tree.pack(
    side="left",
    fill="both",
    expand=True
)

scrollbar.pack(side="right", fill="y")

tree.bind("<<TreeviewSelect>>", select_item)


# ---------- FOOTER ----------
count_label = tk.Label(
    right,
    text="Total Items: 0",
    font=("Arial", 11, "bold"),
    bg="#f1f5f9",
    fg="#1e3a5f",
    anchor="w"
)
count_label.pack(fill="x", pady=10)


# ---------- START ----------
connect()
refresh_table()

root.mainloop()
