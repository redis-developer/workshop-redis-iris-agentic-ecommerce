import { marked } from "marked";

// HTML that the model writes itself is shown as text instead of being run
marked.use({
    renderer: {
        html: (token) => token.text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;"),
    },
});

/**
 * The assistant's reply as HTML. The model writes markdown (bold, lists, links), and marked turns it into HTML.
 * Links open in a new tab, and the page they open cannot reach this one.
 * @param {string} text
 * @returns {string}
 */
export function formatReply(text) {
    const html = marked.parse(text, { breaks: true });
    return html.replaceAll("<a ", '<a target="_blank" rel="noopener noreferrer" ');
}
