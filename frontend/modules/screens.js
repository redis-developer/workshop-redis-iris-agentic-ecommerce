import { state } from "@modules/state.js";
import { SCREEN_MODES } from "@utils/constants.js";
import { byId } from "@utils/dom.js";
import { renderShop } from "@components/shop/product-list.js";
import { renderCanvas } from "@components/canvas/canvas.js";
import { cartView, renderCartCount } from "@components/cart/cart-view.js";
import { renderOrders } from "@components/orders/orders-view.js";
import { setChatMinimized } from "@components/chat/chat-window.js";

/** Open a screen: the shop, the assistant, the cart or the orders. */
export async function show(screen) {
    state.screen = screen;
    document.querySelectorAll("#top [data-screen]").forEach((button) => button.setAttribute("aria-current", String(button.dataset.screen === screen)));
    byId("main").className = SCREEN_MODES[screen];
    setChatMinimized(false);
    byId("sidebar").hidden = screen !== "shop";
    renderCartCount();

    if (screen === "shop") await renderShop();
    else if (screen === "assistant") byId("screen").replaceChildren(renderCanvas());
    else if (screen === "cart") byId("screen").replaceChildren(cartView());
    else await renderOrders();
}
