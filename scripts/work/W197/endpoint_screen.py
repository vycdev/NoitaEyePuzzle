"""Generate W197 packets and seal public-only Trifid registrations."""

import argparse
import random
import sys
from itertools import product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W177"))
import boundary_screen as w177

WORK = ROOT / "generated/work_W197"
RESULTS = ROOT / "results/work/W197"
NOTE = ROOT / "notes/work/WORK_W197.md"
SEED = 202612032197000
ORDER = 202612032197999
ERRORS = (-2, -1, 0, 0, 0, 0, 1, 2)
MODES = {"start": (None, 0), "tolerance1": (1, 0),
         "tolerance2": (2, 0), "shifted3": (2, 3)}


def paths(stem):
    return {name: WORK / f"{stem}_{name}.json" for name in ("public", "truth", "seal")}


def protocol_pin():
    section = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    return w177.hashlib.sha256(section.split("\n## What was run\n", 1)[0].encode()).hexdigest()


def generate(stem="primary", seed_base=SEED, order_seed=ORDER, no_double=False, separate_cues=False):
    pairs, counts = [], []
    geometries = w177.plant_menu()
    assert len(geometries) == 146
    for setting, periods in enumerate(w177.PERIODS):
        retained = 0
        unmatched, repeated = 0, 0
        for num in range(w177.DRAW_CAP):
            seed = seed_base + setting * w177.DRAW_CAP + num
            absent = 2 - retained % 2
            draw = w177.draw(geometries, seed, absent)
            if draw is None:
                unmatched += 1
                continue
            tracts, bank, sources, match = draw
            encoded = {arm: w177.encode(source, periods, (0, 0, 0), seed)
                       for arm, source in sources.items()}
            if no_double and any(a == b for rows, _ in encoded.values() for row in rows
                                 for a, b in zip(row, row[1:])):
                repeated += 1
                continue
            cue_seed = 2 * seed if separate_cues else seed
            errors = [random.Random(cue_seed + 600000 + leg).choice(ERRORS) for leg in range(2)]
            cues = [window[2] + error for window, error in zip(tracts, errors)]
            for arm, source in sources.items():
                rows, chart = encoded[arm]
                public = {"rows": rows, "starts": [window[1] for window in tracts], "lengths": cues}
                truth = {"seed": seed, "tuple_index": setting, "arm": arm, "tracts": tracts,
                         "absent": None if arm == "two" else absent, "errors": errors,
                         "source": source, "bank": bank, "chart": chart, "match": match}
                pairs.append((public, truth))
            retained += 1
            if retained == w177.N_PER_TUPLE:
                break
        counts.append({"tuple": periods, "kept": retained, "attempts": num + 1,
                       "failed_match": unmatched})
        if no_double:
            counts[-1]["repeated"] = repeated
    random.Random(order_seed).shuffle(pairs)
    files = paths(stem)
    w177.write(files["public"], [{"id": n, **packet} for n, (packet, _) in enumerate(pairs)])
    w177.write(files["truth"], {"protocol": protocol_pin(), "counts": counts, "packets": [
        {"id": n, **truth} for n, (_, truth) in enumerate(pairs)]})
    return {"draws": counts, "packets": len(pairs)}


def option_index():
    """Restrict the W177 forced-alias index to allowed exact receiver starts."""
    allowed = frozenset(w177.plant_menu())
    starts = sorted({window[1] for window in allowed})
    result = []
    for receiver in w177.compile_index():
        by_start = {start: [] for start in starts}
        for setting, window, forced in receiver:
            if window in allowed:
                by_start[window[1]].append((setting, window, forced))
        result.append(by_start)
    return result


def mode_masks(menus, lengths):
    return {
        mode: [tuple(i for i, w in enumerate(menu)
                     if tolerance is None or abs(w[2] - cue - offset) <= tolerance)
               for menu, cue in zip(menus, lengths)]
        for mode, (tolerance, offset) in MODES.items()
    }


def survives(slots, first, second):
    registration = w177.prior.prior
    closure = registration.Closure(83)
    for receiver, window in enumerate((first, second), 1):
        if window is not None:
            a, b, width = window
            closure.add_copy(slots[0][a:a + width], slots[receiver][b:b + width], (0, width), 0)
    return not closure.summarize()["rejected"]


