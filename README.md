Personal Expense Tracker

Project Description

Personal Expense Tracker is a web-based application developed using Python Flask and SQLite. It helps users record, manage, track, and analyze their daily expenses through a simple dashboard.

Features

- Dashboard displaying total expenses and monthly expenses.
- Add new expenses with title, amount, category, date, and description.
- Edit and delete expense records.
- Search expenses by title.
- Filter expenses by category and date range.
- View category-wise expense analysis.
- Pie chart for expense visualization.
- Display average and highest individual expense.
- Show the top 3 highest expenses.
- Monthly budget tracking with alerts.

Technologies Used

- Python
- Flask
- SQLite Database
- HTML
- CSS
- JavaScript
- Chart.js

Project Structure

Personal_Expense_Tracker/
│
├── app.py
├── database.db
├── requirements.txt
│
├── templates/
│   ├── dashboard.html
│   ├── add_expense.html
│   ├── expenses.html
│   └── top_expenses.html
│
└── static/
    ├── style.css
    └── script.js

Database

SQLite is used to store expense details.

The expenses table contains:

- ID
- Title
- Amount
- Category
- Date
- Description

Budget Tracking

The monthly budget is set to ₹10,000.

- At ₹8,000 or above: A budget warning is displayed.
- Above ₹10,000: An exceeded-budget alert is displayed.

Installation and Setup

1. Install Python on your computer.
2. Open the project folder in VS Code.
3. Open the terminal.
4. Create a virtual environment:

python -m venv venv

5. Activate the virtual environment:

venv\Scripts\activate

6. Install the required package:

pip install -r requirements.txt

7. Run the application:

python app.py

8. Open the following URL in your browser:

http://127.0.0.1:5000/

Conclusion

The Personal Expense Tracker provides an easy way to manage daily expenses, monitor monthly spending, and understand spending patterns through charts and analytics.