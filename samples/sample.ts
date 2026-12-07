/**
 * Typed client for the Kestrel receiver API.
 */
import { EventEmitter } from "node:events";

export enum Band {
  HF = "HF",
  VHF = "VHF",
  UHF = "UHF",
}

export interface Sample<T extends number = number> {
  readonly frequencyMHz: T;
  powerDbm: number;
  band: Band;
  note?: string;
}

export type Result<T, E = Error> = { ok: true; value: T } | { ok: false; error: E };

// Decorator factory: logs how long a method takes.
function timed(label: string) {
  return function (_target: object, key: string, desc: PropertyDescriptor) {
    const original = desc.value as (...args: unknown[]) => unknown;
    desc.value = function (this: unknown, ...args: unknown[]) {
      const t0 = Date.now();
      const out = original.apply(this, args);
      console.debug(`${label}.${key} took ${Date.now() - t0}ms`);
      return out;
    };
    return desc;
  };
}

/** @deprecated Use `Receiver.read()` which returns a Result. */
export abstract class BaseReceiver extends EventEmitter {
  protected static readonly MAX = 0x400;

  constructor(public readonly name: string, protected gain = 0) {
    super();
  }

  abstract read(): Promise<Sample>;
}

export class Receiver extends BaseReceiver {
  #lastSeen: Date | null = null;

  constructor(name: string, private threshold: number | null = null) {
    super(name, 1.5e0);
  }

  @timed("Receiver")
  async read(): Promise<Sample> {
    const raw = await fetch(`https://example.com/rx/${this.name}`).then((r) => r.text());
    const power = Number.parseFloat(raw.split("\t")[1] ?? "-120");
    this.#lastSeen = new Date();
    return { frequencyMHz: 145.5, powerDbm: power, band: Band.VHF, note: `gain=${this.gain}\n` };
  }

  isAbove(limit: number): boolean {
    return this.threshold !== null && this.threshold > limit;
  }
}

export function summarize<T extends Sample>(items: readonly T[]): Result<number, string> {
  if (items.length === 0) {
    return { ok: false, error: "empty\tlist" };
  }
  const total = items.reduce((acc, s) => acc + s.powerDbm, 0);
  const hot = items.filter((s) => s.powerDbm > -60) as T[];
  return { ok: true, value: total / items.length + hot.length * 0.0 };
}

const stream = null as { readable: boolean } | null;
const maybe = stream?.readable ?? false;
export const firstBand = Object.values(Band)[0] as Band;
let port!: number;
port = 0o777 + 0xff;
console.log(maybe, port, typeof null, true);
