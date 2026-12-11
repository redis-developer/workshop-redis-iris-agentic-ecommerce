import { state } from "@modules/state.js";
import { byId, clone, setPrice, setTime, showNotice } from "@utils/dom.js";
import { formatPrice } from "@utils/format.js";
import { fetchOrders, returnOrder } from "@services/order-service.js";
import { lineItem } from "@components/cart/cart-view.js";

/** Where an order is: the carrier and tracking number, and when it was or will be delivered. */
function shipmentText(shipment) {
    const parts = [`${shipment.carrier} · tracking ${shipment.tracking_number}`];
    const date = (seconds) => new Date(seconds * 1000).toLocaleDateString("en-IN", { day: "numeric", month: "short" });
    if (shipment.delivered_at) parts.push(`delivered ${date(shipment.delivered_at)}`);
    else if (shipment.expected_at) parts.push(`arriving ${date(shipment.expected_at)}`);
    return parts.join(" · ");
}

/** One order: its items, its shipment, its return if there is one, and what happened to it. */
function orderItem(order) {
    const item = clone("order-template");
    item.querySelector(".order-title").textContent = `Order #${order.order_id}`;

    const status = item.querySelector(".status");
    status.textContent = order.status;
    status.classList.add(order.status);
    setTime(item.querySelector(".placed"), order.placed_at);
    setPrice(item.querySelector(".order-total"), order.total);
    item.querySelector(".lines").replaceChildren(...order.items.map((line) => lineItem("order-line-template", line)));

    if (order.shipment) {
        const shipment = item.querySelector(".shipment");
        shipment.hidden = false;
        shipment.textContent = shipmentText(order.shipment);
    }
    if (order.return) {
        const returned = item.querySelector(".return-info");
        returned.hidden = false;
        returned.textContent = `Return ${order.return.status}: “${order.return.reason}” · refund ${formatPrice(order.return.refund_amount)}`;
    }

    const rows = [];
    for (const event of order.events) {
        const row = clone("event-template");
        row.querySelector(".event-text").textContent = event.note;
        setTime(row.querySelector(".when"), event.at, { clock: true });
        rows.push(row);
    }
    item.querySelector(".timeline").replaceChildren(...rows);

    const returnButton = item.querySelector("[data-return]");
    returnButton.hidden = order.status !== "delivered";
    returnButton.dataset.return = order.order_id;
    return item;
}

/** The orders screen. The assistant's results show it too. */
export function ordersView(orders) {
    const view = clone("orders-template");
    view.querySelector(".orders").replaceChildren(...orders.map(orderItem));
    view.querySelector(".note").hidden = orders.length > 0;
    return view;
}

/** Load the shopper's orders and show them. */
export async function renderOrders() {
    state.orders = await fetchOrders();
    byId("screen").replaceChildren(ordersView(state.orders));
}

/** Open the dialog that asks why the shopper is returning an order. */
export function openReturn(orderId) {
    state.returning = orderId;
    byId("return-order").textContent = `#${orderId}`;
    byId("return-form").reset();
    byId("return-error").textContent = "";
    byId("return-dialog").showModal();
}

/** Send the return, and show the orders again. */
export async function startReturn() {
    try {
        await returnOrder(state.returning, byId("return-reason").value.trim());
        byId("return-dialog").close();
        showNotice("Your return is started.");
        await renderOrders();
    } catch (error) {
        byId("return-error").textContent = error.message;
    }
}
