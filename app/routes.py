import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, Response, current_app
from app.models import ExpenseModel, BudgetModel, CATEGORIES

bp = Blueprint('main', __name__)

def get_models():
    db_path = current_app.config['DATABASE']
    return ExpenseModel(db_path), BudgetModel(db_path)

@bp.route('/')
def index():
    expense_model, budget_model = get_models()
    category = request.args.get('category', 'All')
    keyword = request.args.get('keyword', '').strip()

    expenses = expense_model.get_all(category=category, keyword=keyword)
    summary = expense_model.get_summary_metrics()
    budgets = budget_model.get_all_with_usage()

    return render_template(
        'index.html',
        expenses=expenses,
        summary=summary,
        budgets=budgets,
        categories=CATEGORIES,
        selected_category=category,
        keyword=keyword
    )

@bp.route('/expense/add', methods=['POST'])
def add_expense():
    expense_model, _ = get_models()
    title = request.form.get('title')
    amount = request.form.get('amount')
    category = request.form.get('category')
    expense_date = request.form.get('expense_date')
    payment_method = request.form.get('payment_method', 'Credit Card')
    notes = request.form.get('notes', '')

    if title and amount and category and expense_date:
        try:
            amt = float(amount)
            if amt > 0:
                expense_model.add(title, amt, category, expense_date, payment_method, notes)
        except ValueError:
            pass

    return redirect(url_for('main.index'))

@bp.route('/expense/delete/<int:expense_id>', methods=['POST'])
def delete_expense(expense_id):
    expense_model, _ = get_models()
    expense_model.delete(expense_id)
    return redirect(url_for('main.index'))

@bp.route('/budget/set', methods=['POST'])
def set_budget():
    _, budget_model = get_models()
    category = request.form.get('category')
    limit = request.form.get('monthly_limit')
    
    if category and limit:
        try:
            limit_val = float(limit)
            if limit_val >= 0:
                budget_model.set_budget(category, limit_val)
        except ValueError:
            pass

    return redirect(url_for('main.index'))

@bp.route('/api/charts')
def api_charts():
    expense_model, _ = get_models()
    cat_data = expense_model.get_category_breakdown()
    trend_data = expense_model.get_monthly_trends()
    
    return jsonify({
        'categories': cat_data,
        'trends': trend_data
    })

@bp.route('/export/csv')
def export_csv():
    expense_model, _ = get_models()
    expenses = expense_model.get_all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Title', 'Amount ($)', 'Category', 'Date', 'Payment Method', 'Notes'])

    for e in expenses:
        writer.writerow([
            e['id'],
            e['title'],
            f"{e['amount']:.2f}",
            e['category'],
            e['expense_date'],
            e['payment_method'],
            e['notes'] or ''
        ])

    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=expenses_export.csv'}
    )
