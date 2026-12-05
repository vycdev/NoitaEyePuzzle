"""One-row excursion swaps with supplied parent cycles."""

from collections import Counter, defaultdict
import json
from itertools import islice
import time

from engine import BULK, RESULTS, cpu, demands, save, sha, utc
from packets import HOLD, hex_digest, require, verify_witness
from physical import invert_physical, sites_used
from row_euler import edges


def candidates(wire):
    seen = set()
    for i, panel in enumerate(wire):
        for j in range(1, len(panel)):
            row = panel[j]
            walk = (panel[j - 1][-1], *row)
            where = defaultdict(list)
            for k, glyph in enumerate(walk):
                where[glyph].append(k)
            for glyph in sorted(where):
                locations = where[glyph]
                for a, b, c in zip(locations, locations[1:], locations[2:]):
                    changed = walk[1:a + 1] + walk[b + 1:c + 1] + walk[a + 1:b + 1] + walk[c + 1:]
                    key = (i, j, changed)
                    if changed != row and key not in seen:
                        seen.add(key)
                        yield i, j, changed


def test(parent):
    wire = tuple(tuple(tuple(row) for row in panel) for panel in parent["wire"])
    cycles = parent["cycles"]
    results = []
    for panel_index, row_index, changed in islice(candidates(wire), 256):
        panel = wire[panel_index]
        original = panel[row_index]
        previous = panel[row_index - 1][-1]
        require(Counter(changed) == Counter(original) and changed[-1] == original[-1]
                and edges(previous, changed) == edges(previous, original), "Excursion match failed")
        new_panel = panel[:row_index] + (changed,) + panel[row_index + 1:]
        edited = wire[:panel_index] + (new_panel,) + wire[panel_index + 1:]
        selectors = invert_physical(edited, cycles, "clock", HOLD)
        nsites = sum(sites_used(selectors, cycles))
        row = dict(panel=panel_index, row_pair=row_index, changed_positions=sum(
            a != b for a, b in zip(original, changed, strict=True)), support=nsites)
        search_done = cpu()
        if nsites <= 60:
            _, _, traces = demands(edited)
            witness = verify_witness(edited, traces, cycles, "clock", HOLD, 60)
            require(witness["total"] == nsites and witness["selector_sha256"] == hex_digest(selectors),
                    "The perturbed wire did not re-emit")
            row.update(selector_sha256=witness["selector_sha256"], edited_wire_sha256=hex_digest(edited),
                       changed_row=changed)
        yield row, cpu() - search_done


def main():
    started, wall, t0 = utc(), time.monotonic(), cpu()
    path = BULK / "frozen_packets.json"
    frozen = json.loads((RESULTS / "fresh.json").read_bytes())
    require(sha(path) == frozen["packet_sha256"], "Frozen packets changed")
    parents = [p for p in json.loads(path.read_bytes()) if p["arm"] == "plant" and "wire" in p]
    results = []
    replay = 0.0
    for parent in parents:
        rows = []
        for row, cost in test(parent):
            rows.append(row)
            replay += cost
            require(replay < 5 and cpu() - t0 - replay < 5, "Local excursion CPU margin exceeded")
        results.append(dict(ticket=parent["ticket"], candidates=rows,
                            parent_sites=parent["planted_sites"], feasible=sum(r["support"] <= 60 for r in rows)))
    save(RESULTS / "small_euler.json", {
        "start_utc": started, "end_utc": utc(), "wall_seconds": time.monotonic() - wall,
        "cpu_seconds": {"search": cpu() - t0 - replay, "replay": replay}, "parents": results,
    })
    print(f"One-row excursion witnesses per parent: {[row['feasible'] for row in results]}", flush=True)


if __name__ == "__main__":
    main()
