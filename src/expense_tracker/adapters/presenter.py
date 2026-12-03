import json
from dataclasses import asdict, is_dataclass
from datetime import date
from decimal import Decimal
from enum import Enum

from expense_tracker.domain.rules import AUTHOR_NAME


def _plain(value):
    if is_dataclass(value):
        return {key: _plain(item) for key, item in asdict(value).items()}
    if isinstance(value, (date, Decimal, Enum)):
        return str(value.value if isinstance(value, Enum) else value)
    if isinstance(value, list):
        return [_plain(item) for item in value]
    return value


def present(value, output_format: str = "text") -> str:
    data = _plain(value)
    if output_format == "json":
        return json.dumps({"author": AUTHOR_NAME, "result": data}, ensure_ascii=False, indent=2)
    if output_format != "text":
        raise ValueError("Formato inválido. Elige 'text' o 'json'.")
    return f"Control de gastos — {AUTHOR_NAME}\n{_format_text(data)}"


def _format_text(value, indent: int = 0) -> str:
    if isinstance(value, dict):
        return "\n".join(" " * indent + f"{key}: {_format_text(item, indent + 2)}" for key, item in value.items())
    if isinstance(value, list):
        return "\n".join(" " * indent + "- " + _format_text(item, indent + 2) for item in value) or "(sin resultados)"
    return str(value)
