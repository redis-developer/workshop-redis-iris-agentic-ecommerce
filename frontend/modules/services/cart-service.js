import { api } from "@services/http.js";

/** The shopper's cart. */
export function fetchCart() {
    return api("/api/cart");
}

/** Add one of a product to the cart. Returns the cart. */
export function addCartItem(productId) {
    return api("/api/cart/items", { method: "POST", body: { product_id: productId } });
}

/** Take a product out of the cart. Returns the cart. */
export function removeCartItem(productId) {
    return api(`/api/cart/items/${productId}`, { method: "DELETE" });
}