def closure_table(rows, menus):
    """Use monotonic single-tract rejection to avoid redundant union checks."""
    tables, counts = [], []
    for setting, periods in enumerate(w177.PERIODS):
        slots = [w177.prior.prior.inverse_slots(row, period) for row, period in zip(rows, periods)]
        first = [i for i, win in enumerate(menus[0]) if survives(slots, win, None)]
        second = [j for j, win in enumerate(menus[1]) if survives(slots, None, win)]
        tested = len(first) * len(second)
        pairs = [(i, j) for i, j in product(first, second)
                 if survives(slots, menus[0][i], menus[1][j])]
        counts.append(tested)
        tables.append(pairs)
    return tables, counts


def endpoint_ranges(windows):
    endpoints = [(a, a + width, b, b + width) for a, b, width in windows]
    return [[min(col), max(col)] for col in zip(*endpoints)] if endpoints else [None] * 4


def projections(tables, menus, permitted):
    mode_tables = []
    first, second = map(frozenset, permitted)
    for table in tables:
        pairs = [(i, j) for i, j in table if i in first and j in second]
        projection = [sorted({pair[leg] for pair in pairs}) for leg in range(2)]
        ranges = [endpoint_ranges([menu[index] for index in ids])
                  for menu, ids in zip(menus, projection)]
        mode_tables.append({"pairs": len(pairs), "projection": projection, "ranges": ranges})
    return mode_tables


def decide(packet, index):
    rows = packet["rows"]
    starts = packet["starts"]
    hypotheses = [by_start[start] for by_start, start in zip(index, starts)]
    menus = [sorted({window for _, window, _ in leg}) for leg in hypotheses]
    options = [w177.aliases.matching_candidates(rows[0], row, leg)
               for row, leg in zip(rows[1:], hypotheses)]
    table, checks = closure_table(rows, menus)
    modes = {}
    closure_cache = {}
    for mode, allowed in mode_masks(menus, packet["lengths"]).items():
        permitted = [{menu[i] for i in ids} for menu, ids in zip(menus, allowed)]
        filtered = [[item for item in hits if item[2] in mask]
                    for hits, mask in zip(options, permitted)]
        choices = [w177.aliases.propose(hits, "narrow") for hits in filtered]
        windows = tuple(choice[2] if choice else None for choice in choices)
        if windows not in closure_cache:
            closure_cache[windows] = w177.prior.score_windows(rows, windows, w177.PERIODS)
        closure = closure_cache[windows]
        aliases = [{(item[3], item[2]) for item in leg} for leg in filtered]
        alias_pairs = [[(i, j) for i, j in pairs
                        if (period, menus[0][i]) in aliases[0] and (period, menus[1][j]) in aliases[1]]
                       for period, pairs in enumerate(table)]
        modes[mode] = {
            "admitted": allowed, "choices": choices, "closure": closure,
            "periods": [[k for k, stage in enumerate(closure) if not stage[s]["rejected"]]
                        for s in range(3)],
            "endpoints": projections(table, menus, allowed),
            "aliased_endpoints": projections(alias_pairs, menus, allowed),
        }
    return {"id": packet["id"], "menus": menus, "options": options, "table": table,
            "union_checks": checks, "modes": modes}


def seal(stem="primary"):
    files = paths(stem)
    index = option_index()
    packets = [decide(packet, index) for packet in w177.read(files["public"])]
    w177.write(files["seal"], {"protocol": protocol_pin(), "public": w177.digest(files["public"]),
                               "packets": packets})
    return {"packets": len(packets), "union_checks": sum(sum(p["union_checks"]) for p in packets),
            "surviving_pairs": sum(sum(map(len, p["table"])) for p in packets),
            "sha256": w177.digest(files["seal"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "seal"))
    args = parser.parse_args()
    task = {"generate": generate, "seal": seal}[args.stage]
    start = perf_counter()
    print(w177.json.dumps({**task(), "wall_seconds": perf_counter() - start}, indent=2))


if __name__ == "__main__":
    main()
