# Personal Expense Tracker

A Spanish-language personal expense tracker built with Python and Clean Architecture. Author: Rodrigo Humanes Mendez. It supports monthly category budgets, expense registration and listing, monthly summaries, SQLite persistence, and text or JSON output.

## Requirements

- Python 3.12 (application requires Python 3.11 or newer)
- pip
- pytest 8.3.5, Ruff 0.11.2, Import Linter 2.1 (development tools)

## Install and run

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m expense_tracker.infrastructure.cli --help
```

Run commands from the project root with `PYTHONPATH=src` in PowerShell, or install the package with `python -m pip install -e .`.

```powershell
$env:PYTHONPATH = "src"
python -m expense_tracker.infrastructure.cli budget Alimentación 1200
python -m expense_tracker.infrastructure.cli add 300 Alimentación 2026-04-10 "Compra semanal"
python -m expense_tracker.infrastructure.cli list 2026 4
python -m expense_tracker.infrastructure.cli --format json summary 2026 4
```

The database is `expenses.sqlite3` in the current directory. Change its location with `--db path\file.sqlite3`. Choose output using `--format text` or `--format json`.

## Business configuration

The ID digits supplied by the author are 98: the alert threshold is 78% and the maximum expense is Bs 1,000. These values are declared once in `domain/rules.py`. Categories: Alimentación, Transporte, Vivienda, Salud, and Entretenimiento.

## Architecture

```text
infrastructure (CLI, composition root) ──> adapters ──> application ──> domain
                                                   application ──> domain
```

- `domain`: entities and business rules; standard library only.
- `application`: use cases, DTOs, and repository protocol.
- `adapters`: SQLite and in-memory repositories plus text/JSON presenter.
- `infrastructure`: CLI and the one place that wires concrete dependencies.

## Quality checks

```powershell
$env:PYTHONPATH = "src"
pytest
ruff format --check .
ruff check .
lint-imports
```

GitHub Actions runs the same checks for pushes and pull requests.

## Sources

- Martin, Robert C. *Clean Architecture: A Craftsman's Guide to Software Structure and Design*.
- Python documentation: https://docs.python.org/3/
- pytest documentation: https://docs.pytest.org/
- Ruff documentation: https://docs.astral.sh/ruff/
- Import Linter documentation: https://import-linter.readthedocs.io/

## Author and course cover details

Author: Rodrigo Humanes Mendez. Career, course, instructor, and teaching assistant details should be completed by the student in the report cover.
