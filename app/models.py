from typing import List, Dict, Any, Optional
from app.database import get_connection

CATEGORIES = [
    'Food & Dining',
    'Housing & Utilities',
    'Transportation',
    'Entertainment',
    'Healthcare',
    'Shopping',
    'Education',
    'Other'
]

class ExpenseModel:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_all(self, category: Optional[str] = None, keyword: Optional[str] = None) -> List[Dict[str, Any]]:
        conn = get_connection(self.db_path)
        query = 'SELECT * FROM expenses WHERE 1=1'
        params = []

        if category and category != 'All':
            query += ' AND category = ?'
            params.append(category)
        
        if keyword:
            query += ' AND (title LIKE ? OR notes LIKE ?)'
            wildcard = f'%{keyword}%'
            params.extend([wildcard, wildcard])

        query += ' ORDER BY expense_date DESC, id DESC'
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def add(self, title: str, amount: float, category: str, expense_date: str, payment_method: str, notes: str = '') -> int:
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        cur.execute('''
            INSERT INTO expenses (title, amount, category, expense_date, payment_method, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title.strip(), float(amount), category, expense_date, payment_method, notes.strip()))
        conn.commit()
        expense_id = cur.lastrowid
        conn.close()
        return expense_id

    def delete(self, expense_id: int) -> bool:
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        cur.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
        conn.commit()
        affected = cur.rowcount
        conn.close()
        return affected > 0

    def get_summary_metrics(self) -> Dict[str, Any]:
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        
        total_spent = cur.execute('SELECT COALESCE(SUM(amount), 0) FROM expenses').fetchone()[0]
        total_transactions = cur.execute('SELECT COUNT(*) FROM expenses').fetchone()[0]
        avg_expense = (total_spent / total_transactions) if total_transactions > 0 else 0.0
        highest_expense = cur.execute('SELECT COALESCE(MAX(amount), 0) FROM expenses').fetchone()[0]
        
        conn.close()
        return {
            'total_spent': round(total_spent, 2),
            'total_count': total_transactions,
            'avg_expense': round(avg_expense, 2),
            'highest_expense': round(highest_expense, 2)
        }

    def get_category_breakdown(self) -> List[Dict[str, Any]]:
        conn = get_connection(self.db_path)
        rows = conn.execute('''
            SELECT category, ROUND(SUM(amount), 2) as total
            FROM expenses
            GROUP BY category
            ORDER BY total DESC
        ''').fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_monthly_trends(self) -> List[Dict[str, Any]]:
        conn = get_connection(self.db_path)
        rows = conn.execute('''
            SELECT strftime('%Y-%m', expense_date) as month, ROUND(SUM(amount), 2) as total
            FROM expenses
            WHERE expense_date IS NOT NULL
            GROUP BY month
            ORDER BY month ASC
        ''').fetchall()
        conn.close()
        return [dict(r) for r in rows]

class BudgetModel:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_all_with_usage(self) -> List[Dict[str, Any]]:
        conn = get_connection(self.db_path)
        rows = conn.execute('''
            SELECT b.id, b.category, b.monthly_limit,
                   COALESCE(SUM(e.amount), 0) AS current_spent
            FROM budgets b
            LEFT JOIN expenses e ON b.category = e.category
                 AND strftime('%Y-%m', e.expense_date) = strftime('%Y-%m', 'now')
            GROUP BY b.id, b.category, b.monthly_limit
            ORDER BY b.category ASC
        ''').fetchall()
        conn.close()

        result = []
        for row in rows:
            spent = float(row['current_spent'])
            limit = float(row['monthly_limit'])
            pct = min(round((spent / limit) * 100, 1), 100.0) if limit > 0 else 0.0
            is_over = spent > limit
            result.append({
                'id': row['id'],
                'category': row['category'],
                'monthly_limit': limit,
                'current_spent': spent,
                'percentage': pct,
                'is_over': is_over
            })
        return result

    def set_budget(self, category: str, limit: float):
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        cur.execute('''
            INSERT INTO budgets (category, monthly_limit)
            VALUES (?, ?)
            ON CONFLICT(category) DO UPDATE SET monthly_limit=excluded.monthly_limit
        ''', (category, float(limit)))
        conn.commit()
        conn.close()
