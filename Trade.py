import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime

DB_FILE = "shop_inventory_sales.db"


# 1. ዳታቤዝ ማዘጋጀት (የእቃዎች እና የሽያጭ ሠንጠረዦች)
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # የመጋዘን እቃዎች ሠንጠረዥ
    c.execute("""CREATE TABLE IF NOT EXISTS products (
                    pid TEXT PRIMARY KEY,
                    name TEXT,
                    buy_price REAL,
                    sell_price REAL,
                    stock INTEGER
                )""")
    # የሽያጭ መዝገብ ሠንጠረዥ
    c.execute("""CREATE TABLE IF NOT EXISTS sales (
                    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pid TEXT,
                    product_name TEXT,
                    qty INTEGER,
                    total_price REAL,
                    profit REAL,
                    sale_date TEXT
                )""")
    conn.commit()
    conn.close()


class ShopSystemApp:
    def __init__(self, root):
        self.root = root
        self.root.title("የሱቅ ሂሳብ፣ ሽያጭ እና መጋዘን መቆጣጠሪያ ሲስተም (Shop POS & Inventory)")
        self.root.geometry("1180x700")
        self.root.configure(bg="#f1f5f9")

        # ራስጌ (Header)
        header = tk.Frame(root, bg="#0f766e", height=62)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(
            header,
            text="🏪 የሱቅ ሂሳብ፣ ሽያጭ እና መጋዘን መቆጣጠሪያ ሲስተም",
            font=("Segoe UI", 15, "bold"),
            bg="#0f766e",
            fg="white",
        ).pack(side=tk.LEFT, padx=20, pady=15)

        # የላይኛው የሂሳብ ማጠቃለያ ካርዶች (KPI Cards)
        kpi_frame = tk.Frame(root, bg="#f1f5f9")
        kpi_frame.pack(fill=tk.X, padx=15, pady=10)

        # ካርድ 1: ጠቅላላ የእቃ ዓይነት
        c1 = tk.Frame(
            kpi_frame,
            bg="white",
            padx=18,
            pady=10,
            highlightbackground="#cbd5e1",
            highlightthickness=1,
        )
        c1.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        tk.Label(
            c1,
            text="በመጋዘን ያሉ የእቃ ዓይነቶች",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#64748b",
        ).pack(anchor="w")
        self.lbl_total_items = tk.Label(
            c1, text="0", font=("Segoe UI", 18, "bold"), bg="white", fg="#0f172a"
        )
        self.lbl_total_items.pack(anchor="w")

        # ካርድ 2: ጠቅላላ ሽያጭ (ገቢ)
        c2 = tk.Frame(
            kpi_frame,
            bg="white",
            padx=18,
            pady=10,
            highlightbackground="#0284c7",
            highlightthickness=1,
        )
        c2.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=8)
        tk.Label(
            c2,
            text="ጠቅላላ ሽያጭ (Total Revenue)",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#64748b",
        ).pack(anchor="w")
        self.lbl_total_sales = tk.Label(
            c2, text="0.00 ብር", font=("Segoe UI", 18, "bold"), bg="white", fg="#0284c7"
        )
        self.lbl_total_sales.pack(anchor="w")

        # ካርድ 3: ጠቅላላ የተጣራ ትርፍ
        c3 = tk.Frame(
            kpi_frame,
            bg="white",
            padx=18,
            pady=10,
            highlightbackground="#16a34a",
            highlightthickness=1,
        )
        c3.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 0))
        tk.Label(
            c3,
            text="ጠቅላላ የተጣራ ትርፍ (Net Profit)",
            font=("Segoe UI", 9, "bold"),
            bg="white",
            fg="#64748b",
        ).pack(anchor="w")
        self.lbl_total_profit = tk.Label(
            c3, text="0.00 ብር", font=("Segoe UI", 18, "bold"), bg="white", fg="#16a34a"
        )
        self.lbl_total_profit.pack(anchor="w")

        # ታቦች (Tabs)
        style = ttk.Style()
        style.configure("TNotebook.Tab", font=("Segoe UI", 11, "bold"), padding=(15, 6))

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))

        self.tab_pos = ttk.Frame(self.notebook)
        self.tab_inv = ttk.Frame(self.notebook)
        self.tab_rep = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_pos, text="1. ሽያጭ መመዝገቢያ (POS / Make Sale)")
        self.notebook.add(self.tab_inv, text="2. የመጋዘን እቃዎች (Inventory)")
        self.notebook.add(self.tab_rep, text="3. የሽያጭ ታሪክ እና ሪፖርት (Sales Report)")

        self.setup_pos_tab()
        self.setup_inventory_tab()
        self.setup_report_tab()
        self.refresh_all()

    # ---------------- TAB 1: ሽያጭ መመዝገቢያ (POS) ----------------
    def setup_pos_tab(self):
        main = tk.Frame(self.tab_pos, bg="#f8fafc", padx=20, pady=20)
        main.pack(fill=tk.BOTH, expand=True)

        # የግራ ሽያጭ መፈጸሚያ ቅጽ
        pos_card = tk.LabelFrame(
            main,
            text="አዲስ ሽያጭ መመዝገቢያ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            padx=20,
            pady=20,
        )
        pos_card.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

        tk.Label(
            pos_card, text="የሚሸጠውን እቃ ይምረጡ:", font=("Segoe UI", 10, "bold"), bg="white"
        ).grid(row=0, column=0, sticky="w", pady=8)
        self.sale_prod_combo = ttk.Combobox(
            pos_card, font=("Segoe UI", 10), width=28, state="readonly"
        )
        self.sale_prod_combo.grid(row=1, column=0, pady=(0, 12))
        self.sale_prod_combo.bind("<<ComboboxSelected>>", self.update_sale_preview)

        tk.Label(
            pos_card,
            text="የሚሸጥ ብዛት (Quantity):",
            font=("Segoe UI", 10, "bold"),
            bg="white",
        ).grid(row=2, column=0, sticky="w", pady=8)
        self.sale_qty_entry = tk.Entry(
            pos_card, font=("Segoe UI", 11), width=30, relief=tk.SOLID, bd=1
        )
        self.sale_qty_entry.insert(0, "1")
        self.sale_qty_entry.grid(row=3, column=0, pady=(0, 12), ipady=3)
        self.sale_qty_entry.bind("<KeyRelease>", self.update_sale_preview)

        self.lbl_unit_price = tk.Label(
            pos_card,
            text="የአንዱ መሸጫ ዋጋ፦ 0.00 ብር",
            font=("Segoe UI", 10),
            bg="white",
            fg="#334155",
        )
        self.lbl_unit_price.grid(row=4, column=0, sticky="w", pady=4)

        self.lbl_avail_stock = tk.Label(
            pos_card,
            text="በመጋዘን ያለ ብዛት፦ 0",
            font=("Segoe UI", 10),
            bg="white",
            fg="#334155",
        )
        self.lbl_avail_stock.grid(row=5, column=0, sticky="w", pady=4)

        self.lbl_calc_total = tk.Label(
            pos_card,
            text="ጠቅላላ ሂሳብ፦ 0.00 ብር",
            font=("Segoe UI", 13, "bold"),
            bg="#ecfdf5",
            fg="#047857",
            padx=10,
            pady=8,
        )
        self.lbl_calc_total.grid(row=6, column=0, sticky="ew", pady=15)

        sell_btn = tk.Button(
            pos_card,
            text="💰 ሽያጩን አጽድቅ እና መዝግብ",
            font=("Segoe UI", 11, "bold"),
            bg="#0f766e",
            fg="white",
            pady=8,
            cursor="hand2",
            command=self.process_sale,
        )
        sell_btn.grid(row=7, column=0, sticky="ew", pady=10)

        # የቀኝ የዛሬ ሽያጮች ፈጣን እይታ
        right_card = tk.LabelFrame(
            main,
            text="የቅርብ ጊዜ ሽያጮች (Recent Sales)",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            padx=15,
            pady=15,
        )
        right_card.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        cols = ("ID", "Product", "Qty", "Total", "Profit", "Date")
        self.pos_tree = ttk.Treeview(
            right_card, columns=cols, show="headings", height=15
        )
        headers = ["መለያ", "የእቃ ስም", "ብዛት", "ጠቅላላ ዋጋ (ብር)", "ትርፍ (ብር)", "ሰዓት እና ቀን"]
        widths = (60, 200, 80, 130, 120, 160)

        for c, h, w in zip(cols, headers, widths):
            self.pos_tree.heading(c, text=h)
            self.pos_tree.column(c, width=w, anchor="center")

        self.pos_tree.pack(fill=tk.BOTH, expand=True)

    # ---------------- TAB 2: የመጋዘን እቃዎች (Inventory) ----------------
    def setup_inventory_tab(self):
        main = tk.Frame(self.tab_inv, bg="#f8fafc", padx=15, pady=15)
        main.pack(fill=tk.BOTH, expand=True)

        # ግራ ቅጽ
        form = tk.LabelFrame(
            main,
            text="አዲስ እቃ መመዝገቢያ / ማደሻ",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            padx=15,
            pady=15,
        )
        form.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))

        self.inv_inputs = {}
        fields = [
            ("የእቃ ኮድ (Code/ID):", "pid"),
            ("የእቃው ስም:", "name"),
            ("የመግዣ ዋጋ (Buy Price):", "buy"),
            ("የመሸጫ ዋጋ (Sell Price):", "sell"),
            ("የገባ ብዛት (Stock Qty):", "stock"),
        ]

        for idx, (lbl, key) in enumerate(fields):
            tk.Label(form, text=lbl, font=("Segoe UI", 10), bg="white").grid(
                row=idx, column=0, sticky="w", pady=7
            )
            ent = tk.Entry(form, font=("Segoe UI", 10), width=22, relief=tk.SOLID, bd=1)
            ent.grid(row=idx, column=1, pady=7, padx=(10, 0), ipady=2)
            self.inv_inputs[key] = ent

        tk.Button(
            form,
            text="💾 እቃውን መዝግብ / አድስ",
            font=("Segoe UI", 10, "bold"),
            bg="#16a34a",
            fg="white",
            pady=7,
            command=self.save_product,
        ).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(15, 5))
        tk.Button(
            form,
            text="🧹 ቅጹን አጽዳ",
            font=("Segoe UI", 10),
            bg="#64748b",
            fg="white",
            pady=5,
            command=self.clear_inv_form,
        ).grid(row=6, column=0, columnspan=2, sticky="ew")

        # ቀኝ ሠንጠረዥ
        table_box = tk.LabelFrame(
            main,
            text="በመጋዘን ያሉ እቃዎች ዝርዝር (ለማስተካከል ክሊክ ያድርጉ)",
            font=("Segoe UI", 11, "bold"),
            bg="white",
            padx=10,
            pady=10,
        )
        table_box.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        top_bar = tk.Frame(table_box, bg="white")
        top_bar.pack(fill=tk.X, pady=(0, 10))
        tk.Label(top_bar, text="እቃ ፈልግ:", font=("Segoe UI", 10), bg="white").pack(
            side=tk.LEFT
        )
        self.inv_search = tk.Entry(
            top_bar, font=("Segoe UI", 10), width=25, relief=tk.SOLID, bd=1
        )
        self.inv_search.pack(side=tk.LEFT, padx=8)
        self.inv_search.bind("<KeyRelease>", lambda e: self.load_inventory())

        tk.Button(
            top_bar,
            text="🗑️ የተመረጠውን እቃ አጥፋ",
            font=("Segoe UI", 9, "bold"),
            bg="#dc2626",
            fg="white",
            command=self.delete_product,
        ).pack(side=tk.RIGHT)

        cols = ("Code", "Name", "BuyPrice", "SellPrice", "Stock", "Status")
        self.inv_tree = ttk.Treeview(
            table_box, columns=cols, show="headings", height=16
        )
        headers = ["ኮድ", "የእቃ ስም", "መግዣ ዋጋ", "መሸጫ ዋጋ", "ያለ ብዛት", "ሁኔታ"]
        widths = (80, 200, 110, 110, 90, 150)

        for c, h, w in zip(cols, headers, widths):
            self.inv_tree.heading(c, text=h)
            self.inv_tree.column(c, width=w, anchor="center")

        self.inv_tree.bind("<<TreeviewSelect>>", self.fill_inv_for_edit)
        self.inv_tree.pack(fill=tk.BOTH, expand=True)

    # ---------------- TAB 3: የሽያጭ ሪፖርት (Report & Excel) ----------------
    def setup_report_tab(self):
        main = tk.Frame(self.tab_rep, bg="white", padx=15, pady=15)
        main.pack(fill=tk.BOTH, expand=True)

        bar = tk.Frame(main, bg="white")
        bar.pack(fill=tk.X, pady=(0, 10))
        tk.Label(
            bar, text="ሙሉ የሽያጭ እና የትርፍ መዝገብ", font=("Segoe UI", 12, "bold"), bg="white"
        ).pack(side=tk.LEFT)
        tk.Button(
            bar,
            text="📊 ሪፖርቱን ወደ Excel አውርድ",
            font=("Segoe UI", 10, "bold"),
            bg="#15803d",
            fg="white",
            padx=12,
            pady=4,
            command=self.export_sales_excel,
        ).pack(side=tk.RIGHT)

        cols = ("ID", "Code", "Product", "Qty", "Total", "Profit", "Date")
        self.rep_tree = ttk.Treeview(main, columns=cols, show="headings", height=18)
        headers = [
            "የሽያጭ ID",
            "የእቃ ኮድ",
            "የእቃ ስም",
            "የተሸጠ ብዛት",
            "ጠቅላላ ዋጋ (ብር)",
            "የተገኘ ትርፍ (ብር)",
            "ቀን እና ሰዓት",
        ]
        widths = (80, 90, 220, 110, 140, 140, 180)

        for c, h, w in zip(cols, headers, widths):
            self.rep_tree.heading(c, text=h)
            self.rep_tree.column(c, width=w, anchor="center")

        self.rep_tree.pack(fill=tk.BOTH, expand=True)

    # ---------------- ተግባራት (Functions) ----------------
    def save_product(self):
        pid = self.inv_inputs["pid"].get().strip()
        name = self.inv_inputs["name"].get().strip()
        if not pid or not name:
            messagebox.showwarning("ያልተሟላ", "እባክዎ የእቃውን ኮድ እና ስም ያስገቡ!")
            return
        try:
            buy = float(self.inv_inputs["buy"].get().strip())
            sell = float(self.inv_inputs["sell"].get().strip())
            stock = int(self.inv_inputs["stock"].get().strip())
            if buy < 0 or sell < 0 or stock < 0:
                messagebox.showerror("ስህተት", "ዋጋ እና ብዛት ከዜሮ በታች መሆን አይችሉም!")
                return
        except ValueError:
            messagebox.showerror("ስህተት", "እባክዎ ለዋጋ እና ለብዛት ትክክለኛ ቁጥር ያስገቡ!")
            return

        conn = sqlite3.connect(DB_FILE)
        conn.execute(
            "INSERT OR REPLACE INTO products VALUES (?, ?, ?, ?, ?)",
            (pid, name, buy, sell, stock),
        )
        conn.commit()
        conn.close()

        self.clear_inv_form()
        self.refresh_all()
        messagebox.showinfo("ተሳክቷል", f"'{name}' በመጋዘን ውስጥ ተመዝግቧል!")

    def fill_inv_for_edit(self, event):
        sel = self.inv_tree.selection()
        if not sel:
            return
        row_id = sel[-1]
        self.clear_inv_form()
        self.inv_inputs["pid"].insert(0, str(self.inv_tree.set(row_id, "Code")))
        self.inv_inputs["name"].insert(0, str(self.inv_tree.set(row_id, "Name")))
        self.inv_inputs["buy"].insert(0, str(self.inv_tree.set(row_id, "BuyPrice")))
        self.inv_inputs["sell"].insert(0, str(self.inv_tree.set(row_id, "SellPrice")))
        self.inv_inputs["stock"].insert(0, str(self.inv_tree.set(row_id, "Stock")))

    def delete_product(self):
        sel = self.inv_tree.selection()
        if not sel:
            messagebox.showwarning("ምርጫ የለም", "እባክዎ የሚጠፋውን እቃ ይምረጡ!")
            return
        row_id = sel[-1]
        pid = str(self.inv_tree.set(row_id, "Code"))
        name = str(self.inv_tree.set(row_id, "Name"))
        if messagebox.askyesno("ማረጋገጫ", f"'{name}' (ኮድ: {pid}) ከመጋዘን ይጥፋ?"):
            conn = sqlite3.connect(DB_FILE)
            conn.execute("DELETE FROM products WHERE pid = ?", (pid,))
            conn.commit()
            conn.close()
            self.clear_inv_form()
            self.refresh_all()

    def clear_inv_form(self):
        for ent in self.inv_inputs.values():
            ent.delete(0, tk.END)

    def update_sale_preview(self, event=None):
        selected = self.sale_prod_combo.get()
        if not selected or " - " not in selected:
            return
        pid, _, _ = selected.partition(" - ")
        conn = sqlite3.connect(DB_FILE)
        row = conn.execute(
            "SELECT sell_price, stock FROM products WHERE pid = ?", (pid,)
        ).fetchone()
        conn.close()
        if row:
            sell_price, stock = row
            self.lbl_unit_price.config(text=f"የአንዱ መሸጫ ዋጋ፦ {sell_price:,.2f} ብር")
            self.lbl_avail_stock.config(text=f"በመጋዘን ያለ ብዛት፦ {stock}")
            try:
                qty = int(self.sale_qty_entry.get().strip())
                tot = sell_price * qty if qty > 0 else 0.0
                self.lbl_calc_total.config(text=f"ጠቅላላ ሂሳብ፦ {tot:,.2f} ብር")
            except ValueError:
                self.lbl_calc_total.config(text="ጠቅላላ ሂሳብ፦ 0.00 ብር")

    def process_sale(self):
        selected = self.sale_prod_combo.get()
        if not selected or " - " not in selected:
            messagebox.showwarning("ምርጫ የለም", "እባክዎ መጀመሪያ የሚሸጠውን እቃ ይምረጡ!")
            return
        try:
            qty = int(self.sale_qty_entry.get().strip())
            if qty <= 0:
                messagebox.showerror("ስህተት", "የሚሸጥ ብዛት ቢያንስ 1 መሆን አለበት!")
                return
        except ValueError:
            messagebox.showerror("ስህተት", "እባክዎ ለብዛት ትክክለኛ ቁጥር ያስገቡ!")
            return

        pid, _, _ = selected.partition(" - ")
        conn = sqlite3.connect(DB_FILE)
        prod = conn.execute(
            "SELECT name, buy_price, sell_price, stock FROM products WHERE pid = ?",
            (pid,),
        ).fetchone()
        if not prod:
            conn.close()
            return

        name, buy_price, sell_price, stock = prod
        if qty > stock:
            conn.close()
            messagebox.showerror(
                "ክምችት አይበቃም", f"በመጋዘን ውስጥ ያለው '{name}' ብዛት {stock} ብቻ ነው!"
            )
            return

        total_price = round(sell_price * qty, 2)
        profit = round((sell_price - buy_price) * qty, 2)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

        conn.execute("UPDATE products SET stock = stock - ? WHERE pid = ?", (qty, pid))
        conn.execute(
            "INSERT INTO sales (pid, product_name, qty, total_price, profit, sale_date) VALUES (?, ?, ?, ?, ?, ?)",
            (pid, name, qty, total_price, profit, now_str),
        )
        conn.commit()
        conn.close()

        self.sale_qty_entry.delete(0, tk.END)
        self.sale_qty_entry.insert(0, "1")
        self.refresh_all()
        messagebox.showinfo(
            "ሽያጭ ተመዝግቧል", f"የ{qty} '{name}' ሽያጭ ({total_price:,.2f} ብር) ተመዝግቧል!"
        )

    def load_inventory(self):
        for r in self.inv_tree.get_children():
            self.inv_tree.delete(r)
        query = self.inv_search.get().strip().lower()
        conn = sqlite3.connect(DB_FILE)
        rows = conn.execute(
            "SELECT pid, name, buy_price, sell_price, stock FROM products ORDER BY name ASC"
        ).fetchall()
        conn.close()

        combo_list = []
        for pid, name, buy, sell, stock in rows:
            combo_list.append(f"{pid} - {name}")
            if query in name.lower() or query in pid.lower():
                status = "⚠️ እያለቀ ነው (Low)" if stock <= 3 else "✅ በቂ ክምችት አለ"
                self.inv_tree.insert(
                    "",
                    tk.END,
                    values=(pid, name, f"{buy:.2f}", f"{sell:.2f}", stock, status),
                )

        self.sale_prod_combo["values"] = combo_list
        if combo_list and not self.sale_prod_combo.get():
            self.sale_prod_combo.current(0)
            self.update_sale_preview()

    def refresh_all(self):
        self.load_inventory()

        for r in self.pos_tree.get_children():
            self.pos_tree.delete(r)
        for r in self.rep_tree.get_children():
            self.rep_tree.delete(r)

        conn = sqlite3.connect(DB_FILE)
        (prod_count,) = conn.execute("SELECT COUNT(*) FROM products").fetchone()
        sales_rows = conn.execute(
            "SELECT sale_id, pid, product_name, qty, total_price, profit, sale_date FROM sales ORDER BY sale_id DESC"
        ).fetchall()
        conn.close()

        total_rev = sum(tot for _, _, _, _, tot, _, _ in sales_rows)
        total_prof = sum(prof for _, _, _, _, _, prof, _ in sales_rows)

        self.lbl_total_items.config(text=str(prod_count))
        self.lbl_total_sales.config(text=f"{total_rev:,.2f} ብር")
        self.lbl_total_profit.config(text=f"{total_prof:,.2f} ብር")

        for sid, pid, pname, qty, tot, prof, sdate in sales_rows:
            self.pos_tree.insert(
                "",
                tk.END,
                values=(sid, pname, qty, f"{tot:,.2f}", f"{prof:,.2f}", sdate),
            )
            self.rep_tree.insert(
                "",
                tk.END,
                values=(sid, pid, pname, qty, f"{tot:,.2f}", f"{prof:,.2f}", sdate),
            )

    def export_sales_excel(self):
        rows = [self.rep_tree.item(i)["values"] for i in self.rep_tree.get_children()]
        if not rows:
            messagebox.showwarning("ባዶ መረጃ", "ወደ Excel የሚወርድ የሽያጭ መረጃ የለም!")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Excel CSV File", "*.csv")],
            initialfile="shop_sales_report.csv",
        )
        if path:
            headers = [
                self.rep_tree.heading(c)["text"] for c in self.rep_tree["columns"]
            ]
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            messagebox.showinfo(
                "ተሳክቷል", "የሱቁ የሽያጭ ሪፖርት በExcel (CSV) ፋይል በተሳካ ሁኔታ ወርዷል!"
            )


if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = ShopSystemApp(root)
    root.mainloop()
