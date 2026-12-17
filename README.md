# Modern Expense Tracker

A full-featured, sleek personal expense tracker built with Python, Flask, SQLite, and Chart.js.

## Features

- **Clean, Responsive Dashboard**: Real-time spending insights, budget progress, and quick statistics.
- **Interactive Visualizations**: Expense breakdown by category (Doughnut) and monthly spending trends (Bar chart) powered by Chart.js.
- **Expense Management**: Add, view, filter, and delete transactions with category, date, and payment method.
- **Monthly Category Budgets**: Set spending limits per category with dynamic warning bars when near or over budget.
- **Search & Filtering**: Filter by category, keyword, and date range instantly.
- **CSV Export**: One-click export of expense records.
- **Seed Data**: Automatically populates sample transactions on first run for immediate exploration.

## Project Structure

```text
├── app/
│   ├── __init__.py          # Application factory
│   ├── database.py          # SQLite connection and migration helpers
│   ├── models.py            # Expense and Budget data layer
│   ├── routes.py            # Dashboard and API endpoints
│   ├── templates/
│   │   ├── base.html        # Shared layout with Tailwind CSS & Heroicons
│   │   └── index.html       # Main responsive tracker dashboard
│   └── static/
│       └── js/
│           └── dashboard.js # Chart.js rendering & client interactions
├── tests/
│   └── test_main.py         # Comprehensive unit & integration tests
├── main.py                  # Server entry point
├── requirements.txt         # Dependencies
└── .gitignore
```

## Getting Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python main.py
```
Navigate to `http://127.0.0.1:5000` in your web browser.

### 3. Run Tests
```bash
pytest tests/
```
