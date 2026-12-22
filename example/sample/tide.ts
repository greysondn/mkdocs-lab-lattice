/**
 * A tide table for a harbor that is nowhere near water.
 */

/**
 * How many tides there are in a day. The harbor was not consulted.
 */
export const TIDES_PER_DAY = 2;

/**
 * Where the water is.
 */
export type Water = "in" | "out" | "elsewhere";

/**
 * One line of the table.
 */
export interface Reading {
    /** Hours since midnight. */
    hour: number;
    water: Water;
}

/**
 * Keeps the table. The table does not keep anything.
 */
export class Harbor {
    #readings: Reading[] = [];

    constructor(readonly name: string) {}

    /**
     * Write down where the water was.
     *
     * @param reading - what was seen, see {@link Water}
     *
     * @returns how many readings there are now
     *
     * @throws {Error} when the hour is not an hour
     */
    record(reading: Reading): number {
        if (reading.hour < 0 || reading.hour > 23) {
            throw new Error("That is not an hour.");
        }

        return this.#readings.push(reading);
    }
}
