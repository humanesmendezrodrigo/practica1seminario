from expense_tracker.domain.entities import Budget, Expense
from decimal import Decimal


class InMemoryExpenseRepository:
    def __init__(self) -> None:
        self.expenses: list[Expense] = []
        self.budgets: dict[str, Budget] = {}

    def save_expense(self, expense: Expense) -> None:
        self.expenses.append(expense)

    def list_expenses(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        return [e for e in self.expenses if e.spent_on.year == year and e.spent_on.month == month and (category is None or e.category == category)]

    def total_for(self, year: int, month: int, category: str) -> Decimal:
        return sum((e.amount for e in self.list_expenses(year, month, category)), start=Decimal("0"))

    def get_budgets(self) -> dict[str, Budget]:
        return dict(self.budgets)

    def save_budget(self, budget: Budget) -> None:
        self.budgets[budget.category] = budget
