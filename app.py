import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import numpy as np
import pandas as pd
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from database import APP_DIR, Database


DATASET_PATH = APP_DIR / "supermarket_sales.csv"

COLORS = {
    "page": "#eef3f6",
    "surface": "#ffffff",
    "ink": "#162331",
    "muted": "#607080",
    "primary": "#176b87",
    "primary_dark": "#0f3d56",
    "accent": "#f4a261",
    "success": "#2a9d8f",
    "line": "#d8e2e8",
    "soft": "#f7fafb",
}


class SupermarketApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supermarket Data Analysis Tool")
        self.geometry("1180x760")
        self.minsize(1040, 680)
        self.configure(bg=COLORS["page"])
        self.configure_styles()
        self.db = None
        self.current_user = None
        self._build_loading_screen()
        self.after(1000, self._initialize_app)

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TEntry", padding=9, fieldbackground="white", bordercolor=COLORS["line"])
        style.configure("TButton", padding=(14, 9), font=("Segoe UI", 10, "bold"))
        style.configure(
            "Primary.TButton",
            foreground="white",
            background=COLORS["primary"],
            bordercolor=COLORS["primary"],
            focusthickness=0,
        )
        style.map("Primary.TButton", background=[("active", COLORS["primary_dark"])])
        style.configure(
            "Secondary.TButton",
            foreground=COLORS["primary_dark"],
            background="#e8f1f4",
            bordercolor="#c9dde5",
            focusthickness=0,
        )
        style.map("Secondary.TButton", background=[("active", "#d9e9ef")])
        style.configure("Treeview", rowheight=30, font=("Segoe UI", 10), borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e8f1f4", foreground=COLORS["ink"])
        style.map("Treeview", background=[("selected", COLORS["primary"])])
        style.configure("TProgressbar", troughcolor="#25506b", background=COLORS["accent"], bordercolor="#25506b")

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def _build_loading_screen(self):
        self.clear()
        frame = tk.Frame(self, bg=COLORS["primary_dark"])
        frame.pack(fill="both", expand=True)
        badge = tk.Frame(frame, bg=COLORS["accent"], width=76, height=6)
        badge.pack(pady=(180, 26))
        tk.Label(
            frame,
            text="Supermarket Data Analysis Tool",
            fg="white",
            bg=COLORS["primary_dark"],
            font=("Segoe UI", 30, "bold"),
        ).pack(pady=(0, 12))
        tk.Label(
            frame,
            text="Creating database, tables, and loading dashboard resources...",
            fg="#d9e7ef",
            bg=COLORS["primary_dark"],
            font=("Segoe UI", 13),
        ).pack(pady=10)
        progress = ttk.Progressbar(frame, mode="indeterminate", length=360)
        progress.pack(pady=30)
        progress.start(12)

    def _initialize_app(self):
        self.db = Database(
            host=os.getenv("MYSQL_HOST", "localhost"),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "supermarket_analysis"),
        )
        if self.db.get_sales_dataframe().empty and DATASET_PATH.exists():
            self.db.import_sales_csv(DATASET_PATH)
        self.show_login()

    def panel(self, title):
        self.clear()
        shell = tk.Frame(self, bg=COLORS["page"])
        shell.pack(fill="both", expand=True)
        header = tk.Frame(shell, bg=COLORS["primary_dark"], height=76)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=title, bg=COLORS["primary_dark"], fg="white", font=("Segoe UI", 22, "bold")).pack(
            side="left", padx=34
        )
        tk.Label(
            header,
            text="Supermarket Data Analysis",
            bg=COLORS["primary_dark"],
            fg="#cfe0e8",
            font=("Segoe UI", 10, "bold"),
        ).pack(side="right", padx=34)
        wrapper = tk.Frame(shell, bg=COLORS["page"])
        wrapper.pack(fill="both", expand=True, padx=34, pady=26)
        return wrapper

    def surface(self, parent, padx=34, pady=30):
        frame = tk.Frame(parent, bg=COLORS["surface"], padx=padx, pady=pady, highlightthickness=1, highlightbackground=COLORS["line"])
        return frame

    def show_login(self):
        wrapper = self.panel("Login")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_columnconfigure(1, weight=1)
        wrapper.grid_rowconfigure(0, weight=1)

        intro = tk.Frame(wrapper, bg=COLORS["primary"], padx=34, pady=34)
        intro.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=24)
        tk.Label(intro, text="Sales Intelligence", bg=COLORS["primary"], fg="white", font=("Segoe UI", 26, "bold")).pack(anchor="w")
        tk.Label(
            intro,
            text="Track daily sales, top products, peak purchase times, and revenue trends from one dashboard.",
            bg=COLORS["primary"],
            fg="#e5f2f6",
            font=("Segoe UI", 13),
            justify="left",
            wraplength=430,
        ).pack(anchor="w", pady=(18, 28))
        for text in ["Secure user login", "MySQL database tables", "CSV upload and export", "Visual sales graphs"]:
            tk.Label(intro, text=text, bg=COLORS["primary"], fg="white", font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=8)

        form = self.surface(wrapper, padx=38, pady=36)
        form.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=24)
        form.grid_columnconfigure(1, weight=1)
        tk.Label(form, text="Welcome Back", bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 20, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        tk.Label(
            form,
            text=f"Database mode: {self.db.backend.upper()}",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
        ).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(6, 28)
        )

        username = self.entry(form, "Username", 2)
        password = self.entry(form, "Password", 3, show="*")

        def login():
            if not username.get().strip() or not password.get():
                messagebox.showerror("Validation", "Username and password are required.")
                return
            full_name = self.db.login_user(username.get(), password.get())
            if not full_name:
                messagebox.showerror("Login failed", "Invalid username or password.")
                return
            self.current_user = full_name
            self.show_dashboard()

        ttk.Button(form, text="Login", style="Primary.TButton", command=login).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(26, 10)
        )
        ttk.Button(form, text="Create New Account", style="Secondary.TButton", command=self.show_register).grid(
            row=5, column=0, columnspan=2, sticky="ew"
        )

    def show_register(self):
        wrapper = self.panel("Registration")
        form = self.surface(wrapper, padx=42, pady=36)
        form.pack(pady=30)
        form.grid_columnconfigure(1, weight=1)
        tk.Label(form, text="Create Account", bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 20, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w"
        )
        tk.Label(
            form,
            text="Your registration is saved in the users table.",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 24))
        full_name = self.entry(form, "Full Name", 2)
        username = self.entry(form, "Username", 3)
        password = self.entry(form, "Password", 4, show="*")
        confirm = self.entry(form, "Confirm Password", 5, show="*")

        def register():
            if not full_name.get().strip() or not username.get().strip() or not password.get():
                messagebox.showerror("Validation", "All fields are required.")
                return
            if len(username.get().strip()) < 4:
                messagebox.showerror("Validation", "Username must contain at least 4 characters.")
                return
            if len(password.get()) < 6:
                messagebox.showerror("Validation", "Password must contain at least 6 characters.")
                return
            if password.get() != confirm.get():
                messagebox.showerror("Validation", "Passwords do not match.")
                return
            ok, msg = self.db.register_user(full_name.get(), username.get(), password.get())
            if ok:
                messagebox.showinfo("Success", msg)
                self.show_login()
            else:
                messagebox.showerror("Registration failed", msg)

        ttk.Button(form, text="Register", style="Primary.TButton", command=register).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(24, 10)
        )
        ttk.Button(form, text="Back to Login", style="Secondary.TButton", command=self.show_login).grid(
            row=7, column=0, columnspan=2, sticky="ew"
        )

    def entry(self, parent, label, row, show=None):
        tk.Label(parent, text=label, bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 11, "bold")).grid(
            row=row, column=0, sticky="w", pady=10
        )
        field = ttk.Entry(parent, width=36, show=show)
        field.grid(row=row, column=1, sticky="ew", padx=(18, 0), pady=10)
        return field

    def show_dashboard(self):
        wrapper = self.panel("User Dashboard")
        top = self.surface(wrapper, padx=22, pady=18)
        top.pack(fill="x", pady=(0, 16))
        tk.Label(
            top,
            text=f"Welcome, {self.current_user}",
            bg=COLORS["surface"],
            fg=COLORS["ink"],
            font=("Segoe UI", 16, "bold"),
        ).pack(side="left")
        tk.Label(
            top,
            text="Analyze uploaded supermarket transactions",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(18, 0))
        ttk.Button(top, text="Upload CSV", style="Primary.TButton", command=self.upload_csv).pack(side="right", padx=(8, 0))
        ttk.Button(top, text="Download CSV", style="Secondary.TButton", command=self.download_csv).pack(side="right", padx=4)
        ttk.Button(top, text="Logout", style="Secondary.TButton", command=self.show_login).pack(side="right", padx=4)

        df = self.prepare_dataframe()
        if df.empty:
            tk.Label(wrapper, text="No sales data found. Upload a CSV file to begin.", bg=COLORS["page"], font=("Segoe UI", 14)).pack()
            return

        summary = self.calculate_summary(df)
        cards = tk.Frame(wrapper, bg=COLORS["page"])
        cards.pack(fill="x", pady=8)
        accents = [COLORS["success"], COLORS["primary"], COLORS["accent"], "#8a5cf6", "#d1495b"]
        for index, (title, value) in enumerate(summary.items()):
            card = self.metric_card(cards, title, value, accents[index % len(accents)])
            card.pack(side="left", fill="x", expand=True, padx=5)

        lower = tk.Frame(wrapper, bg=COLORS["page"])
        lower.pack(fill="both", expand=True, pady=(10, 0))
        table_frame = self.surface(lower, padx=0, pady=0)
        table_frame.pack(side="left", fill="both", expand=False, padx=(0, 8))
        table_frame.configure(width=520)
        table_frame.pack_propagate(False)
        self.build_report_table(table_frame, df)
        chart_frame = self.surface(lower, padx=0, pady=0)
        chart_frame.pack(side="right", fill="both", expand=True, padx=(8, 0))
        self.build_charts(chart_frame, df)

    def metric_card(self, parent, title, value, accent):
        card = tk.Frame(parent, bg=COLORS["surface"], padx=16, pady=14, highlightthickness=1, highlightbackground=COLORS["line"])
        tk.Frame(card, bg=accent, width=42, height=4).pack(anchor="w", pady=(0, 12))
        tk.Label(card, text=title.upper(), bg=COLORS["surface"], fg=COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(
            card,
            text=value,
            bg=COLORS["surface"],
            fg=COLORS["ink"],
            font=("Segoe UI", 14, "bold"),
            wraplength=170,
            justify="left",
        ).pack(anchor="w", pady=(6, 0))
        return card

    def prepare_dataframe(self):
        df = self.db.get_sales_dataframe()
        if df.empty:
            return df
        df["sale_date"] = pd.to_datetime(df["sale_date"])
        parsed_time = pd.to_timedelta(df["sale_time"].astype(str), errors="coerce")
        fallback_time = pd.to_datetime(df["sale_time"].astype(str), errors="coerce").dt.hour
        df["hour"] = parsed_time.dt.components["hours"].fillna(fallback_time).fillna(0).astype(int)
        df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce").fillna(df["quantity"] * df["unit_price"])
        return df

    def calculate_summary(self, df):
        most_sold = df.groupby("item")["quantity"].sum().idxmax()
        peak_hour = int(df.groupby("hour")["revenue"].sum().idxmax())
        daily = df.groupby(df["sale_date"].dt.date)["revenue"].sum()
        return {
            "Most Sold Item": most_sold,
            "Total Revenue": f"Rs. {df['revenue'].sum():,.2f}",
            "Average Bill": f"Rs. {np.mean(df['revenue']):,.2f}",
            "Peak Sales Time": f"{peak_hour:02d}:00 - {peak_hour + 1:02d}:00",
            "Best Sales Day": f"{daily.idxmax()}",
        }

    def build_report_table(self, parent, df):
        heading = tk.Frame(parent, bg=COLORS["surface"])
        heading.pack(fill="x", padx=16, pady=(14, 8))
        tk.Label(heading, text="Daily Sales Report", bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 14, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            heading,
            text="Orders, quantity sold, and revenue by date",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))
        report = (
            df.groupby(df["sale_date"].dt.date)
            .agg(orders=("invoice_id", "count"), quantity=("quantity", "sum"), revenue=("revenue", "sum"))
            .reset_index()
            .sort_values("sale_date", ascending=False)
        )
        tree = ttk.Treeview(parent, columns=("date", "orders", "qty", "revenue"), show="headings", height=14)
        for col, text, width in [
            ("date", "Date", 120),
            ("orders", "Orders", 90),
            ("qty", "Items Sold", 100),
            ("revenue", "Revenue", 130),
        ]:
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor="center")
        tree.tag_configure("odd", background=COLORS["soft"])
        tree.tag_configure("even", background=COLORS["surface"])
        for _, row in report.iterrows():
            tag = "even" if len(tree.get_children()) % 2 == 0 else "odd"
            tree.insert(
                "",
                "end",
                values=(row["sale_date"], int(row["orders"]), int(row["quantity"]), f"Rs. {row['revenue']:,.2f}"),
                tags=(tag,),
            )
        tree.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def build_charts(self, parent, df):
        heading = tk.Frame(parent, bg=COLORS["surface"])
        heading.pack(fill="x", padx=16, pady=(14, 6))
        tk.Label(heading, text="Graphical Dashboard", bg=COLORS["surface"], fg=COLORS["ink"], font=("Segoe UI", 14, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            heading,
            text="Product demand, revenue trend, sales timing, and category split",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))
        fig = Figure(figsize=(7.4, 5.5), dpi=100, constrained_layout=True)
        fig.patch.set_facecolor(COLORS["surface"])
        ax1 = fig.add_subplot(221)
        item_sales = df.groupby("item")["quantity"].sum().sort_values(ascending=False).head(6)
        item_sales.plot(kind="bar", ax=ax1, color=COLORS["success"])
        ax1.set_title("Top Items", fontsize=11, pad=10)
        ax1.tick_params(axis="x", labelrotation=30, labelsize=8)
        ax1.tick_params(axis="y", labelsize=8)
        ax1.set_xlabel("")

        ax2 = fig.add_subplot(222)
        daily = df.groupby(df["sale_date"].dt.date)["revenue"].sum()
        day_positions = np.arange(len(daily))
        ax2.plot(day_positions, daily.values, color="#d1495b", marker="o", linewidth=2)
        tick_positions = day_positions[::3]
        ax2.set_xticks(tick_positions)
        ax2.set_xticklabels([daily.index[i].strftime("%b %d") for i in tick_positions])
        ax2.set_title("Daily Revenue", fontsize=11, pad=10)
        ax2.tick_params(axis="x", labelrotation=0, labelsize=8)
        ax2.tick_params(axis="y", labelsize=8)
        ax2.set_xlabel("")

        ax3 = fig.add_subplot(223)
        hourly = df.groupby("hour")["revenue"].sum()
        hourly.plot(kind="bar", ax=ax3, color=COLORS["primary"])
        ax3.set_title("Peak Sales Time", fontsize=11, pad=10)
        ax3.set_xlabel("Hour")
        ax3.tick_params(axis="x", labelrotation=0, labelsize=8)
        ax3.tick_params(axis="y", labelsize=8)

        ax4 = fig.add_subplot(224)
        category = df.groupby("category")["revenue"].sum().sort_values(ascending=True)
        category_colors = [
            "#83c5be",
            "#2a9d8f",
            "#f6bd60",
            "#f4a261",
            "#8a5cf6",
            "#6c757d",
            "#d1495b",
            "#176b87",
            "#b56576",
            "#3d5a80",
        ]
        ax4.barh(category.index, category.values, color=category_colors[: len(category)])
        ax4.set_title("Revenue by Category", fontsize=11, pad=10)
        ax4.set_xlabel("Revenue")
        ax4.tick_params(axis="x", labelsize=8)
        ax4.tick_params(axis="y", labelsize=8)
        for ax in [ax1, ax2, ax3, ax4]:
            ax.set_facecolor(COLORS["soft"])
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            ax.spines["left"].set_color("#c8d6dd")
            ax.spines["bottom"].set_color("#c8d6dd")
        for ax in [ax1, ax2, ax3]:
            ax.grid(axis="y", color="#dfe8ed", linewidth=0.8)
        ax4.grid(axis="x", color="#dfe8ed", linewidth=0.8)
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def upload_csv(self):
        path = filedialog.askopenfilename(title="Choose CSV dataset", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            rows = self.db.import_sales_csv(path)
            messagebox.showinfo("Dataset uploaded", f"{rows} rows imported successfully.")
            self.show_dashboard()
        except Exception as exc:
            messagebox.showerror("Upload failed", str(exc))

    def download_csv(self):
        path = filedialog.asksaveasfilename(
            title="Save current dataset",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="supermarket_sales_export.csv",
        )
        if not path:
            return
        df = self.db.get_sales_dataframe()
        df.to_csv(path, index=False)
        messagebox.showinfo("Download complete", f"CSV saved to:\n{path}")


if __name__ == "__main__":
    app = SupermarketApp()
    app.mainloop()
