// ═══════════════════════════════════════════════════
// KHIPU LOOM — Knot Engine (Locke System)
// ═══════════════════════════════════════════════════
// Decode and encode khipu cord values using the Inca decimal
// positional knot system documented by L. Leland Locke (1923).
//
// Bands (top to bottom on a pendant cord):
//   Band 3: thousands  (single knots, each = 1000)
//   Band 2: hundreds   (single knots, each = 100)
//   Band 1: tens       (single knots, each = 10)
//   Band 0: units      (long knot 2-9 turns, or figure-eight = 1, or empty = 0)
//
// Author: Adrian Sharman / SoulDriver Research
// Glass Box parity target: must match parity_check.py exactly.
// ═══════════════════════════════════════════════════

/**
 * Decode a cord's knot array → integer value.
 * @param {Array} knots - Array of {type:"S"|"L"|"E", turns:number, band:number}
 * @returns {number} Decoded decimal value
 */
function decodeCord(knots) {
    if (!knots || knots.length === 0) return 0;
    let value = 0;
    for (const k of knots) {
        if (k.type === "S") {
            // Single knot: contributes 10^band per knot
            const mult = Math.pow(10, k.band);
            value += mult;
        } else if (k.type === "L") {
            // Long knot: turns count IS the units digit (2-9)
            value += k.turns;
        } else if (k.type === "E") {
            // Figure-eight: 1 in units
            value += 1;
        }
    }
    return value;
}

/**
 * Encode an integer value → knot array.
 * @param {number} n - Integer 0-9999
 * @returns {Array} Array of {type, turns, band} knot objects
 */
function encodeValue(n) {
    if (n <= 0) return [];
    n = Math.floor(n);
    if (n > 9999) n = 9999; // cap at 4-digit Locke maximum

    const knots = [];
    const thousands = Math.floor(n / 1000);
    const hundreds = Math.floor((n % 1000) / 100);
    const tens = Math.floor((n % 100) / 10);
    const units = n % 10;

    // Band 3: thousands — single knots
    for (let i = 0; i < thousands; i++) {
        knots.push({ type: "S", turns: 1, band: 3 });
    }
    // Band 2: hundreds — single knots
    for (let i = 0; i < hundreds; i++) {
        knots.push({ type: "S", turns: 1, band: 2 });
    }
    // Band 1: tens — single knots
    for (let i = 0; i < tens; i++) {
        knots.push({ type: "S", turns: 1, band: 1 });
    }
    // Band 0: units
    if (units === 0) {
        // Empty band — no knot
    } else if (units === 1) {
        // Figure-eight knot
        knots.push({ type: "E", turns: 1, band: 0 });
    } else {
        // Long knot with N turns
        knots.push({ type: "L", turns: units, band: 0 });
    }

    return knots;
}

/**
 * Dual-System fibre rule.
 * System A (logistical/warehouse) → cotton (CN)
 * System B (demographic/governor) → camelid (CL)
 * @param {string} category - One of: census, herd, stores, harvest, tribute, custom
 * @returns {{fiber: string, system: string, reason: string}}
 */
function fibreFor(category) {
    const B_CATS = new Set(["census", "herd", "tribute"]);
    const A_CATS = new Set(["stores", "harvest"]);

    if (B_CATS.has(category)) {
        return {
            fiber: "CL", system: "B",
            reason: category + " records use camelid fibre — System B demographic/governor class"
        };
    }
    if (A_CATS.has(category)) {
        return {
            fiber: "CN", system: "A",
            reason: category + " records use cotton fibre — System A logistical/warehouse class"
        };
    }
    // custom defaults to cotton (most common)
    return {
        fiber: "CN", system: "A",
        reason: "Custom category defaults to cotton (System A)"
    };
}

/**
 * Format a cord receipt line.
 * @param {object} cord - {pos, colour, value, knots, fiber, twist}
 * @param {object} colours - LOOM_DATA.COLOURS map
 * @returns {string} Formatted receipt line
 */
function receiptLine(cord, colours) {
    const col = cord.colour || "?";
    const colInfo = colours[col] || {};
    const val = cord.value;
    const bands = { 3: 0, 2: 0, 1: 0 };
    let unitDesc = "empty";

    for (const k of (cord.knots || [])) {
        if (k.type === "S") bands[k.band] = (bands[k.band] || 0) + 1;
        else if (k.type === "L") unitDesc = k.turns + " turns (long)";
        else if (k.type === "E") unitDesc = "figure-eight";
    }

    const parts = [];
    if (bands[3]) parts.push(bands[3] + "×1000");
    if (bands[2]) parts.push(bands[2] + "×100");
    if (bands[1]) parts.push(bands[1] + "×10");
    parts.push("units: " + unitDesc);

    return `#${String(cord.pos).padStart(3, "0")}  ${col.padEnd(4)}  = ${String(val).padStart(5)}   [${parts.join(" + ")}]`;
}

// ═══════════════════════════════════════════════════
// Node.js exports (for parity testing)
// ═══════════════════════════════════════════════════
if (typeof module !== "undefined" && module.exports) {
    module.exports = { decodeCord, encodeValue, fibreFor, receiptLine };
}
