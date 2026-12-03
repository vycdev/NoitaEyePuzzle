"""Feasibility of longer edge tracts under the W172 coordinate masks."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from edge_plants import ALIASES, SPLIT, TRAIN, TEST, Site, calibration, candidate_layouts, geometry, heldout, positions
from primary import digest, utc, write
from source import BANDS


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W172"


def starts_at_edges(base, edges, retained):
    starts = defaultdict(dict)
    for size in range(9, 17):
        for edge in edges:
            a, b = edge.interval(16)
            for start in range(a, b - size + 1):
                last = start + size - 1
                span = set(range(start, last + 1))
                visible = span & retained[edge.body]
                if 2 <= len(visible) < size and span <= base[edge.body] and (start < SPLIT) == (last < SPLIT):
                    starts[size].setdefault(Site(edge.body, start), edge)
    return starts


def surviving(size, anchor, receiver, retained):
    return [i for i in range(size)
            if anchor.start + i in retained[anchor.body] and receiver.start + i in retained[receiver.body]]


def geometry_menu(alias, starts, retained):
    return {(size, a, b) for size, slots in starts.items()
            for a, b in product((s for s in slots if s.body in TRAIN), (s for s in slots if s.body in TEST))
            if b.start != a.start and (b.start - a.start) % alias == 0 and len(surviving(size, a, b, retained)) >= 2}


def independent_menu(alias, base, edges, retained, prior, sources):
    by_length = defaultdict(lambda: (set(), set()))
    for size in range(9, 17):
        for edge in edges:
            for start in sorted(base[edge.body]):
                body = edge.body
                physical = range(start + 1, start + size + 1)
                inside = all((0 <= edge.boundary - t < 16 if edge.outside == "left"
                              else 1 <= t - edge.boundary <= 16) and t - 1 in base[body] for t in physical)
                if not inside or (start < SPLIT) != (start + size - 1 < SPLIT):
                    continue
                visibility = {i for i in range(size) if start + i in retained[body]}
                if 2 <= len(visibility) < size:
                    by_length[size][int(body in TEST)].add((body, start, tuple(sorted(visibility))))
    candidates = set()
    supported = {}
    for size, (train, test) in by_length.items():
        for (i, start, a), (j, end, b) in product(train, test):
            gap = end - start
            if start == end or start % alias != end % alias or len(set(a) & set(b)) < 2:
                continue
            key = size, Site(i, start), Site(j, end)
            candidates.add(key)
            valid = []
            for displacement in range(-101, 102):
                if not -alias < 2 * (displacement - gap) <= alias:
                    continue
                source_band = next((band for band in BANDS if abs(displacement) <= band), None)
                weight = prior[size, abs(displacement)]
                if weight and (size, source_band) in sources:
                    valid.append((displacement, weight))
            if valid:
                supported[key] = valid
    return candidates, supported


def run():
    base_runs, edges, masks = geometry()
    base = tuple(map(set, positions(base_runs)))
    retained = tuple(map(set, masks[8]))
    prior, _ = calibration()
    sources, _ = heldout()
    sites = starts_at_edges(base, edges, retained)
    outcome = {}
    for alias in ALIASES:
        mapped = geometry_menu(alias, sites, retained)
        supported = {(size, a, b): options for size, a, b, _, _, options in
                     candidate_layouts(alias, sites, prior, sources, minimum_width=9, maximum_width=16)
                     if (size, a, b) in mapped}
        other_geometry, other_supported = independent_menu(alias, base, edges, retained, prior, sources)
        assert mapped == other_geometry and supported == other_supported
        outcome[alias] = {"geometric_placements": len(mapped), "supported_placements": len(supported),
                          "geometry_lengths": dict(sorted(Counter(size for size, _, _ in mapped).items())),
                          "source_lengths": dict(sorted(Counter(size for size, _, _ in supported).items())),
                          "visible_aligned_offsets": dict(sorted(Counter(
                              len(surviving(size, a, b, retained)) for size, a, b in supported).items()))}
    protocol = (ROOT / "notes/work/WORK_W172.md").read_text().split("### Follow-up E", 1)[1].split("\n#", 1)[0].strip()
    receipt = {"utc": utc(), "outcome": outcome, "script_sha256": digest(Path(__file__)),
               "rule_sha256": sha256(protocol.encode()).hexdigest()}
    write(OUT / "long_edge_geometry.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    run()
