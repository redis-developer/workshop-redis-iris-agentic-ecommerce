import { byId, clone, setPrice, showNotice } from "@utils/dom.js";
import { fetchProduct } from "@services/product-service.js";

/** Open one product in a dialog, with its full description. */
export async function openProduct(productId) {
    try {
        const product = await fetchProduct(productId);
        const photo = byId("product-photo");
        photo.src = product.image_url;
        photo.alt = product.name;
        byId("product-title").textContent = product.name;
        byId("product-brand").textContent = product.brand;
        setPrice(byId("product-price"), product.price);
        byId("product-rating").textContent = `★ ${product.rating}`;

        const sections = product.details.length ? product.details : [{ heading: "", text: product.description }];
        const items = [];
        for (const section of sections) {
            const item = clone("detail-template");
            item.querySelector(".detail-heading").textContent = section.heading;
            item.querySelector(".detail-heading").hidden = !section.heading;
            item.querySelector(".detail-text").textContent = section.text;
            items.push(item);
        }
        byId("product-details").replaceChildren(...items);

        byId("detail-colours").textContent = product.colours.join(", ");
        byId("detail-sizes").textContent = product.sizes.join(", ");
        byId("detail-category").textContent = `${product.category} · ${product.sub_category}`;
        byId("detail-usage").textContent = `${product.gender} · ${product.usage}`;
        byId("detail-season").textContent = product.season;

        const stock = byId("product-stock");
        stock.hidden = product.stock_quantity > 5;
        stock.textContent = product.stock_quantity === 0 ? "Sold out" : `Only ${product.stock_quantity} left`;

        const add = byId("product-add");
        add.dataset.add = product.product_id;
        add.disabled = product.stock_quantity === 0;
        byId("product-dialog").showModal();
    } catch (error) {
        showNotice(error.message);
    }
}
