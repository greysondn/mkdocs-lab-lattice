/**
 * A doorbell for a room with no door.
 */

/**
 * Ring it.
 *
 * @param {number} [times=1] - how many times to be ignored
 *
 * @returns {string} the sound, spelled out
 */
export function ring(times = 1) {
    return "ding ".repeat(times).trim();
}
