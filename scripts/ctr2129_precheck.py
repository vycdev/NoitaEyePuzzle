"""Verify the old freezes and replay only archived synthetic practice data."""

from itertools import permutations
import json
from random import Random
import sys

import bv2128_protocol as variant
from ctr2129_protocol import (
    BRIDGE_SEED, LANE1, OUT, ROOT, begin, checkpoint, measure, packet, read,
    run_all, verified, worker_pool, write,
)
from ctr2129_tree import indexed_pairs, tree_from_pairs

PREVIOUS = ROOT / "results/rangecheck_2124_20261130"
BASE = ROOT / "results/eyebank_2125_20261130"
ALT = ROOT / "results/bankvariant_2128_20261130"
LEAVES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def verify_frozen():
    archive = variant.verify_parent()
    # The controller uses local helper sources. Workers import the pinned lane 1 formula.
    sys.path.remove(str(LANE1 / "scripts"))
    alt_pin = read(ALT / "FROZEN.json")["freeze"]
    alt = read(verified(alt_pin))
    variant.check_freeze()
    assert variant.RANGES["V1"] == ((4, 7), (17, 24))
    for book in alt["books"].values():
        verified(book["file"])
    for spec in alt["forms"].values():
        verified(spec, LANE1)
    return archive, [read(BASE / "FROZEN.json")["freeze"], alt_pin]


def geometry():
    prior = read(PREVIOUS / "SAMPLER.json")
    order = read(verified(prior["archive_order"], LANE1))
    spec = order["geometry"]
    geom = read(verified(spec, LANE1))
    relations = {(i, j): d for i, j, d in geom["opening_pairs"]}
    assert len(relations) == 36 and set(relations.values()) == {2, 5, 9, 20, 24}
    symmetric = {(i, j): relations[min(i, j), max(i, j)]
                 for i, j in permutations(range(9), 2)}
    tree = tree_from_pairs(range(9), symmetric)
    assert indexed_pairs(tree)[1] == relations

    def display(node):
        if isinstance(node, int):
            return LEAVES[node]
        depth, children = node
        return dict(shared_tokens=depth, children=[display(child) for child in children])

    receipt = dict(geometry_pin=spec, tree=tree, labelled_tree=display(tree),
                   published_order=LEAVES, opening_pairs=geom["opening_pairs"],
                   lengths=geom["lengths"], convention="first glyph stripped; exact LCP in tokens")
    write(OUT / "TREE.json", receipt)
    return receipt


def journal(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream]


def practice(directory, sheet):
    return read(verified(read(directory / "PLANTS.json")[sheet]["material"]))


def replay(archive, stop):
    sampler = read(PREVIOUS / "SAMPLER.json")
    patterns = {r["bank_index"]: r["pattern"] for r in sampler["ordered_sample"]}
    sheets = read(PREVIOUS / "PILOT_SHEETS.json")["sheets"]
    old = [r for r in journal(PREVIOUS / "PILOT_CALLS.jsonl") if r["crib_id"] != "true"]
    base_rows = Random(f"{BRIDGE_SEED}/base-replay").sample(old, 32)
    calls = [(
        dict(i=i, sheet=r["sheet"], bank_index=r["crib_id"]),
        packet(sheets[r["sheet"]]["ciphertext"], patterns[r["crib_id"]]),
    ) for i, r in enumerate(base_rows)]
    with worker_pool(archive, "stage0-base", variant=False) as workers:
        base = run_all(workers, calls, stop)

    # V1 archived comparisons come from the exact-bank synthetic controls.
    alt_rows = [r for r in journal(ALT / "STAGE1_CALLS.jsonl") if r["variant"] == "V1"]
    selected = Random(f"{BRIDGE_SEED}/V1-replay").sample(
        [r for r in alt_rows if r["kind"] == "wrong"], 32)
    array_pin = sampler["archive_arrays"]
    crib_bank = read(verified(array_pin, LANE1))
    alt_sheets = {sheet: practice(ALT, sheet) for sheet in ("V1-low", "V1-high")}
    calls = []
    for i, r in enumerate(selected):
        glyphs = alt_sheets[r["sheet"]]["ciphertext"]
        crib = crib_bank[r["bank_index"]]["pattern"]
        calls.append((dict(i=i, sheet=r["sheet"], bank_index=r["bank_index"]),
                      packet(glyphs, crib, "V1")))
    with worker_pool(archive, "stage0-V1") as workers:
        alt = run_all(workers, calls, stop)
    replay_rows = []
    for name, actual, wanted, fields in (
        ("base", base, base_rows, ("status", "proof_horizon", "crib_closure")),
        ("V1", alt, selected, ("status", "reason", "ranges")),
    ):
        for row in actual:
            expected = {field: wanted[row["i"]].get(field) for field in fields}
            assert all(row.get(field) == expected[field] for field in fields), (row, expected)
            replay_rows.append(dict(row, archived=expected, variant=name))
    return replay_rows, crib_bank, alt_sheets


