"""Replay the catalogue extremal bound and both blocked geometry witnesses."""

from itertools import combinations, product
import time

from catalogue import atlas_rows
from linked import LABELS, MODES, ORDER
from run import RESULTS, dump, load, utc
from verify import independent_mask, physical_bodies


def preserve_seventeen(panel, atlas, report):
    results = {mode: {} for mode in MODES}
    exclusions = {}
    for excluded in atlas:
        retained = {name: legs for name, (legs, _) in atlas.items() if name != excluded}
        protected = {body: set() for body in ORDER}
        for legs in retained.values():
            for body, lo, hi in legs:
                protected[body].update(range(lo, hi))
        forced_ordinary = {panel[body][i] for body, cells in protected.items() for i in cells}
        possible = sorted(set(LABELS) - forced_ordinary)
        exclusions[excluded] = possible
        for pool in combinations(possible, 3):
            for mode in MODES:
                for body, cells in protected.items():
                    blocks = independent_mask(panel[body], set(pool), mode)
                    if blocks is None or any(i in cells for lo, hi in blocks for i in range(lo, hi)):
                        break
                else:
                    results[mode].setdefault(pool, []).append(excluded)
    for mode in MODES:
        assert len(results[mode]) == report["global_intact"]["modes"][mode]["ties"]
        assert all(len(omitted) == 1 for omitted in results[mode].values())
    return {
        "unused_by_omitted_pair": exclusions,
        "witnesses": {mode: [{"pool": pool, "omitted": omissions[0]} for pool, omissions in sorted(rows.items())]
                      for mode, rows in results.items()},
    }


def blocked_placements(panel, atlas, report):
    blockers = {}
    for key, row in report["eye"]["states"].items():
        if not row["core_placements"]:
            continue
        name, side = key.split("/")
        legs = atlas[name][0]
        a, b = [panel[body][lo:hi] for body, lo, hi in legs]
        arrows = set(zip(a, b))
        halos = [range(lo - 4, lo) if side == "left" else range(hi, hi + 4)
                 for body, lo, hi in legs]
        compatible = []
        for first in product(*(list(halo)[:-1] for halo in halos)):
            kept = [tuple(i for i in halo if i not in (pos, pos + 1)) for halo, pos in zip(halos, first)]
            paired = set(zip(*(tuple(panel[body][i] for i in indices)
                               for (body, _, _), indices in zip(legs, kept))))
            if len(paired) != 2 or not paired <= arrows:
                continue
            proposed = {panel[body][i] for (body, _, _), i in zip(legs, first)}
            conflict = sorted((body, i, panel[body][i]) for body, lo, hi in legs for i in range(lo, hi)
                              if panel[body][i] in proposed)
            assert conflict
            compatible.append({"first_positions": first, "core_arrows": sorted(paired),
                               "marker_labels": sorted(proposed), "conflicts": conflict})
        assert len(compatible) == row["core_placements"] and not row["pool_shortlist"]
        blockers[key] = compatible
    return blockers


if __name__ == "__main__":
    start = time.perf_counter()
    panel, _ = physical_bodies()
    atlas = atlas_rows()
    catalogue = load(RESULTS / "catalogue.json")
    certificate = {"maximum_core_coverage": preserve_seventeen(panel, atlas, catalogue),
                   "blocked_placements": blocked_placements(panel, atlas, catalogue),
                   "utc": utc(), "seconds": time.perf_counter() - start}
    dump(RESULTS / "core_certificates.json", certificate)
    print(certificate["maximum_core_coverage"]["witnesses"], flush=True)
