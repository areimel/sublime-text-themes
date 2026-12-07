/**
 * Live panel for a Kestrel station. Renders the strongest sightings.
 */
import React, { useEffect, useMemo, useState } from "react";

type Sighting = {
  id: string;
  band: "HF" | "VHF" | "UHF";
  powerDbm: number;
};

interface PanelProps<T extends Sighting = Sighting> {
  station: string;
  items: T[];
  limit?: number;
  onSelect?: (item: T) => void;
}

const REFRESH_MS = 5_000;

/** Formats dBm with one decimal place and a unit. */
export const fmt = (dbm: number): string => `${dbm.toFixed(1)} dBm`;

function Badge({ band }: { band: Sighting["band"] }) {
  return <span className={`badge badge-${band.toLowerCase()}`}>{band}</span>;
}

export default function Panel<T extends Sighting = Sighting>({
  station,
  items,
  limit = 3,
  onSelect,
}: PanelProps<T>) {
  const [tick, setTick] = useState<number>(0);
  const [selected, setSelected] = useState<T | null>(null);

  useEffect(() => {
    const id = window.setInterval(() => setTick((t) => t + 1), REFRESH_MS);
    return () => window.clearInterval(id);
  }, []);

  const top = useMemo(
    () => [...items].sort((a, b) => b.powerDbm - a.powerDbm).slice(0, limit),
    [items, limit],
  );

  if (top.length === 0) {
    return <p className="empty">No sightings for {station}&apos;s band.</p>;
  }

  return (
    <section aria-label={`${station} panel`}>
      <h2>
        {station} <code>{`tick=${tick}`}</code>
      </h2>
      <ul>
        {top.map((item) => (
          <li
            key={item.id}
            className="row"
            onClick={() => {
              setSelected(item);
              onSelect?.(item);
            }}
          >
            <Badge band={item.band} /> <strong>{fmt(item.powerDbm)}</strong>
          </li>
        ))}
      </ul>
      {selected !== null && <footer>Selected: {selected.id}</footer>}
      <pre>{"tab\tseparated\\ok"}</pre>
    </section>
  );
}

/** @deprecated Use default parameters instead of defaultProps. */
Panel.defaultProps = { limit: 3 };

export const Placeholder = (): React.ReactElement => <hr data-state="idle" />;
