"""Independently stitch checked intervals, replay witnesses, and regenerate proof chunks."""

from hashlib import sha256
import json
from math import comb
import struct
import sys
import time

from closeout315 import CPU_LIMIT, save, utc
from continuation315 import eye_frames
from frames import BULK, HOLD, RESULTS, SOURCE, demand_digest
from native import Catalog, Join, Model, Native, U64, pin


def replay(cycles, panels, expected=None):
    # Work directly with the emitted card's physical position under the fixed
    # cycle order. No abstract demand trace or selector bank enters the replay.
    successor = {before: after for cycle in cycles
                 for before, after in zip(cycle, cycle[1:] + cycle[:1], strict=True)}
    successor[HOLD] = HOLD
    seen = set()
    for panel in panels:
        location = list(range(83))
        for emitted in panel:
            site = location[emitted]
            if site == HOLD:
                raise ValueError("Frozen witness hits hold during physical inversion")
            prior = location.index(HOLD)
            location[prior], location[emitted] = site, HOLD
            seen.add(site)
            location = [successor[address] for address in location]
    used = [sorted(seen.intersection(cycle)) for cycle in cycles]
    if expected is not None and used != expected:
        raise ValueError("Independent physical inversion disagrees on support")
    return sum(map(len, used))


def regenerate(native, period, cap, anchor, later, recipe, menu, seconds, all_candidates=False):
    start, stop, records, candidates, expected = recipe
    deadline = time.process_time() + seconds
    path = BULK / "closeout.proof"
    output = BULK / "closeout.supports"
    args = (period, len(later), cap, (U64 * len(later))(*later), anchor)
    stats = (U64 * 5)()
    code = native.make(*args, start, records, seconds * 0.62, stats, bytes(path))
    if code == -1 and stats[2] < records:
        raise TimeoutError("Independent producer reached its CPU cap")
    if (code not in (-1, 0) or tuple(stats[1:4]) != (stop - start, records, candidates)
            or pin(path) != expected):
        raise ValueError("Recorded proof segment did not regenerate byte-for-byte")
    checked = (U64 * 3)()
    remaining = deadline - time.process_time()
    if remaining <= 0:
        raise TimeoutError("Independent producer left no CPU for verification")
    status = native.check(*args, start, int(stop == menu), remaining, checked,
                          bytes(path), bytes(output))
    if status == -1:
        raise TimeoutError("Independent checker reached its CPU cap")
    if status or list(checked) != [stop, records, candidates]:
        raise ValueError("Regenerated proof segment did not verify")
    with output.open("rb") as stream:
        raw = stream.read() if all_candidates else stream.read(8)
        candidate_masks = [row[0] for row in struct.iter_unpack("<Q", raw)]
    path.unlink()
    output.unlink()
    return ({"period": period, "cap": cap, "interval": [start, stop],
             "records": records, "survivors": candidates, "sha256": expected,
             "first_surviving_support": candidate_masks[0] if candidate_masks else None},
            candidate_masks)


def literal_graph(times, period, rank, support):
    ranked = sorted(times, key=lambda label: (-len({tick % period for tick in times[label]}), label))
    allowed = {site for site in range(period) if support & (1 << site)}

    def sites(label, origin):
        return {(tick + origin) % period for tick in times[label]}

    anchor = ranked[rank]
    if not sites(anchor, 0) <= allowed:
        raise ValueError("Selected marginal omits the anchor's demand")
    return anchor, [{label for label in ranked[rank + 1:] if sites(label, origin) <= allowed}
                    for origin in range(1, period)]


def match(graph):
    by_label = {}

    def augment(origin, visited):
        for label in sorted(graph[origin]):
            if label in visited:
                continue
            visited.add(label)
            if label not in by_label or augment(by_label[label], visited):
                by_label[label] = origin
                return True
        return False

    if not all(augment(i, set()) for i in sorted(range(len(graph)), key=lambda o: len(graph[o]))):
        return None
    return [label for label, _ in sorted(by_label.items(), key=lambda item: item[1])]


def marginal_order(times, period, rank, support):
    anchor, graph = literal_graph(times, period, rank, support)
    remainder = match(graph)
    if remainder is None:
        raise ValueError("Independent marginal matching failed")
    order = [anchor, *remainder]
    actual = {(tick + origin) % period for origin, label in enumerate(order) for tick in times[label]}
    if len(set(order)) != period or any(not support & (1 << site) for site in actual):
        raise ValueError("Marginal witness failed a literal site replay")
    return {"origin_order": order, "used_residues": sorted(actual), "anchor_rank": rank}


