import os
import tempfile
import pytest
from app import create_app
from app.models import ExpenseModel, BudgetModel

@pytest.fixture
def app():
    db_fd, db_path = tempfile.mkstemp()
    app = create_app({
        'TESTING': True,
        'DATABASE': db_path,
    })

    yield app

    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    return app.test_client()

def test_index_dashboard_render(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Expensify' in response.data
    assert b'Total Expenditure' in response.data

def test_add_expense(client, app):
    response = client.post('/expense/add', data={
        'title': 'Coffee Shop',
        'amount': '4.50',
        'category': 'Food & Dining',
        'expense_date': '2025-01-15',
        'payment_method': 'Cash',
        'notes': 'Espresso with friend'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Coffee Shop' in response.data

    with app.app_context():
        model = ExpenseModel(app.config['DATABASE'])
        all_expenses = model.get_all(keyword='Coffee')
        assert len(all_expenses) >= 1
        assert all_expenses[0]['amount'] == 4.50

def test_delete_expense(client, app):
    with app.app_context():
        model = ExpenseModel(app.config['DATABASE'])
        exp_id = model.add('Item to Delete', 15.00, 'Other', '2025-01-20', 'Debit Card')
    
    response = client.post(f'/expense/delete/{exp_id}', follow_redirects=True)
    assert response.status_code == 200
    assert b'Item to Delete' not in response.data

def test_budget_creation_and_update(client, app):
    response = client.post('/budget/set', data={
        'category': 'Education',
        'monthly_limit': '450.00'
    }, follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        b_model = BudgetModel(app.config['DATABASE'])
        budgets = {b['category']: b['monthly_limit'] for b in b_model.get_all_with_usage()}
        assert budgets.get('Education') == 450.00

def test_api_charts_endpoint(client):
    response = client.get('/api/charts')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'categories' in json_data
    assert 'trends' in json_data
    assert isinstance(json_data['categories'], list)

def test_csv_export(client):
    response = client.get('/export/csv')
    assert response.status_code == 200
    assert response.headers['Content-Type'] == 'text/csv; charset=utf-8'
    assert 'attachment; filename=expenses_export.csv' in response.headers['Content-Disposition']
    assert b'Title' in response.data
    assert b'Amount ($)' in response.data
