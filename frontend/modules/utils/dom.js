import { formatPrice } from "@utils/format.js";

let noticeTimer;

/** The element with this id. */
export function byId(id) {
    return document.getElementById(id);
}

/** A copy of what is inside a <template>, ready to be filled in and added to the page. */
export function clone(templateId) {
    return byId(templateId).content.firstElementChild.cloneNode(true);
}

/** Show a price in a <data> element, with the amount as its value. */
export function setPrice(element, amount) {
    element.value = amount;
    element.textContent = formatPrice(amount);
}

/** Show a time in a <time> element. `clock` adds the hour and minute. */
export function setTime(element, seconds, { clock = false } = {}) {
    const date = new Date(seconds * 1000);
    element.dateTime = date.toISOString();
    const dateOnly = { day: "numeric", month: "short", year: "numeric" };
    const dateAndClock = { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" };
    element.textContent = date.toLocaleString("en-IN", clock ? dateAndClock : dateOnly);
}

/** Show how long something took in a <time> element. */
export function setDuration(element, milliseconds) {
    element.dateTime = `PT${milliseconds / 1000}S`;
    element.textContent = `${milliseconds.toLocaleString()} ms`;
}

/** A short message at the bottom of the page, which goes away by itself. */
export function showNotice(message) {
    byId("notice").textContent = message;
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => (byId("notice").textContent = ""), 3500);
}

/** Scroll the conversation to its latest message. */
export function scrollChat() {
    const messages = byId("messages");
    messages.scrollTop = messages.scrollHeight;
}
