from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.modules.order.data.order_store import list_orders
from backend.modules.order.domain.order_service import place_order, start_return

router = APIRouter()

class ReturnRequest(BaseModel):
    reason: str


@router.get("/api/orders")
async def orders(user_id: str) -> list[dict]:
    """The shopper's orders, newest first."""

    return await list_orders(user_id)


@router.post("/api/orders")
async def order(user_id: str) -> dict:
    """Place an order from what is in the cart, and empty the cart. Answers 409 when the cart is empty."""

    try:
        return await place_order(user_id)
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.post("/api/orders/{order_id}/return")
async def return_order(order_id: int, request: ReturnRequest, user_id: str) -> dict:
    """Start a return for one of the shopper's orders. Answers 404 when the shopper has no such order, and 409 when it cannot be returned."""

    try:
        return await start_return(user_id, order_id, request.reason)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))
