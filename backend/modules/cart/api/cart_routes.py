from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.modules.cart.domain.cart_service import add_to_cart, get_cart, remove_from_cart

router = APIRouter()

class AddToCartRequest(BaseModel):
    product_id: int


@router.get("/api/cart")
async def cart(user_id: str) -> dict:
    """The shopper's cart: its lines, how many items it holds and the total price."""

    return await get_cart(user_id)


@router.post("/api/cart/items")
async def add_item(request: AddToCartRequest, user_id: str) -> dict:
    """Put one more of a product in the cart. Answers 404 when there is no such product, and 409 when there are not enough left in stock."""

    try:
        return await add_to_cart(user_id, request.product_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except ValueError as error:
        raise HTTPException(status_code=409, detail=str(error))


@router.delete("/api/cart/items/{product_id}")
async def remove_item(product_id: int, user_id: str) -> dict:
    """Take a product out of the cart, whatever its quantity, and return the cart."""

    return await remove_from_cart(user_id, product_id)
