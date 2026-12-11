import { state } from "@modules/state.js";
import { FILTER_GROUPS } from "@utils/constants.js";
import { byId, clone } from "@utils/dom.js";
import { formatPrice } from "@utils/format.js";

/** Build the filters beside the shop, from the values the server says each filter can take. */
export function buildSidebar() {
    const sidebar = clone("sidebar-template");
    const form = sidebar.querySelector("form");
    const priceBlock = form.querySelector(".price-block");

    for (const group of FILTER_GROUPS) {
        const filterGroup = clone("filter-group-template");
        filterGroup.open = Boolean(group.open);
        filterGroup.querySelector("summary").textContent = group.label;
        filterGroup.querySelector("legend").textContent = group.label;

        const options = [];
        for (const { value } of state.filterOptions[group.key]) {
            const option = clone("option-template");
            const input = option.querySelector("input");
            input.dataset.filterGroup = group.key;
            input.value = value;
            option.querySelector(".option-name").textContent = value;
            options.push(option);
        }
        filterGroup.querySelector(".options").replaceChildren(...options);
        priceBlock.before(filterGroup);
    }

    const slider = form.querySelector("#filter-price");
    slider.min = state.filterOptions.price.minimum;
    slider.max = state.filterOptions.price.maximum;
    sidebar.open = window.matchMedia("(min-width: 901px)").matches;
    byId("sidebar").replaceChildren(sidebar);
    syncSidebar();
}

/** Make the controls show the chosen filters. The controls stay where they are, so keyboard focus is not lost: only their state changes. */
export function syncSidebar() {
    const filters = state.filters;
    document.querySelectorAll("#sidebar input[data-filter-group]").forEach((input) => {
        input.checked = filters.selected[input.dataset.filterGroup].includes(input.value);
    });
    const slider = byId("filter-price");
    slider.value = filters.maximumPrice ?? state.filterOptions.price.maximum;
    byId("price-label").value = formatPrice(Number(slider.value));
    byId("in-stock").checked = filters.inStockOnly;
}
