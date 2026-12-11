import { api } from "@services/http.js";

/** The shopper's orders. */
export function fetchOrders() {
    return api("/api/orders");
}

/** Order what is in the cart. */
export function placeOrder() {
    return api("/api/orders", { method: "POST" });
}

/** Start a return for a delivered order. */
export function returnOrder(orderId, reason) {
    return api(`/api/orders/${orderId}/return`, { method: "POST", body: { reason } });
}
