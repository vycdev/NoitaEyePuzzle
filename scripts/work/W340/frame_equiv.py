"""Verify the free-clock change of origin when the leading glyph is external."""

import itertools
import json

import copies
import trial


def main():
    raw, physical, _ = trial.read_eye()
    windows, _ = copies.atlas_windows()
    endpoints = sorted({cell for comparison in windows["all"] for cell in comparison})
    checks = []
    for direction in ("printed", "reversed"):
        count = 0
        closest = min(len(row) for row in raw.values())
        for phase in range(30):
            retained = copies.Routing(direction, phase, 1, False)
            external = copies.Routing(direction, (phase + 1) % 30, 2, False)
            lead_rail = int(retained.bits()[phase])
            forward = copies.routes(raw, retained)
            back = copies.routes(raw, external)
            for name, i in endpoints:
                c, prior, rail, k = forward[name, i]
                d, before, other, l = copies.reverse_endpoint((name, i), external)
                assert back[name, i] == (d, before, other, l)
                assert c == d == i + 1 and rail == other and prior == before and prior >= 2
                assert physical[name][prior][2] == physical[name][before][2]
                assert k - l == int(rail == lead_rail)
                closest = min(closest, prior)
                count += 1
        checks.append({"direction": direction, "checked_endpoints": count, "lowest_raw_predecessor": closest})
    orders = {}
    for group in copies.GROUPS[:2]:
        names = {c[0] for e in windows[group] for c in e}
        size = len(names)
        # Check the map and its inverse over each full Cartesian phase space.
        mapped = bytearray(30 ** size)
        for phases in itertools.product(range(30), repeat=size):
            shift = tuple((n + 1) % 30 for n in phases)
            assert tuple((n - 1) % 30 for n in shift) == phases
            k = 0
            for n in shift:
                k = k * 30 + n
            assert not mapped[k]
            mapped[k] = 1
        assert all(mapped)
        orders[group] = len(mapped)
    report = {"utc": trial.utc(), "endpoint_checks": checks, "mapped_tuple_counts_per_direction": orders}
    trial.save(trial.RESULTS / "frame_equivalence.json", report)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
