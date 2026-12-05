"""Full-alphabet fixture whose long-cycle widths force a 62-site minimum."""

from itertools import chain
import time

from engine import RESULTS, caps_at, cpu, demands, save, utc
from packets import ALPHABET, HOLD, PARTITION, emit, hex_digest, require, verify_witness


def construct():
    ordered = sorted(ALPHABET - {HOLD})
    cycles = []
    offset = 0
    for period in PARTITION:
        cycles.append(ordered[offset:offset + period])
        offset += period
    active = set(chain.from_iterable(cycle[:26] for cycle in cycles))
    fallback = min(active)
    construction = {}
    panels = []
    for cycle in cycles:
        period = len(cycle)
        for origin, label in enumerate(cycle):
            residues = [r for r in range(period) if cycle[(origin + r) % period] in active]
            ticks = []
            if period == 37:
                for residue in residues:
                    tick = residue
                    while tick % 35 in {t % 35 for t in ticks}:
                        tick += 37
                    ticks.append(tick)
            elif period == 2:
                ticks = list(range(26))
            else:
                ticks = residues
            require(len({t % 35 for t in ticks}) == len({t % 37 for t in ticks}) == 26,
                    "Constructed demand does not force both width floors")
            require(any(t % 2 for t in ticks), "Constructed demand lacks an odd tick")
            selected = set(ticks)
            panels.append((tuple(cycle[(origin + t) % period] if t in selected else fallback
                                 for t in range(max(ticks) + 1)),))
            construction[label] = selected
    return tuple(panels), cycles, active, construction


def main():
    started, wall, t0 = utc(), time.monotonic(), cpu()
    tape, cycles, active, construction = construct()
    wire = emit(tape, cycles, "clock", HOLD)
    require(set(chain.from_iterable(row for panel in wire for row in panel)) == ALPHABET,
            "Over-capacity fixture missed a label")
    built = cpu()
    ticks, release, traces = demands(wire)
    require(all(construction[label] <= ticks[label] for label in construction),
            "Stationary replay missed a commanded read")
    floors = [min(len({t % period for t in values}) for values in ticks.values()) for period in (35, 37)]
    parity_only_even = sum(all(t % 2 == 0 for t in values) for values in release.values())
    require(floors == [26, 26] and parity_only_even == 0, "Width or parity certificate differs")
    direct = verify_witness(wire, traces, cycles, "clock", HOLD, 62)
    require(direct["total"] == len(active) == 62 and direct["selector_sha256"] == hex_digest(tape),
            "The two physical replays disagree on the over-capacity fixture")
    counts = {}
    for target in range(1, 62):
        menu = [(a, b, s) for s in range(6) for a, b in caps_at(target, 35, 37, 5, s)]
        require(all(s or a < 26 or b < 26 for a, b, s in menu), "A sub-62 split escaped the bound")
        counts[target] = len(menu)
    # The direct bound also covers totals where the saturation menu is empty.
    require(sum(floors) + 10 == direct["total"], "Forced lower bound and physical upper differ")
    finished = cpu()
    require(built - t0 <= 5 and finished - built <= 5, "Fixture CPU budget exceeded")
    save(RESULTS / "overcapacity.json", {
        "start_utc": started, "end_utc": utc(), "wall_seconds": time.monotonic() - wall,
        "cpu_seconds": {"search": built - t0, "replay": finished - built},
        "archive_used": False, "synthetic_panels": len(wire), "odd_tick_origins": len(ticks),
        "long_marginal_floors": floors, "checked_catalog_splits": counts,
        "exact_minimum": 62, "witness": direct,
    })
    print(f"Full-alphabet capacity fixture: {direct['events']} events, exact minimum 62", flush=True)


if __name__ == "__main__":
    main()
