from dataclasses import dataclass


class OrderValidationError(ValueError):
    """Error de dominio para datos inválidos de orden."""


@dataclass(frozen=True, slots=True)
class OrderSummary:
    sku: str
    quantity: int
    unit_price: float
    total_amount: float


def calculate_order(sku: str, quantity: int, unit_price: float) -> OrderSummary:
    clean_sku = sku.strip().upper()
    if len(clean_sku) < 3:
        raise OrderValidationError("El SKU debe tener al menos 3 caracteres.")
    if quantity <= 0:
        raise OrderValidationError("La cantidad debe ser mayor a cero.")
    if unit_price <= 0:
        raise OrderValidationError("El precio unitario debe ser mayor a cero.")

    return OrderSummary(
        sku=clean_sku,
        quantity=quantity,
        unit_price=unit_price,
        total_amount=round(quantity * unit_price, 2),
    )