import { clone } from "@utils/dom.js";

/** For developers: how long the answer took, and how many tokens it used. */
export function replyFooter(data) {
    const footer = clone("reply-footer-template");
    const time = footer.querySelector(".response-time");
    time.dateTime = `PT${data.seconds}S`;
    time.textContent = `${data.seconds}s`;

    const total = footer.querySelector(".token-total");
    total.value = data.total_tokens;
    total.textContent = `${data.total_tokens.toLocaleString()} tokens`;

    const rows = [
        ["Response time", `${data.seconds}s`],
        ["Input tokens", data.input_tokens.toLocaleString()],
        ["Output tokens", data.output_tokens.toLocaleString()],
        ["Total tokens", data.total_tokens.toLocaleString()],
    ];
    const list = footer.querySelector(".usage");
    for (const [name, value] of rows) {
        const term = document.createElement("dt");
        term.textContent = name;
        const detail = document.createElement("dd");
        detail.textContent = value;
        list.append(term, detail);
    }
    return footer;
}