def bridge(archive, crib_bank, alt_sheets, stop):
    rng = Random(f"{BRIDGE_SEED}/relabel")
    indexes = rng.sample(range(len(crib_bank)), 19)
    trials = []
    jobs = []
    sheets = (
        ("base", practice(BASE, "EN"), "pattern"),
        ("V1", alt_sheets["V1-high"], "exact_clock_zero_crib"),
    )
    for variant_name, sheet, truth_field in sheets:
        candidates = [("truth", sheet[truth_field])]
        candidates += [(crib_bank[i]["id"], crib_bank[i]["pattern"]) for i in indexes]
        for name, crib in candidates:
            substitution = rng.sample(range(26), 26) + [26]
            renamed = [[substitution[token] for token in row] for row in crib]
            pair = len(trials)
            trials.append(dict(sheet=variant_name, crib=name, substitution=substitution))
            for version, test in (("original", crib), ("relabeled", renamed)):
                jobs.append((dict(pair=pair, version=version),
                             packet(sheet["ciphertext"], test, variant_name)))
    with worker_pool(archive, "stage0-bridge", bridge=True) as workers:
        results = run_all(workers, jobs, stop)
    for row in results:
        trials[row["pair"]][row["version"]] = {
            k: v for k, v in row.items() if k not in {"pair", "version", "cpu_s", "awake_s"}
        }
    for row in trials:
        row["matches"] = row["original"]["status"] == row["relabeled"]["status"]
    return trials, sum(row["cpu_s"] for row in results)


def stage0():
    stop = begin("STAGE0")
    started = measure()
    archive, pins = verify_frozen()
    geom = geometry()
    rows, cribs, sheets = replay(archive, stop)
    trials, bridge_cpu = bridge(archive, cribs, sheets, stop)
    write(OUT / "REPLAY.json", rows)
    write(OUT / "RELABEL.json", trials)
    successes = sum(r["matches"] for r in trials)
    checkpoint("STAGE0", status="PASS", freeze_pins=pins, archived_formula_hashes=len(archive["source"]),
               replays=len(rows), replay_matches=len(rows), relabel_pairs=len(trials),
               relabel_matches=successes,
               deduplication="joint-pattern" if successes == len(trials) else "literal",
               worker_cpu_s=bridge_cpu + sum(r["cpu_s"] for r in rows),
               controller_cpu_s=measure()-started, tree=geom["labelled_tree"],
               ledger_overlap=[
                   "1875 exact opening tree census on whole editorial units and copy-window/tie screen",
                   "1000/1002 exact line/chapter starts, different depths/consumers",
                   "2089/2125/2128 old recorded form-template bank",
               ], new_contract="30-token sentence/line/paragraph starts, new multilingual books "
                               "and a different frozen range check from the 1875 test")
    return archive


if __name__ == "__main__":
    from ctr2129_protocol import environment

    environment()
    try:
        stage0()
    except Exception as exc:
        checkpoint("STAGE0", status="ERROR", error=repr(exc))
        raise
