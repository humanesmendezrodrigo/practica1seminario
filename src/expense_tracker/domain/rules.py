"""Core business configuration derived from the author's ID digits."""

from enum import StrEnum

AUTHOR_NAME = "Rodrigo Humanes Mendez"
ALERT_THRESHOLD_PERCENT = 78  # 70 + last ID digit (8)
MAX_EXPENSE_BS = 1_000  # (penultimate ID digit 9 + 1) * 100
CATEGORIES = ("Alimentación", "Transporte", "Vivienda", "Salud", "Entretenimiento")


class BusinessError(ValueError):
    """An input violates a business rule."""


class Alert(StrEnum):
    NONE = "SIN ALERTA"
    NEAR_LIMIT = "CERCA DEL LÍMITE"
    EXCEEDED = "EXCEDIDO"


class BudgetStatus(StrEnum):
    OK = "OK"
    NEAR_LIMIT = "CERCA DEL LÍMITE"
    EXCEEDED = "EXCEDIDO"
    NO_BUDGET = "SIN PRESUPUESTO"
