"""Console interface and the single dependency composition root."""

import argparse
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

from expense_tracker.adapters.presenter import present
from expense_tracker.adapters.sqlite_repository import SQLiteExpenseRepository
from expense_tracker.application.use_cases import (
    GetMonthlySummary,
    ListExpenses,
    RegisterExpense,
    RegisterExpenseInput,
    SetBudget,
    SetBudgetInput,
)
from expense_tracker.domain.rules import ALERT_THRESHOLD_PERCENT, AUTHOR_NAME, CATEGORIES, MAX_EXPENSE_BS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=f"Control de gastos personales de {AUTHOR_NAME}")
    parser.add_argument("--db", default="expenses.sqlite3", help="Ruta del archivo SQLite")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Formato de salida")
    sub = parser.add_subparsers(dest="command", required=True)
    budget = sub.add_parser("budget", help="Definir presupuesto mensual")
    budget.add_argument("category", choices=CATEGORIES)
    budget.add_argument("amount", type=Decimal)
    expense = sub.add_parser("add", help="Registrar gasto")
    expense.add_argument("amount", type=Decimal)
    expense.add_argument("category", choices=CATEGORIES)
    expense.add_argument("date", type=date.fromisoformat)
    expense.add_argument("description")
    listing = sub.add_parser("list", help="Listar gastos de un mes")
    listing.add_argument("year", type=int)
    listing.add_argument("month", type=int)
    listing.add_argument("--category", choices=CATEGORIES)
    summary = sub.add_parser("summary", help="Resumen mensual por categoría")
    summary.add_argument("year", type=int)
    summary.add_argument("month", type=int)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # All concrete dependency wiring lives here.
    repository = SQLiteExpenseRepository(Path(args.db))
    try:
        if args.command == "budget":
            result = SetBudget(repository).execute(SetBudgetInput(args.category, args.amount))
        elif args.command == "add":
            result = RegisterExpense(repository).execute(RegisterExpenseInput(args.amount, args.category, args.date, args.description))
        elif args.command == "list":
            result = ListExpenses(repository).execute(args.year, args.month, args.category)
        else:
            result = GetMonthlySummary(repository).execute(args.year, args.month)
        if args.command == "add" and result.alert != "SIN ALERTA":
            header = f"Alerta ({ALERT_THRESHOLD_PERCENT}%): {result.alert}\n"
        else:
            header = ""
        print(header + present(result, args.format))
        return 0
    except (ValueError, InvalidOperation) as exc:
        print(f"Error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
