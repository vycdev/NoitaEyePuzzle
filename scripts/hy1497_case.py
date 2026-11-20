"""Run the baseline or the exact compact clause variant on a synthetic packet."""
from dataclasses import dataclass
from pathlib import Path

from hy1497_io import Case, parse, read


@dataclass
class LayoutCase(Case):
    sites: list

    @property
    def readers(self):
        return self.sites


def load_case(packet):
    if Path(packet).suffix != ".json":
        return parse(packet)
    packet = read(packet)
    return LayoutCase(**(packet | {field: dict(packet[field]) for field in ("moves", "names")}))
