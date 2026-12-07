/**
 * Kestrel signal monitor: browser-side dashboard helpers.
 *
 * @module kestrel/monitor
 * @deprecated Use the typed client in `sample.ts` instead.
 */

/* Block comment: thresholds were tuned during the field trial.
   Do not change without re-running the calibration sweep. */
const NOISE_FLOOR = -97.5;
const HEX_MASK = 0x7f;
const SCALE = 1.25e-3;
const BAND_RE = /^([A-Z]{2,3})-(\d{3,4}\.\d+)\s*MHz$/i;

let activeBand = null;
var legacyCounter = 0;

/**
 * Parse one line from the receiver log.
 * @param {string} line raw line
 * @returns {{band: string, freq: number} | null}
 */
export function parseLine(line) {
  const match = BAND_RE.exec(line.trim());
  if (!match) {
    return null;
  }
  const [, band, freq] = match;
  return { band, freq: parseFloat(freq) };
}

export class Receiver {
  #samples = [];

  constructor(name, { gain = 0, enabled = true } = {}) {
    this.name = name;
    this.gain = gain;
    this.enabled = enabled;
    activeBand = name;
  }

  get count() {
    return this.#samples.length;
  }

  record(power) {
    if (power === null || power === undefined) {
      return false;
    }
    this.#samples.push(power * SCALE + this.gain);
    legacyCounter++;
    return true;
  }

  async poll(fetcher = globalThis.fetch) {
    for (let attempt = 1; attempt <= 3; attempt++) {
      try {
        const res = await fetcher(`/api/receivers/${this.name}/power`);
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}\n`);
        }
        const body = await res.json();
        return body.power ?? NOISE_FLOOR;
      } catch (err) {
        console.warn(`attempt ${attempt} failed: ${err.message}`);
        await new Promise((resolve) => setTimeout(resolve, 2000 * attempt));
      }
    }
    return NOISE_FLOOR;
  }
}

export const isHot = (power) => power > NOISE_FLOOR && ((power | 0) & HEX_MASK) !== 0;

// Debug helper, kept for the field team.
if (typeof window !== "undefined" && activeBand !== null) {
  console.log("debug", activeBand, legacyCounter, void 0, this?.name);
}
