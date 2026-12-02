import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_BASE = "http://127.0.0.1:8000/api"


class EquipmentAdminApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NTC Equipment Custodian - Administrative Dashboard")
        self.root.geometry("1080x660")
        self.root.configure(bg="#f1f5f9")

        # Header Bar
        header = tk.Frame(self.root, bg="#1e3a8a", height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_lbl = tk.Label(
            header,
            text="NTC Equipment Custodian — Administrative Console",
            bg="#1e3a8a",
            fg="white",
            font=("Segoe UI", 14, "bold")
        )
        title_lbl.pack(side="left", padx=20)

        refresh_btn = tk.Button(
            header,
            text="Refresh All Data",
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=self.refresh_all
        )
        refresh_btn.pack(side="right", padx=20)

        # Notebook Tabs
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#f1f5f9", borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[14, 8])
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=14)

        self.tab_requests = tk.Frame(self.notebook, bg="white")
        self.tab_inventory = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.tab_requests, text="  Borrowing Requests  ")
        self.notebook.add(self.tab_inventory, text="  Equipment Inventory  ")

        self.build_requests_tab()
        self.build_inventory_tab()

        # Load initial data from Django API
        self.refresh_all()

    # ---------------- TAB 1: BORROWING REQUESTS ----------------
    def build_requests_tab(self):
        columns = ("id", "borrower", "equipment", "qty", "borrow_date", "return_date", "status")
        self.req_tree = ttk.Treeview(self.tab_requests, columns=columns, show="headings", height=15)

        headers = {
            "id": ("ID", 55),
            "borrower": ("Borrower", 150),
            "equipment": ("Equipment Item", 230),
            "qty": ("Qty", 70),
            "borrow_date": ("Borrow Date", 120),
            "return_date": ("Return Date", 120),
            "status": ("Status", 120),
        }
        for col, (text, width) in headers.items():
            self.req_tree.heading(col, text=text)
            self.req_tree.column(col, width=width, anchor="center")

        self.req_tree.pack(fill="both", expand=True, padx=15, pady=(15, 10))

        # Action Buttons
        btn_frame = tk.Frame(self.tab_requests, bg="white")
        btn_frame.pack(fill="x", padx=15, pady=(0, 15))

        tk.Button(
            btn_frame,
            text="Approve Request",
            bg="#16a34a",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=lambda: self.update_request_status("Approved")
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_frame,
            text="Reject Request",
            bg="#dc2626",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=lambda: self.update_request_status("Rejected")
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            btn_frame,
            text="Mark as Returned",
            bg="#0284c7",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=lambda: self.update_request_status("Returned")
        ).pack(side="left")

    # ---------------- TAB 2: EQUIPMENT INVENTORY ----------------
    def build_inventory_tab(self):
        form_frame = tk.LabelFrame(
            self.tab_inventory,
            text=" Add New School Equipment ",
            bg="white",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10
        )
        form_frame.pack(fill="x", padx=15, pady=(12, 10))

        tk.Label(form_frame, text="Item Name:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=0, padx=5, pady=5)
        self.entry_name = tk.Entry(form_frame, width=26, font=("Segoe UI", 10))
        self.entry_name.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Category:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=2, padx=5, pady=5)
        self.entry_category = tk.Entry(form_frame, width=18, font=("Segoe UI", 10))
        self.entry_category.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form_frame, text="Total Qty:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=4, padx=5, pady=5)
        self.entry_qty = tk.Entry(form_frame, width=8, font=("Segoe UI", 10))
        self.entry_qty.grid(row=0, column=5, padx=5, pady=5)

        tk.Label(form_frame, text="Condition:", bg="white", font=("Segoe UI", 9, "bold")).grid(row=0, column=6, padx=5, pady=5)
        self.combo_condition = ttk.Combobox(form_frame, values=["Good", "Fair", "Needs Repair"], width=13, state="readonly")
        self.combo_condition.set("Good")
        self.combo_condition.grid(row=0, column=7, padx=5, pady=5)

        add_btn = tk.Button(
            form_frame,
            text="+ Add Item",
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=4,
            relief="flat",
            cursor="hand2",
            command=self.add_equipment
        )
        add_btn.grid(row=0, column=8, padx=10, pady=5)

        # Inventory Treeview
        columns = ("id", "name", "category", "total", "available", "condition")
        self.inv_tree = ttk.Treeview(self.tab_inventory, columns=columns, show="headings", height=13)

        headers = {
            "id": ("ID", 60),
            "name": ("Equipment Name", 280),
            "category": ("Category", 180),
            "total": ("Total Stock", 120),
            "available": ("Available Stock", 130),
            "condition": ("Condition", 140),
        }
        for col, (text, width) in headers.items():
            self.inv_tree.heading(col, text=text)
            self.inv_tree.column(col, width=width, anchor="center")

        self.inv_tree.pack(fill="both", expand=True, padx=15, pady=(0, 6))

        # Red Delete Button
        del_btn = tk.Button(
            self.tab_inventory,
            text="Delete Selected Item",
            bg="#dc2626",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=6,
            relief="flat",
            cursor="hand2",
            command=self.delete_selected_item
        )
        del_btn.pack(anchor="e", padx=15, pady=(4, 14))

    # ---------------- API COMMUNICATION METHODS ----------------
    def refresh_all(self):
        self.load_requests()
        self.load_inventory()

    def load_requests(self):
        try:
            res = requests.get(f"{API_BASE}/requests/", timeout=5)
            res.raise_for_status()
            data = res.json().get("requests", [])

            for row in self.req_tree.get_children():
                self.req_tree.delete(row)

            for r in data:
                self.req_tree.insert("", "end", values=(
                    r["id"],
                    r["borrower"],
                    r["equipment"],
                    r["quantity"],
                    r["borrow_date"],
                    r["return_date"],
                    r["status"]
                ))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Could not load requests:\n{e}")

    def load_inventory(self):
        try:
            res = requests.get(f"{API_BASE}/inventory/", timeout=5)
            res.raise_for_status()
            data = res.json().get("inventory", [])

            for row in self.inv_tree.get_children():
                self.inv_tree.delete(row)

            for item in data:
                self.inv_tree.insert("", "end", values=(
                    item["id"],
                    item["name"],
                    item["category"],
                    item["total_quantity"],
                    item["available_quantity"],
                    item["condition"]
                ))
        except Exception as e:
            messagebox.showerror("Connection Error", f"Could not load inventory:\n{e}")

    def update_request_status(self, new_status):
        selected = self.req_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a borrowing request from the table first.")
            return

        values = self.req_tree.item(selected[0], "values")
        record_id = values[0]

        try:
            res = requests.post(
                f"{API_BASE}/requests/{record_id}/status/",
                json={"status": new_status},
                timeout=5
            )
            if res.status_code == 200:
                messagebox.showinfo("Success", f"Request #{record_id} marked as {new_status}.")
                self.refresh_all()
            else:
                msg = res.json().get("message", res.text)
                messagebox.showerror("Action Failed", msg)
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def add_equipment(self):
        name = self.entry_name.get().strip()
        category = self.entry_category.get().strip() or "General"
        qty_str = self.entry_qty.get().strip()
        condition = self.combo_condition.get()

        if not name or not qty_str.isdigit() or int(qty_str) <= 0:
            messagebox.showwarning("Invalid Input", "Please enter a valid equipment name and positive quantity.")
            return

        payload = {
            "name": name,
            "category": category,
            "total_quantity": int(qty_str),
            "condition": condition
        }

        try:
            res = requests.post(f"{API_BASE}/inventory/add/", json=payload, timeout=5)
            if res.status_code == 200:
                messagebox.showinfo("Added", f"'{name}' added to school equipment inventory.")
                self.entry_name.delete(0, tk.END)
                self.entry_category.delete(0, tk.END)
                self.entry_qty.delete(0, tk.END)
                self.refresh_all()
            else:
                messagebox.showerror("Error", f"Failed to add equipment: {res.text}")
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def delete_selected_item(self):
        selected = self.inv_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select an equipment item from the table to delete.")
            return

        values = self.inv_tree.item(selected[0], "values")
        item_id, item_name = values[0], values[1]

        if not messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{item_name}'?"):
            return

        try:
            response = requests.post(f"{API_BASE}/inventory/{item_id}/delete/", timeout=5)
            if response.status_code == 200:
                messagebox.showinfo("Deleted", f"'{item_name}' has been removed from inventory.")
                self.refresh_all()
            else:
                messagebox.showerror("Error", f"Failed to delete item: {response.text}")
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = EquipmentAdminApp(root)
    root.mainloop()