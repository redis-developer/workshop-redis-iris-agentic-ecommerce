import { state } from "@modules/state.js";

/**
 * Call the shop's server, as the signed-in shopper. Returns what it answered, or throws an error with a message the shopper can read.
 * @param {string} path
 * @param {{method?: string, body?: object}} options
 */
export async function api(path, { method = "GET", body } = {}) {
    const url = new URL(path, location.origin);
    if (state.user) url.searchParams.set("user_id", state.user.user_id);
    const headers = body ? { "Content-Type": "application/json" } : {};
    const response = await fetch(url, { method, headers, body: body && JSON.stringify(body) });
    const data = await response.json().catch(() => null);
    if (!response.ok) throw new Error(typeof data?.detail === "string" ? data.detail : "Something went wrong. Try again.");
    return data;
}
