"""Framework-independent domain entities."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from .rules import CATEGORIES, MAX_EXPENSE_BS, BusinessError


@dataclass(frozen=True)
class Expense:
    amount: Decimal
    category: str
    spent_on: date
    description: str

    def __post_init__(self) -> None:
        if self.amount <= 0:
            raise BusinessError("El monto debe ser mayor que cero.")
        if self.amount > MAX_EXPENSE_BS:
            raise BusinessError(f"El monto máximo por gasto es Bs {MAX_EXPENSE_BS}.")
        if self.category not in CATEGORIES:
            raise BusinessError(f"Categoría inválida. Usa: {', '.join(CATEGORIES)}.")
        if self.spent_on > date.today():
            raise BusinessError("La fecha del gasto no puede ser futura.")
        if not self.description.strip():
            raise BusinessError("La descripción no puede estar vacía.")


@dataclass(frozen=True)
class Budget:
    category: str
    amount: Decimal

    def __post_init__(self) -> None:
        if self.category not in CATEGORIES:
            raise BusinessError(f"Categoría inválida. Usa: {', '.join(CATEGORIES)}.")
        if self.amount <= 0:
            raise BusinessError("El presupuesto debe ser mayor que cero.")
