"""Application use cases. Input and output are plain data transfer objects."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from expense_tracker.domain.entities import Budget, Expense
from expense_tracker.domain.rules import ALERT_THRESHOLD_PERCENT, Alert, BudgetStatus, CATEGORIES
from .ports import ExpenseRepository


@dataclass(frozen=True)
class SetBudgetInput:
    category: str
    amount: Decimal


@dataclass(frozen=True)
class RegisterExpenseInput:
    amount: Decimal
    category: str
    spent_on: date
    description: str


@dataclass(frozen=True)
class ExpenseResult:
    expense: Expense
    alert: str
    spent_total: Decimal
    budget: Decimal | None


@dataclass(frozen=True)
class MonthlySummary:
    category: str
    spent: Decimal
    budget: Decimal | None
    remaining: Decimal | None
    status: str


class SetBudget:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: SetBudgetInput) -> Budget:
        budget = Budget(data.category, data.amount)
        self.repository.save_budget(budget)
        return budget


class RegisterExpense:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: RegisterExpenseInput) -> ExpenseResult:
        expense = Expense(data.amount, data.category, data.spent_on, data.description)
        self.repository.save_expense(expense)
        spent = self.repository.total_for(expense.spent_on.year, expense.spent_on.month, expense.category)
        budget = self.repository.get_budgets().get(expense.category)
        if budget is None:
            alert = Alert.NONE
        elif spent > budget.amount:
            alert = Alert.EXCEEDED
        elif spent * 100 >= budget.amount * ALERT_THRESHOLD_PERCENT:
            alert = Alert.NEAR_LIMIT
        else:
            alert = Alert.NONE
        return ExpenseResult(expense, alert.value, spent, budget.amount if budget else None)


class ListExpenses:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, year: int, month: int, category: str | None = None) -> list[Expense]:
        if not 1 <= month <= 12:
            raise ValueError("El mes debe estar entre 1 y 12.")
        return self.repository.list_expenses(year, month, category)


class GetMonthlySummary:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, year: int, month: int) -> list[MonthlySummary]:
        if not 1 <= month <= 12:
            raise ValueError("El mes debe estar entre 1 y 12.")
        budgets = self.repository.get_budgets()
        result = []
        for category in CATEGORIES:
            spent = self.repository.total_for(year, month, category)
            budget = budgets.get(category)
            if budget is None:
                status, remaining = BudgetStatus.NO_BUDGET, None
            else:
                remaining = budget.amount - spent
                if spent > budget.amount:
                    status = BudgetStatus.EXCEEDED
                elif spent * 100 >= budget.amount * ALERT_THRESHOLD_PERCENT:
                    status = BudgetStatus.NEAR_LIMIT
                else:
                    status = BudgetStatus.OK
            result.append(MonthlySummary(category, spent, budget.amount if budget else None, remaining, status.value))
        return result
