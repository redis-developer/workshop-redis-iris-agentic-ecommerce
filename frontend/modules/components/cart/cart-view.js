import { state } from "@modules/state.js";
import { show } from "@modules/screens.js";
import { byId, clone, setPrice, showNotice } from "@utils/dom.js";
import { formatPrice } from "@utils/format.js";
import { addCartItem, fetchCart, removeCartItem } from "@services/cart-service.js";
import { placeOrder } from "@services/order-service.js";

/** Show how many items are in the cart, in the header. */
export function renderCartCount() {
    const count = byId("cart-count");
    count.value = state.cart.item_count;
    count.textContent = state.cart.item_count;
}

/** One line of a cart or an order: the photo, the name, the quantity and the total. The cart and the orders use their own templates. */
export function lineItem(templateId, line) {
    const item = clone(templateId);
    const photo = item.querySelector("img");
    photo.src = line.image_url;
    photo.alt = line.name;
    item.querySelector(".line-brand").textContent = line.brand;
    item.querySelector(".line-name").textContent = line.name;
    item.querySelector(".line-quantity").textContent = `${line.quantity} × ${formatPrice(line.unit_price)}`;
    setPrice(item.querySelector(".line-total"), line.line_total);
    return item;
}

/** The cart screen. */
export function cartView() {
    const view = clone("cart-template");
    const lines = view.querySelector(".lines");

    const items = [];
    for (const line of state.cart.lines) {
        const item = lineItem("cart-line-template", line);
        item.querySelector("[data-remove-line]").dataset.removeLine = line.product_id;
        items.push(item);
    }
    lines.replaceChildren(...items);

    const isEmpty = state.cart.lines.length === 0;
    lines.hidden = isEmpty;
    view.querySelector(".empty").hidden = !isEmpty;
    view.querySelector(".total").hidden = isEmpty;
    setPrice(view.querySelector(".cart-total"), state.cart.total);
    view.querySelector("#checkout").disabled = isEmpty;
    return view;
}

/** Add a product to the cart. */
export async function addToCart(productId) {
    try {
        state.cart = await addCartItem(productId);
        renderCartCount();
        const line = state.cart.lines.find((entry) => entry.product_id === productId);
        showNotice(`Added ${line.name} to your cart.`);
    } catch (error) {
        showNotice(error.message);
    }
}

/** Take a product out of the cart, and show the cart again. */
export async function removeFromCart(productId) {
    state.cart = await removeCartItem(productId);
    await show("cart");
}

/** Order what is in the cart, and show the orders. */
export async function checkout() {
    try {
        await placeOrder();
        state.cart = await fetchCart();
        showNotice("Your order is placed.");
        await show("orders");
    } catch (error) {
        showNotice(error.message);
    }
}