def joint_replay(native, split, times, chunks, counts, deadline):
    a, b = split
    candidates = {(35, a): [], (37, b): []}
    rebuilt = 0
    for p, cap, rank, anchor, later, entry, menu, _ in chunks:
        if (p, cap) not in candidates or not entry[3]:
            continue
        remaining = deadline - time.process_time()
        if remaining < 0.20:
            raise TimeoutError("Independent joint replay reached its CPU cap")
        _, supports = regenerate(native, p, cap, anchor, later, entry, menu, remaining,
                                 all_candidates=True)
        candidates[p, cap].extend(literal_graph(times, p, rank, support) for support in supports)
        rebuilt += 1
    observed = [0] * 5
    for anchor_p, graph_p in candidates[35, a]:
        for anchor_q, graph_q in candidates[37, b]:
            if time.process_time() >= deadline:
                raise TimeoutError("Independent join reached its CPU cap")
            observed[0] += 1
            if anchor_p == anchor_q:
                observed[1] += 1
                continue
            anchors = {anchor_p, anchor_q}
            whole = [row - anchors for row in graph_p + graph_q]
            if any(not row for row in whole) or len(set().union(*whole)) < len(whole):
                observed[2] += 1
            elif match(whole) is None:
                observed[3] += 1
            else:
                observed[4] += 1
    if (counts is not None and observed != counts) or observed[-1]:
        raise ValueError("Independent joint replay disagrees with certified exhaustion")
    return {"split": [a, b], "status": "EXHAUSTED", "counts": observed,
            "positive_fragments": rebuilt,
            "catalog_sizes": [len(candidates[35, a]), len(candidates[37, b])]}


def verify(name, native):
    started = time.process_time()
    receipt = json.loads((RESULTS / f"{name}.json").read_bytes())
    recipe = json.loads((RESULTS / f"{name}_replay.json").read_bytes())
    if name == "nine":
        if (any(pin(SOURCE / filename) != checksum
                for filename, checksum in receipt["ninth_reader_pins"].items())
                or pin(SOURCE / "recover315.py") != receipt["serialization_adapter_sha256"]):
            raise ValueError("The all-nine ingestion or serialization adapter changed")
    first, second = eye_frames(ninth=name == "nine")
    if (any(pin(SOURCE / name) != checksum for name, checksum in receipt["source_pins"].items())
            or receipt["demand_sha256"] != demand_digest(second[0])):
        raise ValueError("Independent final input pins disagree")
    times = second[0]
    closes = {}
    prospective = []
    anchors = chunks = support_masks = 0
    for cell in receipt["catalogs"]:
        p, cap = cell["period"], cell["cap"]
        ranked = sorted(times, key=lambda label: (-len({t % p for t in times[label]}), label))
        masks = [sum(2**t for t in sorted({tick % p for tick in times[label]}))
                 for label in ranked]
        rows = cell["anchors"]
        closed = len(rows) == len(ranked) - p + 1
        total_candidates = 0
        for rank, (expected_label, row) in enumerate(zip(ranked, rows)):
            anchors += 1
            if (row["rank"], row["label"]) != (rank, expected_label):
                raise ValueError("Canonical anchors differ on replay")
            required = masks[rank].bit_count()
            menu = comb(p - required, cap - required) if cap >= required else 0
            if menu != row["menu"]:
                raise ValueError("Independent binomial menu does not match")
            runs = recipe[f"{p}/{cap}"].get(str(rank), [])
            chain = "0" * 64
            cursor = records = survivors = 0
            for entry in runs:
                start, stop, count, positive, proof_hash = entry
                if start != cursor or not start < stop <= menu or not 0 <= positive <= count <= stop - start:
                    raise ValueError("Proof run intervals do not stitch")
                chain = sha256(bytes.fromhex(chain) + bytes.fromhex(proof_hash)).hexdigest()
                cursor = stop
                records += count
                survivors += positive
                chunks += 1
                prospective.append((p, cap, rank, masks[rank], masks[rank + 1:], entry, menu, row))
            if (cursor, records, survivors, chain) != (row["covered"], row["proofs"],
                                                       row["survived"], row["pin_chain"]):
                raise ValueError("Receipt totals do not reconcile with proof segments")
            closed &= cursor == menu
            total_candidates += survivors
            support_masks += cursor
        if total_candidates != cell["survived"] or closed != (cell["status"] == "EXHAUSTED"):
            raise ValueError("Marginal closure disagrees with interval replay")
        if closed:
            closes[p, cap] = total_candidates
    marginals = {35: 20, 37: 19}
    for (p, cap), survivors in closes.items():
        if not survivors:
            marginals[p] = max(marginals[p], cap + 1)
    if {str(p): cap for p, cap in marginals.items()} != receipt["marginal_floors"]:
        raise ValueError("Independent marginal floor differs")

    complete_pairs = []
    for split, joint in receipt["pairs"].items():
        a, b = map(int, split.split("/"))
        counters = joint["counts"]
        tested_pairs = counters[0] if counters is not None else joint["visited_pairs"]
        if counters is not None and sum(counters[1:]) != tested_pairs:
            raise ValueError("Disjoint pair classification totals disagree")
        if joint["exhausted"]:
            if (closes[35, a] * closes[37, b] != tested_pairs or (counters and counters[-1])
                    or joint["open_tile"] != [closes[35, a], 0, 0]):
                raise ValueError("Checked joint interval does not close its catalog product")
            complete_pairs.append((a, b))
    floor = receipt["initial_floor"]
    while floor < receipt["upper"]:
        targets = [(a, floor - 10 - a) for a in range(20, 36) if 19 <= floor - 10 - a <= 37]
        if any(a >= marginals[35] and b >= marginals[37]
               and not any(a <= c and b <= d for c, d in complete_pairs) for a, b in targets):
            break
        floor += 1
    if floor != receipt["floor"]:
        raise ValueError("Independent objective lower bound differs")

    checked_witnesses = [
        replay(incumbent["cycle_orders"], first[2], incumbent["sites"])
        for incumbent in receipt["incumbents"]
    ]
    if checked_witnesses != [row["total"] for row in receipt["incumbents"]]:
        raise ValueError("One incumbent does not independently replay")
    if receipt["upper"] != min(checked_witnesses):
        raise ValueError("Frozen upper is not the least checked cost")

    # Rebuild bounded pieces at the end of the independent marginal closures
    # that enter the reported floor, plus the active unclosed frontier.
    deadline = started + min(5.5, CPU_LIMIT - receipt["cpu_seconds"] - 3.5)
    fragments = []
    independent_joint = []
    if prospective:
        for a, b in complete_pairs:
            joint = receipt["pairs"][f"{a}/{b}"]
            stats = joint["counts"]
            if (stats[0] if stats is not None else joint["visited_pairs"]) <= 2000:
                try:
                    check = joint_replay(native, (a, b), times, prospective, stats, deadline)
                except TimeoutError:
                    check = {"split": [a, b], "status": "UNKNOWN"}
                independent_joint.append(check)
        choices = sorted(prospective, key=lambda item: (
            (item[0], item[1]) not in closes or closes[item[0], item[1]] != 0,
            item[0], -item[1], -item[2], -item[5][0]
        ))
        positive = sorted((item for item in prospective if item[5][3]
                           and closes.get((item[0], item[1]), 0)),
                          key=lambda item: (item[0], item[1], item[2], item[5][0]))
        if positive:
            choices.insert(0, positive[0])
        covered_cells = set()
        for p, cap, rank, anchor, later, entry, menu, _ in choices:
            if (p, cap) in covered_cells:
                continue
            seconds = deadline - time.process_time()
            if seconds < 0.5 or len(fragments) >= 4:
                break
            try:
                fragment, _ = regenerate(native, p, cap, anchor, later, entry, menu, seconds)
            except TimeoutError:
                break
            if fragment["first_surviving_support"] is not None:
                fragment["marginal_witness"] = marginal_order(
                    times, p, rank, fragment["first_surviving_support"]
                )
            fragments.append(fragment)
            covered_cells.add((p, cap))
    result = {"scope": name, "floor": floor, "upper": receipt["upper"], "anchor_rows": anchors,
              "checked_intervals": chunks, "checked_masks": support_masks,
              "witness_costs": checked_witnesses, "replayed_fragments": fragments,
              "independent_joint_replays": independent_joint}
    if name == "nine":
        result["first_eight_costs_of_nine_incumbents"] = [
            replay(incumbent["cycle_orders"], first[2][:-1])
            for incumbent in receipt["incumbents"]
        ]
    result["cpu_seconds"] = time.process_time() - started
    return result


