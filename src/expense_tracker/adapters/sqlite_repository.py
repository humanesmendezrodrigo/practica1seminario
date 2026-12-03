import sqlite3
from datetime import date
from decimal import Decimal
from pathlib import Path

from expense_tracker.domain.entities import Budget, Expense


class SQLiteExpenseRepository:
    """Persistent adapter; schema and SQL stay outside the application core."""

    def __init__(self, path: str | Path) -> None:
        self.path = str(path)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY, amount TEXT NOT NULL, category TEXT NOT NULL, spent_on TEXT NOT NULL, description TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS budgets (category TEXT PRIMARY KEY, amount TEXT NOT NULL)")

    def _connect(self):
        return sqlite3.connect(self.path)

    def save_expense(self, expense: Expense) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO expenses(amount,category,spent_on,description) VALUES(?,?,?,?)", (str(expense.amount), expense.category, expense.spent_on.isoformat(), expense.description))

    def list_expenses(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        start = date(year, month, 1).isoformat()
        end = date(year + (month == 12), month % 12 + 1, 1).isoformat()
        query = "SELECT amount,category,spent_on,description FROM expenses WHERE spent_on >= ? AND spent_on < ?"
        params: tuple = (start, end)
        if category is not None:
            query += " AND category = ?"
            params += (category,)
        with self._connect() as db:
            rows = db.execute(query, params).fetchall()
        return [Expense(Decimal(row[0]), row[1], date.fromisoformat(row[2]), row[3]) for row in rows]

    def total_for(self, year: int, month: int, category: str) -> Decimal:
        return sum((e.amount for e in self.list_expenses(year, month, category)), start=Decimal("0"))

    def get_budgets(self) -> dict[str, Budget]:
        with self._connect() as db:
            rows = db.execute("SELECT category,amount FROM budgets").fetchall()
        return {category: Budget(category, Decimal(amount)) for category, amount in rows}

    def save_budget(self, budget: Budget) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO budgets(category,amount) VALUES(?,?) ON CONFLICT(category) DO UPDATE SET amount=excluded.amount", (budget.category, str(budget.amount)))
