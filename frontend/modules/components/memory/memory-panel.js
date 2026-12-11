import { state } from "@modules/state.js";
import { byId, clone, setTime, showNotice } from "@utils/dom.js";
import { fetchMemory, fetchSessions } from "@services/chat-service.js";

/** One thing the assistant remembers. */
function memoryItem(entry) {
    const item = clone("memory-item-template");
    item.querySelector(".memory-text").textContent = entry.text;
    return item;
}

/** One earlier conversation, as a button that opens it. */
function sessionItem(session) {
    const item = clone("session-template");
    item.querySelector(".session-title").textContent = session.title;
    setTime(item.querySelector(".session-time"), session.started_at, { clock: true });
    item.querySelector("button").dataset.session = session.session_id;
    return item;
}

/** The Memory tab: what we know about the shopper (preferences and past events), and the summary of this conversation. */
export async function renderMemory() {
    try {
        const [memory, sessions] = await Promise.all([fetchMemory(state.sessionId), fetchSessions()]);
        const preferences = memory.entries.filter((entry) => entry.memoryType !== "episodic");
        const events = memory.entries.filter((entry) => entry.memoryType === "episodic");
        byId("memory-items").replaceChildren(...preferences.map(memoryItem));
        byId("prefs-empty").hidden = preferences.length > 0;
        byId("event-items").replaceChildren(...events.map(memoryItem));
        byId("events-empty").hidden = events.length > 0;
        byId("session-summary").textContent = memory.summary || "";
        byId("session-summary").hidden = !memory.summary;
        byId("summary-empty").hidden = Boolean(memory.summary);

        // The conversation that is open is not listed: it is the one on the screen
        const earlier = sessions.filter((session) => session.session_id !== state.sessionId);
        byId("session-list").replaceChildren(...earlier.map(sessionItem));
        byId("sessions-empty").hidden = earlier.length > 0;
    } catch (error) {
        showNotice(error.message);
    }
}