def joint_control(native):
    times = {label: {2 * label + 1} if label < 6 else set(range(8)) for label in range(9)}
    cells = []
    for period, cap in ((3, 1), (4, 2)):
        model = Model(times, period)
        cell = Catalog(model, Model(times, period), cap, f"explicit_joint_{period}")
        while not cell.complete():
            if not cell.advance(native, 0.5):
                raise ValueError("Exact hand-built control capped")
        if not cell.supports:
            raise ValueError("Expected both marginal support menus to survive")
        cells.append(cell)
    test = Join()
    if test.advance(native, *cells, 1) is not None or not test.complete:
        raise ValueError("Expected complete rejection of two individually feasible catalogs")
    return {"marginal_supports": [len(cell.supports) for cell in cells],
            "joint_pair_counts": test.counts, "eligible_labels": 6, "required_labels": 7}


def main():
    start = utc()
    native = Native()
    mode, = sys.argv[1:] or ["both"]
    first_replay = BULK / "closeout_eight.json"
    if mode == "eight":
        result = {"utc_started": start, "utc_finished": None, "joint_control": joint_control(native),
                  "reports": [verify("eight", native)], "first_eight_sha256": pin(RESULTS / "eight.json")}
        result["utc_finished"] = utc()
        first_replay.write_text(json.dumps(result, sort_keys=True))
        print(json.dumps(result), flush=True)
        return
    if mode == "nine":
        result = json.loads(first_replay.read_bytes())
        if result["first_eight_sha256"] != pin(RESULTS / "eight.json"):
            raise ValueError("The independently replayed first-eight receipt changed")
        result["reports"].append(verify("nine", native))
        result["utc_finished"] = utc()
        first_replay.unlink()
    elif mode == "both":
        result = {"utc_started": start, "joint_control": joint_control(native),
                  "reports": [verify(name, native) for name in ("eight", "nine")]}
        result["utc_finished"] = utc()
    else:
        raise ValueError(f"Unknown independent replay mode {mode}")
    save(RESULTS / "independent_replay.json", result)
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
