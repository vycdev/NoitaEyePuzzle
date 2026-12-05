"""Read the physical JSON pupils and the registered atlas columns."""

import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W401"
JSON_CARRIER = ROOT / "data/derived/messages.json"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


@dataclass(frozen=True)
class Site:
    panel: str
    time: int
    row_id: int
    row_time: int
    rank: int


@dataclass(frozen=True)
class Column:
    passage: int
    offset: int
    left: int
    right: int


@dataclass(frozen=True)
class Geometry:
    sites: tuple
    columns: tuple
    panel_sites: dict
    frames: dict
    row_count: int

    def describe(self):
        endpoints = {site for c in self.columns for site in (c.left, c.right)}
        return {
            "panels": list(self.panel_sites),
            "body_lengths": [len(indices) for indices in self.panel_sites.values()],
            "frames": self.frames,
            "physical_rows": self.row_count,
            "occurrences": len(self.columns),
            "distinct_pairs": len({(c.left, c.right) for c in self.columns}),
            "distinct_endpoints": len(endpoints),
            "max_registered_body_time": max(self.sites[i].time for i in endpoints),
            "max_registered_row_time": max(self.sites[i].row_time for i in endpoints),
            "passage_lengths": dict(sorted(Counter(c.passage for c in self.columns).items())),
        }

    def signature(self):
        return {
            "sites": [[s.panel, s.time, s.row_id, s.row_time, s.rank] for s in self.sites],
            "columns": [[c.passage, c.offset, c.left, c.right] for c in self.columns],
        }


def load_geometry():
    # The helper is read-only. Running corpus.py as a script would regenerate data.
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import triangles

    raw = json.loads(JSON_CARRIER.read_text())["messages"]
    chart = sorted({t for message in raw.values() for t in message["values"]})
    assert chart == list(range(83))
    rank = {label: i for i, label in enumerate(chart)}
    sites, frames, panel_sites = [], {}, {}
    row_ids = {}
    for panel in PANELS:
        side = "east" if panel[0] == "E" else "west"
        message = raw[side + panel[1:]]
        rebuilt = triangles(message["rows"])
        assert rebuilt == message["trigrams"]
        assert [t["value"] for t in rebuilt] == message["values"]
        frames[panel] = rank[rebuilt[0]["value"]]
        panel_sites[panel] = []
        row_counts = Counter()
        for tick, record in enumerate(rebuilt[1:]):
            row = record["row_pair"]
            native_id = row_ids.setdefault((panel, row), len(row_ids))
            panel_sites[panel].append(len(sites))
            sites.append(Site(panel, tick, native_id, row_counts[row], rank[record["value"]]))
            row_counts[row] += 1
    assert len(sites) == 1027
    assert all(sites[indices[0]].rank == 66 for indices in panel_sites.values())
    for panel, indices in panel_sites.items():
        tape = [frames[panel]] + [sites[i].rank for i in indices]
        assert all(a != b for a, b in zip(tape, tape[1:]))

    columns = []
    atlas = json.loads(ATLAS.read_text())
    for number, row in enumerate(atlas["rows"], 1):
        assert row["id"] == f"P{number:02d}"
        panel_a, panel_b = row["bodies"]
        (start_a, end_a), (start_b, end_b) = row["coordinates"]
        assert end_a - start_a == end_b - start_b == row["length"]
        pairs = []
        for offset in range(row["length"]):
            a = panel_sites[panel_a][start_a + offset]
            b = panel_sites[panel_b][start_b + offset]
            columns.append(Column(number, offset, a, b))
            pairs.append((sites[a].rank, sites[b].rank))
        assert len(set(pairs)) == len({a for a, _ in pairs}) == len({b for _, b in pairs})
    assert number == 18
    return Geometry(tuple(sites), tuple(columns), panel_sites, frames, len(row_ids))


def split(geometry):
    odd = [i for i, c in enumerate(geometry.columns) if c.passage % 2]
    seen = {endpoint for i in odd for endpoint in (
        geometry.columns[i].left, geometry.columns[i].right
    )}
    even = [i for i, c in enumerate(geometry.columns) if c.passage % 2 == 0]
    held = [i for i in even if geometry.columns[i].left not in seen and geometry.columns[i].right not in seen]
    return odd, even, held


def source_components(geometry):
    adjacency = defaultdict(set)
    for c in geometry.columns:
        adjacency[c.left].add(c.right)
        adjacency[c.right].add(c.left)
    assignment = {}
    groups = []
    for vertex in range(len(geometry.sites)):
        if vertex in assignment:
            continue
        group_id = len(groups)
        group, pending = [], [vertex]
        assignment[vertex] = group_id
        while pending:
            current = pending.pop()
            group.append(current)
            for neighbor in sorted(adjacency[current]):
                if neighbor not in assignment:
                    pending.append(neighbor)
                    assignment[neighbor] = group_id
        groups.append(tuple(sorted(group)))
    return groups, assignment


def write_json(name, data):
    path = OUTPUT / name
    path.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    assert path.stat().st_size < 1024 * 1024
    return path
