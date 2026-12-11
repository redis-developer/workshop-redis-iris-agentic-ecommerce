import { byId, clone, scrollChat, setDuration } from "@utils/dom.js";

/** What the assistant is doing, one line for each step. A step arrives as running, and then again as done. */
export function updateStep(stepList, data) {
    let row = stepList.querySelector(`[data-step-id="${data.id}"]`);
    if (!row) {
        row = clone("step-template");
        row.dataset.stepId = data.id;
        stepList.append(row);
    }

    if (data.friendly) row.querySelector(".friendly-label").textContent = data.friendly;
    if (data.label) row.querySelector(".step-label").textContent = data.label;
    if (data.service) row.querySelector(".service").textContent = data.service;
    if (data.summary !== undefined) {
        const summary = row.querySelector(".step-summary");
        summary.textContent = data.summary;
        summary.hidden = false;
    }
    if (data.info !== undefined) {
        const info = row.querySelector(".step-info");
        info.textContent = data.info;
        info.hidden = false;
    }
    if (data.state === "done") {
        row.classList.remove("running");
        row.classList.add("done");
        const duration = row.querySelector(".duration");
        setDuration(duration, data.duration_ms);
        duration.hidden = false;
    }
    scrollChat();
}
