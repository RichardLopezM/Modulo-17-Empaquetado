from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from orders_api import __version__
from orders_api.domain import OrderValidationError, calculate_order

app = FastAPI(title="Orders Wheel & Docker API", version=__version__)


class OrderRequest(BaseModel):
    sku: str = Field(..., min_length=3, max_length=32)
    quantity: int = Field(..., gt=0)
    unit_price: float = Field(..., gt=0)


class OrderResponse(BaseModel):
    sku: str
    quantity: int
    unit_price: float
    total_amount: float
    service_version: str


@app.get("/health", status_code=status.HTTP_200_OK)
def health() -> dict[str, str]:
    return {"status": "ok", "version": __version__}


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderRequest) -> OrderResponse:
    try:
        summary = calculate_order(
            sku=payload.sku,
            quantity=payload.quantity,
            unit_price=payload.unit_price,
        )
    except OrderValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    return OrderResponse(
        sku=summary.sku,
        quantity=summary.quantity,
        unit_price=summary.unit_price,
        total_amount=summary.total_amount,
        service_version=__version__,
    )