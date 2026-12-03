from datetime import date, timedelta
from decimal import Decimal

import pytest

from expense_tracker.adapters.memory_repository import InMemoryExpenseRepository
from expense_tracker.adapters.sqlite_repository import SQLiteExpenseRepository
from expense_tracker.application.use_cases import (
    GetMonthlySummary,
    ListExpenses,
    RegisterExpense,
    RegisterExpenseInput,
    SetBudget,
    SetBudgetInput,
)
from expense_tracker.domain.entities import Budget, Expense
from expense_tracker.domain.rules import CATEGORIES, BusinessError


def input_for(amount="20", category=CATEGORIES[0], spent_on=None):
    return RegisterExpenseInput(Decimal(amount), category, spent_on or date.today(), "Compra")


def test_expense_requires_positive_amount():
    with pytest.raises(BusinessError, match="mayor que cero"):
        Expense(Decimal("0"), CATEGORIES[0], date.today(), "x")


def test_expense_rejects_negative_amount():
    with pytest.raises(BusinessError):
        Expense(Decimal("-1"), CATEGORIES[0], date.today(), "x")


def test_expense_rejects_amount_over_maximum():
    with pytest.raises(BusinessError, match="máximo"):
        Expense(Decimal("1000.01"), CATEGORIES[0], date.today(), "x")


def test_expense_accepts_maximum_amount():
    assert Expense(Decimal("1000"), CATEGORIES[0], date.today(), "x").amount == Decimal("1000")


def test_category_must_be_known():
    with pytest.raises(BusinessError, match="Categoría inválida"):
        Expense(Decimal("1"), "Otra", date.today(), "x")


def test_date_cannot_be_future():
    with pytest.raises(BusinessError, match="futura"):
        Expense(Decimal("1"), CATEGORIES[0], date.today() + timedelta(days=1), "x")


def test_budget_must_be_positive():
    with pytest.raises(BusinessError):
        Budget(CATEGORIES[0], Decimal("0"))


def test_set_budget_persists_in_memory():
    repo = InMemoryExpenseRepository()
    SetBudget(repo).execute(SetBudgetInput(CATEGORIES[0], Decimal("100")))
    assert repo.get_budgets()[CATEGORIES[0]].amount == Decimal("100")


def test_registration_alerts_near_limit():
    repo = InMemoryExpenseRepository()
    SetBudget(repo).execute(SetBudgetInput(CATEGORIES[0], Decimal("100")))
    result = RegisterExpense(repo).execute(input_for("78"))
    assert result.alert == "CERCA DEL LÍMITE"


def test_registration_alerts_exceeded_and_saves_expense():
    repo = InMemoryExpenseRepository()
    SetBudget(repo).execute(SetBudgetInput(CATEGORIES[0], Decimal("100")))
    result = RegisterExpense(repo).execute(input_for("101"))
    assert result.alert == "EXCEDIDO"
    assert len(repo.expenses) == 1


def test_no_budget_means_no_alert():
    result = RegisterExpense(InMemoryExpenseRepository()).execute(input_for())
    assert result.alert == "SIN ALERTA"


def test_list_expenses_filters_month_and_category():
    repo = InMemoryExpenseRepository()
    RegisterExpense(repo).execute(input_for("10", CATEGORIES[0], date(2026, 4, 1)))
    RegisterExpense(repo).execute(input_for("15", CATEGORIES[1], date(2026, 4, 2)))
    assert len(ListExpenses(repo).execute(2026, 4, CATEGORIES[0])) == 1


def test_summary_reports_no_budget_and_totals():
    repo = InMemoryExpenseRepository()
    RegisterExpense(repo).execute(input_for("25", CATEGORIES[0], date(2026, 4, 1)))
    summary = GetMonthlySummary(repo).execute(2026, 4)
    assert summary[0].spent == Decimal("25.0")
    assert summary[1].status == "SIN PRESUPUESTO"


def test_sqlite_persists_expense_and_budget_after_reopen(tmp_path):
    db_path = tmp_path / "expenses.db"
    repo = SQLiteExpenseRepository(db_path)
    SetBudget(repo).execute(SetBudgetInput(CATEGORIES[0], Decimal("200")))
    RegisterExpense(repo).execute(input_for("32", CATEGORIES[0], date(2026, 4, 2)))
    reopened = SQLiteExpenseRepository(db_path)
    assert len(reopened.list_expenses(2026, 4)) == 1
    assert reopened.get_budgets()[CATEGORIES[0]].amount == Decimal("200")
