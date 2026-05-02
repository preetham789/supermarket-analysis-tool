import hashlib
import sqlite3
from pathlib import Path

import pandas as pd

try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
except Exception:  # pragma: no cover - keeps the app usable without the package
    mysql = None
    MySQLError = Exception


APP_DIR = Path(__file__).resolve().parent
LOCAL_DB = APP_DIR / "supermarket_local.db"


class Database:
    def __init__(self, host="localhost", user="root", password="", database="supermarket_analysis"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.backend = "mysql"
        self.conn = None
        self._connect()
        self.create_tables()

    def _connect(self):
        if mysql is not None:
            try:
                server = mysql.connector.connect(host=self.host, user=self.user, password=self.password)
                cursor = server.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
                server.commit()
                cursor.close()
                server.close()
                self.conn = mysql.connector.connect(
                    host=self.host, user=self.user, password=self.password, database=self.database
                )
                return
            except MySQLError:
                pass

        self.backend = "sqlite"
        self.conn = sqlite3.connect(LOCAL_DB)

    def create_tables(self):
        cursor = self.conn.cursor()
        if self.backend == "mysql":
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    full_name VARCHAR(100) NOT NULL,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password_hash VARCHAR(64) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sales (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    invoice_id VARCHAR(20) NOT NULL,
                    sale_date DATE NOT NULL,
                    sale_time TIME NOT NULL,
                    item VARCHAR(80) NOT NULL,
                    category VARCHAR(80) NOT NULL,
                    quantity INT NOT NULL,
                    unit_price DECIMAL(10,2) NOT NULL,
                    payment_method VARCHAR(30) NOT NULL,
                    city VARCHAR(50) NOT NULL,
                    revenue DECIMAL(10,2) NOT NULL
                )
                """
            )
        else:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    invoice_id TEXT NOT NULL,
                    sale_date TEXT NOT NULL,
                    sale_time TEXT NOT NULL,
                    item TEXT NOT NULL,
                    category TEXT NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price REAL NOT NULL,
                    payment_method TEXT NOT NULL,
                    city TEXT NOT NULL,
                    revenue REAL NOT NULL
                )
                """
            )
        self.conn.commit()

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, full_name, username, password):
        cursor = self.conn.cursor()
        query = "INSERT INTO users (full_name, username, password_hash) VALUES (%s, %s, %s)"
        params = (full_name.strip(), username.strip(), self._hash_password(password))
        if self.backend == "sqlite":
            query = query.replace("%s", "?")
        try:
            cursor.execute(query, params)
            self.conn.commit()
            return True, "Registration successful. Please login."
        except Exception:
            return False, "Username already exists. Try another username."

    def login_user(self, username, password):
        cursor = self.conn.cursor()
        query = "SELECT full_name FROM users WHERE username=%s AND password_hash=%s"
        params = (username.strip(), self._hash_password(password))
        if self.backend == "sqlite":
            query = query.replace("%s", "?")
        cursor.execute(query, params)
        row = cursor.fetchone()
        return row[0] if row else None

    def clear_sales(self):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM sales")
        self.conn.commit()

    def import_sales_csv(self, csv_path):
        df = pd.read_csv(csv_path)
        required = {
            "invoice_id",
            "sale_date",
            "sale_time",
            "item",
            "category",
            "quantity",
            "unit_price",
            "payment_method",
            "city",
        }
        missing = required.difference(df.columns)
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")

        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
        df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
        df = df.dropna(subset=["quantity", "unit_price"])
        df["quantity"] = df["quantity"].astype(int)
        df["revenue"] = df["quantity"] * df["unit_price"]

        self.clear_sales()
        cursor = self.conn.cursor()
        query = """
            INSERT INTO sales
            (invoice_id, sale_date, sale_time, item, category, quantity, unit_price, payment_method, city, revenue)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        if self.backend == "sqlite":
            query = query.replace("%s", "?")
        records = df[
            [
                "invoice_id",
                "sale_date",
                "sale_time",
                "item",
                "category",
                "quantity",
                "unit_price",
                "payment_method",
                "city",
                "revenue",
            ]
        ].values.tolist()
        cursor.executemany(query, records)
        self.conn.commit()
        return len(records)

    def get_sales_dataframe(self):
        return pd.read_sql_query("SELECT * FROM sales", self.conn)

    def close(self):
        if self.conn:
            self.conn.close()
