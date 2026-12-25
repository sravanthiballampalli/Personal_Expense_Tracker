from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "expense_tracker_secret_key"

# DATABASE CONFIGURATION
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")

CATEGORIES = [
    "Food",
    "Travel",
    "Shopping",
    "Bills",
    "Entertainment",
    "Others"
]

MONTHLY_BUDGET = 10000


# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLE
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()


create_table()


# VALIDATE EXPENSE
def validate_expense(title, amount, category, expense_date):

    if not title:
        return "Expense title is required."

    try:
        amount = float(amount)

        if amount <= 0:
            return "Amount must be greater than zero."

    except (ValueError, TypeError):
        return "Please enter a valid amount."

    if category not in CATEGORIES:
        return "Please select a valid category."

    try:
        datetime.strptime(expense_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        return "Please enter a valid date."

    return None


# ------------------------------------
# DASHBOARD
# ------------------------------------

@app.route("/")
def dashboard():

    conn = get_db_connection()

    total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) AS total
        FROM expenses
    """).fetchone()["total"]

    count = conn.execute("""
        SELECT COUNT(*) AS count
        FROM expenses
    """).fetchone()["count"]

    current_month = date.today().strftime("%Y-%m")

    monthly_total = conn.execute("""
        SELECT COALESCE(SUM(amount), 0) AS monthly_total
        FROM expenses
        WHERE date LIKE ?
    """, (current_month + "%",)).fetchone()["monthly_total"]

    category_totals = conn.execute("""
        SELECT category, SUM(amount) AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()

    highest_category = None

    if category_totals:
        highest_category = category_totals[0]["category"]

    highest_expense = conn.execute("""
        SELECT *
        FROM expenses
        ORDER BY amount DESC
        LIMIT 1
    """).fetchone()

    average = total / count if count > 0 else 0

    expenses = conn.execute("""
        SELECT *
        FROM expenses
        ORDER BY date DESC, id DESC
        LIMIT 10
    """).fetchall()

    conn.close()

    budget_message = None

    if monthly_total > MONTHLY_BUDGET:
        budget_message = "You have exceeded your monthly budget."

    elif monthly_total >= 8000:
        budget_message = "Your monthly spending is reaching the budget limit."

    return render_template(
        "dashboard.html",
        total=total,
        count=count,
        monthly_total=monthly_total,
        category_totals=category_totals,
        highest_category=highest_category,
        highest_expense=highest_expense,
        average=average,
        expenses=expenses,
        budget=MONTHLY_BUDGET,
        budget_message=budget_message
    )


# ------------------------------------
# ADD EXPENSE
# ------------------------------------

@app.route("/add", methods=["GET", "POST"])
def add_expense():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        amount = request.form.get("amount", "").strip()
        category = request.form.get("category", "")
        expense_date = request.form.get("date", "")
        description = request.form.get("description", "").strip()

        error = validate_expense(
            title, amount, category, expense_date
        )

        if error:
            flash(error)
            return redirect(url_for("add_expense"))

        conn = get_db_connection()

        conn.execute("""
            INSERT INTO expenses
            (title, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            float(amount),
            category,
            expense_date,
            description
        ))

        conn.commit()
        conn.close()

        flash("Expense added successfully!")

        return redirect(url_for("dashboard"))

    return render_template(
        "add_expense.html",
        edit_mode=False,
        expense=None
    )


# ------------------------------------
# VIEW, SEARCH AND FILTER EXPENSES
# ------------------------------------

@app.route("/expenses")
def view_expenses():

    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    start_date = request.args.get("start_date", "").strip()
    end_date = request.args.get("end_date", "").strip()

    query = "SELECT * FROM expenses WHERE 1=1"
    params = []

    if search:
        query += " AND title LIKE ?"
        params.append("%" + search + "%")

    if category and category in CATEGORIES:
        query += " AND category = ?"
        params.append(category)

    if start_date:
        query += " AND date >= ?"
        params.append(start_date)

    if end_date:
        query += " AND date <= ?"
        params.append(end_date)

    query += " ORDER BY date DESC, id DESC"

    conn = get_db_connection()

    expenses = conn.execute(query, params).fetchall()

    conn.close()

    return render_template(
        "expenses.html",
        expenses=expenses,
        categories=CATEGORIES,
        search=search,
        selected_category=category,
        start_date=start_date,
        end_date=end_date
    )


# ------------------------------------
# EDIT EXPENSE
# ------------------------------------

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_expense(id):

    conn = get_db_connection()

    expense = conn.execute("""
        SELECT *
        FROM expenses
        WHERE id = ?
    """, (id,)).fetchone()

    if expense is None:
        conn.close()
        flash("Expense not found.")
        return redirect(url_for("view_expenses"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        amount = request.form.get("amount", "").strip()
        category = request.form.get("category", "")
        expense_date = request.form.get("date", "")
        description = request.form.get("description", "").strip()

        error = validate_expense(
            title, amount, category, expense_date
        )

        if error:
            conn.close()
            flash(error)
            return redirect(url_for("edit_expense", id=id))

        conn.execute("""
            UPDATE expenses
            SET title = ?,
                amount = ?,
                category = ?,
                date = ?,
                description = ?
            WHERE id = ?
        """, (
            title,
            float(amount),
            category,
            expense_date,
            description,
            id
        ))

        conn.commit()
        conn.close()

        flash("Expense updated successfully!")

        return redirect(url_for("view_expenses"))

    conn.close()

    return render_template(
        "add_expense.html",
        expense=expense,
        edit_mode=True
    )


# ------------------------------------
# DELETE EXPENSE
# ------------------------------------

@app.route("/delete/<int:id>", methods=["POST"])
def delete_expense(id):

    conn = get_db_connection()

    conn.execute("""
        DELETE FROM expenses
        WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    flash("Expense deleted successfully!")

    return redirect(url_for("view_expenses"))


# ------------------------------------
# TOP 3 HIGHEST EXPENSES
# ------------------------------------

@app.route("/top-expenses")
def top_expenses():

    conn = get_db_connection()

    expenses = conn.execute("""
        SELECT *
        FROM expenses
        ORDER BY amount DESC, date DESC
        LIMIT 3
    """).fetchall()

    conn.close()

    return render_template(
        "top_expenses.html",
        expenses=expenses
    )


# ------------------------------------
# RUN APPLICATION
# ------------------------------------

if __name__ == "__main__":
    app.run(debug=True)