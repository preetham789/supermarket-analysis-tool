# Supermarket Data Analysis Tool

Python Tkinter desktop application for supermarket purchase analysis.

## Features

- Loading screen with automatic database and table creation
- Registration screen saved in a `users` table
- Login screen validates registered username and password
- Dashboard with:
  - Most sold item
  - Daily sales report
  - Peak sales time
  - Revenue summary
  - Matplotlib graph dashboard
- CSV upload and current dataset download
- Seed dataset with more than 100 rows
- MySQL support with SQLite fallback for demonstration

## Setup

```bash
pip install -r requirements.txt
```

Start MySQL and optionally set credentials:

```bash
set MYSQL_HOST=localhost
set MYSQL_USER=root
set MYSQL_PASSWORD=your_password
set MYSQL_DATABASE=supermarket_analysis
```

Run:

```bash
python app.py
```

If MySQL is unavailable, the app uses `supermarket_local.db` so the project can still be tested.
