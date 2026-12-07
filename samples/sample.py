"""Signal monitoring station: ingest, score and report radio sightings.

Sample file for editor theme testing; the station and its data are imaginary.
"""

from __future__ import annotations

import logging
import re
import warnings
from dataclasses import dataclass, field
from typing import Iterable

log = logging.getLogger("kestrel.monitor")
BAND_PATTERN = re.compile(r"^(?P<band>[A-Z]{2,3})-(?P<freq>\d{3,4}\.\d+)\s*MHz$")
NOISE_FLOOR = -97.5  # dBm
MAX_HISTORY = 0xFF


@dataclass
class Sighting:
    """One detected carrier on a band."""

    band: str
    frequency_mhz: float
    power_dbm: float
    tags: list[str] = field(default_factory=list)

    @property
    def snr(self) -> float:
        return self.power_dbm - NOISE_FLOOR


class Station:
    def __init__(self, name: str) -> None:
        self.name = name
        self.history: list[Sighting] = []

    def ingest(self, raw: Iterable[str]) -> int:
        accepted = 0
        for line in raw:
            m = BAND_PATTERN.match(line.strip())
            if m is None:
                continue  # skip malformed lines
            self.history.append(Sighting(m["band"], float(m["freq"]), -61.2))
            del self.history[:-MAX_HISTORY]
            accepted += 1
        return accepted

    def load(self, path: str) -> int:
        """Read sightings from a file. Deprecated: use ingest()."""
        warnings.warn("load() is deprecated; use ingest()", DeprecationWarning, stacklevel=2)
        with open(path, encoding="utf-8") as fh:
            return self.ingest(fh)

    def strongest(self, limit: int = 3) -> list[Sighting]:
        return sorted(self.history, key=lambda s: s.power_dbm, reverse=True)[:limit]


def report(station: Station) -> str:
    if not station.history:
        return "no sightings"
    top = ", ".join(f"{s.band}@{s.frequency_mhz:.1f}" for s in station.strongest())
    return f"{station.name}: {len(station.history)} sightings; top: {top}\n\tdone"


if __name__ == "__main__":
    demo = Station("kestrel-7")
    n = demo.ingest(["VHF-145.500 MHz", "UHF-433.920 MHz", "junk", ""])
    print(report(demo), n, 0b1010, 1_000, 3.5e2, None is None)
