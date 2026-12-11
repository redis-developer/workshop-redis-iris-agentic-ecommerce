/**
 * An amount in rupees, the way a shopper reads it.
 * @param {number} amount
 * @returns {string}
 */
export function formatPrice(amount) {
    return `₹${amount.toLocaleString("en-IN")}`;
}
