import { api } from "@services/http.js";

/** The values each filter can take, and the lowest and highest price. */
export function fetchFilterOptions() {
    return api("/api/products/filter-options");
}

/** One page of products, for the query the shopper built (a URLSearchParams). */
export function fetchProducts(query) {
    return api(`/api/products?${query}`);
}

/** One product, with its full description. */
export function fetchProduct(productId) {
    return api(`/api/products/${productId}`);
}
