"""Extend forced-alias copy registration to a finite menu of hidden row phases."""

import argparse
import json
import random
import signal
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import perf_counter

import aliases
import register as run
from crop import draw_sources
from phase import TRACTS, encode, literal_replay, phase_protocol, physical_wires, shifted_weave
from scripts.work.W154.replay import graph_summary, witnesses, within


TITLE = "### Follow-up 8 — Stress the registration tool when row phases are hidden"
SETTINGS = tuple((periods, phases) for periods in run.SETTINGS
                 for phases in product(*(range(period) for period in periods)))
SEEDS = {"fixed": range(2026120323000, 2026120323072),
         "varied": range(2026120324000, 2026120324072)}
MODES = ("independent", "joint", "oracle")
LAYOUTS = tuple(aliases.LAYOUTS)


def files(stratum):
    return {key: run.WORK / f"hidden_{stratum}_{key}.json"
            for key in ("public", "phases", "truth", "selected", "scored")}


def generate(stratum):
    paths = files(stratum)
    packets = []
    for i, seed in enumerate(SEEDS[stratum]):
        periods = run.SETTINGS[i % 3]
        rng = random.Random(seed + 800000)
        phases = tuple(rng.randrange(period) for period in periods)
        rng = random.Random(seed + 500000)
        tracts = TRACTS if stratum == "fixed" else tuple(rng.choice(LAYOUTS) for _ in range(2))
        absent = 2 - (i // 3) % 2
        copies = draw_sources(seed, tracts, absent)
        assert len(copies) == 3
        for arm, source in copies[:2]:
            rows, chart = encode(source, periods, phases, seed)
            packets.append((rows, {"seed": seed, "arm": arm, "source": source, "chart": chart,
                                   "periods": periods, "phases": phases, "tracts": tracts,
                                   "absent": None if arm == "two" else absent}))
    random.Random(SEEDS[stratum].stop + 100).shuffle(packets)
    run.write(paths["public"], [{"id": i, "rows": rows} for i, (rows, _) in enumerate(packets)])
    run.write(paths["phases"], [{"id": i, "phases": truth["phases"]} for i, (_, truth) in enumerate(packets)])
    run.write(paths["truth"], [{"id": i, **truth} for i, (_, truth) in enumerate(packets)])
    return {"packets": len(packets), "full_menu": len(SETTINGS)}


def role(settings, receiver):
    periods, phases = settings
    return periods[0], phases[0], periods[receiver], phases[receiver]


def role_bank():
    return [sorted({role(settings, n) for settings in SETTINGS}) for n in (1, 2)]


@lru_cache(maxsize=None)
def exact_index(local):
    p, h, q, k = local
    left = physical_wires(p, h)
    right = physical_wires(q, k)
    valid = aliases.alias_conditions(left, right)
    return [(window, tuple((i, j) for i, j, lo, hi in valid[window[1] - window[0]]
                           if window[0] <= lo and hi < window[0] + window[2]))
            for window in LAYOUTS]


@lru_cache(maxsize=None)
def literal_index(local):
    p, h, q, k = local
    anchor = [tuple((0, pos, a) for a in range(3)) for pos in range(26)]
    base = [tuple((1, pos, a) for a in range(3)) for pos in range(26)]
    cipher = {cell: pos for pos, cell in enumerate(shifted_weave(anchor, p, h))}
    result = []
    for a, b, width in LAYOUTS:
        receiver = base.copy()
        receiver[b:b + width] = anchor[a:a + width]
        right = shifted_weave(receiver, q, k)
        found = tuple(sorted((cipher[cell], j) for j, cell in enumerate(right) if cell in cipher))
        result.append(((a, b, width), found))
    return result


@lru_cache(maxsize=None)
def buckets(local, method):
    grouped = defaultdict(list)
    for window, packed in (exact_index(local) if method == "fast" else literal_index(local)):
        if len(packed) >= 2:
            grouped[packed].append(window)
    return {pair: min(windows, key=lambda w: (w[2], w)) for pair, windows in grouped.items()}


def build(replay=False):
    roles = set().union(*map(set, role_bank()))
    windows = 0
    nonempty = 0
    for local in sorted(roles):
        claims = exact_index(local)
        if replay:
            assert claims == literal_index(local)
        windows += len(claims)
        nonempty += sum(len(aliases) > 0 for _, aliases in claims)
    return {"local_cases": len(roles), "local_hypotheses": windows, "with_aliases": nonempty,
            "roles_per_receiver": list(map(len, role_bank()))}


def rank_leg(entry):
    repeated, count, window = entry
    return -repeated, -count, window[-1], window


def local_proposals(rows, method):
    offers = [{}, {}]
    for n, roles in enumerate(role_bank(), 1):
        for local in roles:
            possible = []
            for packed, window in buckets(local, method).items():
                symbols = {rows[0][i] for i, _ in packed}
                if len(symbols) < 2:
                    continue
                if all(rows[0][i] == rows[n][j] for i, j in packed):
                    possible.append((len(symbols), len(packed), window))
            if possible:
                offers[n - 1][local] = min(possible, key=rank_leg)
    return offers


def selections(offers, true_phases):
    possibilities = {"independent": [[], []], "oracle": [[], []]}
    joint = []
    for idx, setup in enumerate(SETTINGS):
        pair = [offers[n - 1].get(role(setup, n)) for n in (1, 2)]
        if all(pair):
            weak, strong = sorted(tuple(entry[:2]) for entry in pair)
            a, b = [entry[2] for entry in pair]
            rank = (-weak[0], -weak[1], -strong[0], -strong[1], a[2] + b[2], a, b, idx)
            joint.append((rank, pair))
        for n, option in enumerate(pair):
            if option:
                key = (*rank_leg(option), idx)
                possibilities["independent"][n].append((key, option))
                if setup[1] == true_phases:
                    possibilities["oracle"][n].append((key, option))
    chosen = {name: [min(offers)[1] if offers else None for offers in legs]
              for name, legs in possibilities.items()}
    if joint:
        chosen["joint"] = min(joint)[1]
    else:
        single = [(rank_leg(option)[:3], n, rank_leg(option)[3], option)
                  for n, option in enumerate(chosen["independent"]) if option]
        chosen["joint"] = [None, None]
        if single:
            _, n, _, choice = min(single)
            chosen["joint"][n] = choice
    return {name: [entry[2] if entry else None for entry in best] for name, best in chosen.items()}


def select(stratum):
    paths = files(stratum)
    census = build()
    output = []
    for packet, oracle in zip(run.read(paths["public"]), run.read(paths["phases"])):
        assert oracle["id"] == packet["id"]
        offers = local_proposals(packet["rows"], "fast")
        output.append({"id": packet["id"], "windows": selections(offers, tuple(oracle["phases"]))})
    assert len(output) == 2 * len(SEEDS[stratum])
    run.write(paths["selected"], {"packets": output, "protocol_sha256": phase_protocol(TITLE),
                                  "public_sha256": run.digest(paths["public"]),
                                  "phases_sha256": run.digest(paths["phases"]), "census": census})
    return {"packets": len(output), **census}


def inverse_labels(row, p, h):
    return run.prior.inverse_slots(row[:h], p) + run.prior.inverse_slots(row[h:], p)


def direct_wires(row, p, h):
    wires = [dict() for _ in row]
    for label, coords in zip(row, physical_wires(p, h)):
        for lane, (site, axis) in enumerate(coords):
            wires[site][axis] = (label, lane)
    return wires


def slot_tables(rows, method):
    builder = inverse_labels if method == "fast" else direct_wires
    return [{(p, h): builder(row, p, h) for p in (3, 5, 7) for h in range(p)}
            for row in rows]


def edges_for(tables, window, n, local):
    p, h, q, k = local
    if window is None:
        return ()
    a, b, width = window
    left = tables[0][p, h]
    right = tables[n][q, k]
    return tuple((left[i][axis], right[j][axis])
                 for i, j in zip(range(a, a + width), range(b, b + width)) for axis in range(3))


def fast_collisions(edges):
    parents = list(range(249))

    def root(cell):
        while parents[cell] != cell:
            parents[cell] = parents[parents[cell]]
            cell = parents[cell]
        return cell

    for a, b in edges:
        parents[root(a)] = root(b)
    seen = set()
    for start in range(0, 249, 3):
        triple = (root(start), root(start + 1), root(start + 2))
        if triple in seen:
            return True
        seen.add(triple)
    return False


def direct_collisions(edges):
    if not edges:
        return False
    neighbors = defaultdict(set)
    for a, b in edges:
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    if not neighbors:
        return False
    components = {}
    for vertex in neighbors:
        if vertex in components:
            continue
        pending = [vertex]
        components[vertex] = vertex
        while pending:
            current = pending.pop()
            for adjacent in neighbors[current]:
                if adjacent not in components:
                    components[adjacent] = vertex
                    pending.append(adjacent)
    touched = {label for label, _ in components}
    signatures = set()
    for label in touched:
        slots = tuple((label, axis) for axis in range(3))
        if not all(slot in components for slot in slots):
            continue
        key = tuple(components[slot] for slot in slots)
        if key in signatures:
            return True
        signatures.add(key)
    return False


def score_windows(tables, windows, settings, method):
    collisions = fast_collisions if method == "fast" else direct_collisions
    edges = [dict(), dict()]
    individual = [dict(), dict()]
    retained = {"row1": [], "row2": [], "union": []}
    added = []
    for setting in settings:
        setup = SETTINGS[setting]
        choice = [role(setup, n) for n in (1, 2)]
        for n, key in enumerate(choice, 1):
            if key not in individual[n - 1]:
                part = edges_for(tables, windows[n - 1], n, key)
                edges[n - 1][key] = part
                individual[n - 1][key] = collisions(part)
        failed1, failed2 = [individual[n][key] for n, key in enumerate(choice)]
        if not failed1:
            retained["row1"].append(setting)
        if not failed2:
            retained["row2"].append(setting)
        combined = edges[0][choice[0]], edges[1][choice[1]]
        if failed1 or failed2 or collisions(combined[0] + combined[1]):
            if not failed1 and not added and method == "replay":
                stages = [graph_summary((combined[0],)), graph_summary((combined[1],)),
                          graph_summary(combined)]
                certificate = witnesses(tuple(set(x) | {tuple(reversed(p)) for p in x} for x in combined), stages)
                assert certificate
                added.append({"setting": setting, **certificate})
        else:
            retained["union"].append(setting)
    return retained, added


def menu_for(mode, phases):
    if mode == "oracle":
        return [i for i, (_, h) in enumerate(SETTINGS) if h == phases]
    return range(len(SETTINGS))


def score(stratum):
    paths = files(stratum)
    proposals = run.read(paths["selected"])
    assert proposals["public_sha256"] == run.digest(paths["public"])
    output = []
    for packet, oracle, proposal in zip(run.read(paths["public"]), run.read(paths["phases"]), proposals["packets"]):
        assert packet["id"] == oracle["id"] == proposal["id"]
        tables = slot_tables(packet["rows"], "fast")
        phases = tuple(oracle["phases"])
        outcomes = {mode: score_windows(tables, proposal["windows"][mode], menu_for(mode, phases), "fast")[0]
                    for mode in MODES}
        output.append({"id": packet["id"], "outcomes": outcomes})
    assert len(output) == 2 * len(SEEDS[stratum])
    run.write(paths["scored"], {"packets": output, "selected_sha256": run.digest(paths["selected"])})
    return {"packets": len(output)}


def paper_checks(index, rows, periods, phases, windows, chart, source):
    cells = []
    for row, p, h in zip(rows, periods, phases):
        table = direct_wires(row, p, h)
        decoded = [tuple(chart[label][lane] for label, lane in (position[axis] for axis in range(3)))
                   for position in table]
        cells.append(decoded)
    assert cells == [list(map(tuple, r)) for r in source]
    for n, window in enumerate(windows, 1):
        if window:
            a, b, w = window
            yield sum(x != y for x, y in zip(cells[0][a:a + w], cells[n][b:b + w]))
        else:
            yield None


def verify(stratum):
    paths = files(stratum)
    public = run.read(paths["public"])
    phases = run.read(paths["phases"])
    truths = run.read(paths["truth"])
    selected = run.read(paths["selected"])
    scored = run.read(paths["scored"])
    assert selected["protocol_sha256"] == phase_protocol(TITLE)
    assert selected["public_sha256"] == run.digest(paths["public"])
    assert selected["phases_sha256"] == run.digest(paths["phases"])
    assert scored["selected_sha256"] == run.digest(paths["selected"])
    assert selected["census"] == build(replay=True)
    stats = {mode: {arm: Counter() for arm in ("two", "position_shuffle")} for mode in MODES}
    records = []
    certificates = []
    stage_checks = 0
    for packet, supplied, truth, sealed, summary in zip(public, phases, truths, selected["packets"], scored["packets"]):
        i = packet["id"]
        assert i == supplied["id"] == truth["id"] == sealed["id"] == summary["id"]
        h = tuple(supplied["phases"])
        assert h == tuple(truth["phases"])
        p = tuple(truth["periods"])
        idx = SETTINGS.index((p, h))
        chart = tuple(map(tuple, truth["chart"]))
        rows = packet["rows"]
        arm = truth["arm"]
        source = truth["source"]
        literal_replay(rows, chart, source, [physical_wires(period, phase) for period, phase in zip(p, h)])
        for n, (a, b, width) in enumerate(truth["tracts"], 1):
            left = list(map(tuple, source[0][a:a + width]))
            right = list(map(tuple, source[n][b:b + width]))
            if n == truth["absent"]:
                assert Counter(left) == Counter(right) and left != right
            else:
                assert left == right
        proposal = json.loads(json.dumps(selections(local_proposals(rows, "replay"), h)))
        assert proposal == sealed["windows"]
        tables = slot_tables(rows, "replay")
        info = {"id": i, "seed": truth["seed"], "arm": arm, "true": idx}
        for mode, windows in proposal.items():
            settings = menu_for(mode, h)
            audit, proofs = score_windows(tables, windows, settings, "replay")
            stage_checks += 3 * len(settings)
            assert audit == summary["outcomes"][mode]
            certificates.extend({"id": i, "mode": mode, **proof} for proof in proofs)
            mismatches = list(paper_checks(idx, rows, p, h, windows, chart, source))
            proper = [n != truth["absent"] and within(window, master)
                      for n, (window, master) in enumerate(zip(windows, truth["tracts"]), 1)]
            correct_shifts = [n != truth["absent"] and w is not None and w[1] - w[0] == m[1] - m[0]
                              for n, (w, m) in enumerate(zip(windows, truth["tracts"]), 1)]
            survivors = audit["union"]
            surviving_periods = {SETTINGS[s][0] for s in survivors}
            retained = idx in survivors
            added = len(set(audit["row1"]) - set(survivors) - {idx})
            tally = stats[mode][arm]
            tally["packets"] += 1
            tally["both_selected"] += all(windows)
            tally["both_correct"] += all(proper)
            tally["both_correct_shifts"] += all(correct_shifts)
            tally["dual_true_retained"] += all(proper) and retained
            tally["dual_incremental"] += all(proper) and retained and bool(added)
            tally["true_setting_retained"] += retained
            tally["unique_true_period"] += surviving_periods == {p}
            tally["unique_other_period"] += len(surviving_periods) == 1 and p not in surviving_periods
            tally["unique_true_setting"] += survivors == [idx]
            tally["all_rejected"] += not survivors
            for n, is_proper in enumerate(proper):
                if is_proper:
                    assert mismatches[n] == 0
                    tally["true_excluded_on_genuine"] += idx not in audit[f"row{n + 1}"]
            if all(proper):
                tally["true_excluded_on_genuine"] += not retained
            info[mode] = {"windows": windows, "correct": proper, "n_survivors": len(survivors),
                          "n_period_tuples": len(surviving_periods), "survives": retained,
                          "unique_true_setting": survivors == [idx], "added_rivals": added}
        records.append(info)
    assert len(records) == len(public) == len(truths) == len(phases) == len(selected["packets"]) == len(scored["packets"])
    qualifies = {name: (t["two"]["dual_true_retained"] >= 66
                        and t["position_shuffle"]["both_selected"] <= 4
                        and not any(stat["true_excluded_on_genuine"] for stat in t.values()))
                 for name, t in stats.items()}
    receipt = {"qualifies": qualifies, "stats": stats, "records": records, "certificate_examples": certificates,
               "stages_replayed": stage_checks, "positions_reencoded": len(records) * 78,
               "census": selected["census"], "protocol_sha256": phase_protocol(TITLE),
               "pins": {path.name: run.digest(path) for path in (*paths.values(), Path(__file__))}}
    run.write(run.ROOT / f"results/work/W154/hidden_phase_{stratum}.json", receipt)
    return {key: receipt[key] for key in ("qualifies", "stats", "stages_replayed", "census")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "score", "verify"))
    parser.add_argument("stratum", choices=tuple(SEEDS))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    tasks = {"generate": generate, "select": select, "score": score, "verify": verify}
    output = tasks[args.stage](args.stratum)
    print(json.dumps({**output, "seconds": perf_counter() - started}, indent=2))


if __name__ == "__main__":
    main()
