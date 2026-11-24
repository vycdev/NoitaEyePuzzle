"""Replay the archived copy-arrow inputs and census the committed repairs."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time

import digitmap_1740 as digitmap
import digitmap_1740_run as prior

ROOT = Path(__file__).resolve().parents[1]
GEN = ROOT / "generated/digitarrow_1743"
OUT = Path(os.environ.get("DA1743_OUT", ROOT / "results/digitarrow_1743_20261124"))
DIGITMAP = "results/digitmap_1740_20261124"
SHAREDNAME = "results/sharedname_1741_20261124"
EDITCELLS = "results/editcells_1267_20261110"
TIECORE = "results/tiecore_1310_20261111"
IDPRIOR = "results/idprior_1319_20261111"
BANK = range(83)
ORBIT_MAX = {"G2S": 27, "G3": 25, "mod125": 2}
GAPS = tuple(range(4, 41, 3))


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def read(path):
    return json.loads((ROOT / path).read_bytes())


def pin(path):
    path = ROOT / path
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def write(name, value):
    tmp = GEN / f"{name}.tmp"
    tmp.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    tmp.replace(OUT / f"{name}.json")


def elapsed():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW) - read(OUT / "START.json")["awake_anchor"]


def clock(event, **details):
    awake = elapsed()
    if awake >= read(OUT / "START.json")["awake_limit_seconds"]:
        raise TimeoutError("DIGITARROW1743 reached its measured awake limit")
    row = dict(event=event, utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               awake_seconds=round(awake, 3), **details)
    with (OUT / "CLOCK.jsonl").open("ab") as stream:
        stream.write(canonical(row))
    print(canonical(row).decode().strip(), flush=True)
    return awake


def components(arrows):
    neighbors = [set() for _ in BANK]
    for x, y in arrows:
        neighbors[x].add(y)
        neighbors[y].add(x)
    seen = set()
    groups = []
    for vertex in BANK:
        if vertex in seen:
            continue
        seen.add(vertex)
        group = [vertex]
        for x in group:
            fresh = sorted(neighbors[x] - seen)
            group.extend(fresh)
            seen.update(fresh)
        groups.append(tuple(sorted(group)))
    return sorted(groups, key=lambda x: (-len(x), x))


def largest_union_find(arrows):
    parent = list(BANK)

    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for a, b in arrows:
        parent[root(b)] = root(a)
    return max(Counter(map(root, BANK)).values())


def split_windows(packet, windows, edits):
    """Yield each maximal untouched contiguous run, with its direct arrows."""
    for window in windows:
        i, j, s, t, n = (window[k] for k in "ijstn")
        cuts = [-1, *(k for k in range(n)
                      if (i, s + k) in edits or (j, t + k) in edits), n]
        for lo, hi in zip(cuts, cuts[1:]):
            off = lo + 1
            if off < hi:
                coords = dict(parent_window=window["id"], i=i, j=j, s=s + off,
                              t=t + off, n=hi - off, parent_offset=off)
                yield coords, prior.arrow_sequence(packet, coords)


def hand_checks():
    messages = read(prior.CORPUS)["messages"]
    checks = [
        ("east1", 0, ((0, 0), (0, 1), (1, 0)), "200", 50),
        ("east1", 1, ((1, 2), (1, 1), (0, 2)), "231", 66),
        ("west2", 26, ((2, 0), (2, 1), (3, 0)), "114", 34),
        ("east5", 113, ((9, 14), (9, 13), (8, 14)), "131", 41),
    ]
    for name, index, coords, digits, value in checks:
        message = messages[name]
        assert "".join(str(message["rows"][y][x]) for y, x in coords) == digits
        assert int(digits, 5) == value == message["values"][index]
    return checks


def stage0():
    started = clock("stage0_begin")
    older = read(f"{DIGITMAP}/STAGE0.json")
    shared = read(f"{SHAREDNAME}/STAGE0.json")
    assert [pin(row["path"]) for row in older["input_pins"]] == older["input_pins"]
    assert shared["prior_receipt"] == pin(f"{DIGITMAP}/STAGE0.json")
    assert shared["prior_input_pins"] == older["input_pins"]

    data = prior.window_data()
    group_tables, affine_rows = digitmap.bank_stabilizers()
    receipts = {}
    original_write = prior.write
    prior.write = lambda name, value: receipts.update({name: value})
    try:
        prior.stage0(data, group_tables, affine_rows)
    finally:
        prior.write = original_write
    for name in ("STAGE0", "PROTOCOL"):
        expected = (ROOT / DIGITMAP / f"{name}.json").read_bytes()
        replay = (json.dumps(receipts[name], sort_keys=True, indent=2) + "\n").encode()
        assert replay == expected

    packet, windows, ordered, maps, backbone, _ = data
    assert shared["primary"] == [w["id"] for w in windows]
    assert shared["backbone"] == backbone
    assert shared["arrow_counts"] == list(map(len, maps))
    target = read(f"{SHAREDNAME}/EYE.json")
    contract = read(prior.REPAIRED)["selections"]["S3"]
    edits = set(map(tuple, contract["best_edit_cells"]))
    regenerated = []
    for (coords, seq), pinned in zip(split_windows(packet, windows, edits),
                                     contract["unproven_literal_windows"], strict=True):
        assert coords == {k: pinned[k] for k in coords}
        arrows = sorted(set(seq))
        assert set(arrows) <= set(map(tuple, pinned["partial_map"]))
        regenerated.append(dict(pinned, explicit_arrows=arrows,
                                inherited_closure_arrows=len(pinned["partial_map"])))
    assert len(regenerated) == 26
    assert canonical(regenerated) == canonical(target["repaired_windows"])
    eye_archive = (ROOT / SHAREDNAME / "EYE.json").read_bytes()
    assert b'"repaired_windows":' + canonical(regenerated).strip() in eye_archive

    branches = dict(primary=maps, backbone=[maps[k] for k in backbone],
                    repaired=[r["explicit_arrows"] for r in regenerated])
    branch_components = {name: dict(Counter(map(len, components(
        edge for window in bank for edge in window)))) for name, bank in branches.items()}
    assert json.loads(canonical(branch_components)) == target["components"]
    assert len(ordered) == 18 and len(backbone) == 12

    write("STAGE0", dict(
        replay_1740=["STAGE0.json all bytes", "PROTOCOL.json all bytes"],
        replay_1741=["primary IDs and arrow counts", "backbone IDs", "26 repaired rows all bytes",
                     "three component histograms"], window_counts=[18, 12, 26],
        directions_checked=sum(map(len, packet)) + len(packet), hand_checks=hand_checks(),
        primary_ids=shared["primary"], backbone_ids=backbone,
        input_pins=older["input_pins"] + [
            pin(f"{family}/{file}.json") for family, file in
            [(DIGITMAP, "STAGE0"), (DIGITMAP, "PROTOCOL"), (DIGITMAP, "EYE"),
             (SHAREDNAME, "STAGE0"), (SHAREDNAME, "EYE"), (IDPRIOR, "POWER")]],
        duplicate_check={
            "notes/IDEAS.md and data/research-map.json": "No exact earlier statistics located.",
            "IM4 P1": "Whole-glyph physical maps on five sparse isomorphs.",
            "IM4 P2": "Total Hamming distance on successive glyphs.",
            "step 710": "Immediate pair-action and range constraints.",
            "step 728": "Exact stabilizer and synthetic digit marginals.",
            "step 1103": "Exact design inversion and finite unary census.",
            "step 1563": "Overall glyph frequency and base-5 marginals.",
            "step 1740": "Exact map fits in visible labels.",
            "step 1741": "Exact shared-naming feasibility.",
            "step 1319": "Count of phase returns, independent of visible digits.",
        }))
    clock("stage0_checkpoint", stage_awake_seconds=round(elapsed() - started, 3))


def stage1():
    started = clock("stage1_begin")
    source = read(f"{EDITCELLS}/EYE_S3.json")
    proof = read(f"{EDITCELLS}/PROOF_S3.json")
    crosscheck = read(f"{TIECORE}/EYE_S3.json")
    repairs = sorted(sorted(s) for s in source["optimal_sets"])
    repair_hash = hashlib.sha256(canonical(repairs).rstrip(b"\n")).hexdigest()
    assert len(repairs) == len(set(map(canonical, repairs))) == crosscheck["branches"] == 940
    assert repair_hash == crosscheck["branch_list_canonical_sha256"]
    assert source["lower"] == source["upper"] == source["minimum"] == proof["minimum"] == 2
    assert source["enumeration"] == proof["enumeration"] == "COMPLETE"
    assert proof["blocked_optima"] == 940 and proof["UNSAT_at"] == 1

    packet, windows, _, maps, _, _ = prior.window_data()
    raw = read(f"{DIGITMAP}/EYE.json")
    for group, row in raw["groups"].items():
        for w, witness in row["minimal_rejections"].items():
            arrow_set = tuple(map(tuple, witness))
            assert set(arrow_set) <= set(maps[int(w)])
            assert not digitmap.fits(group, arrow_set)
    assert len(read(f"{DIGITMAP}/STAGE0.json")["window_coverage_a44"]) == len(windows)

    checks = []
    admissible_cells = set(map(tuple, proof["cells"]))
    for repair in repairs:
        if elapsed() - started >= 1200:
            raise TimeoutError("DIGITARROW1743 Stage 1 reached its 20-minute cap")
        edits = set(map(tuple, repair))
        assert len(edits) == 2
        assert edits <= admissible_cells
        runs = list(split_windows(packet, windows, edits))
        intact = [r["parent_window"] for r, _ in runs
                  if r["n"] == windows[r["parent_window"]]["n"]]
        assert intact
        arrows = [edge for _, run in runs for edge in run]
        sizes = list(map(len, components(arrows)))
        assert sizes[0] == largest_union_find(arrows)
        checks.append(dict(edit_cells=repair, component_sizes=sizes,
                           intact_parent_windows=intact, runs=len(runs)))
    largest = Counter(r["component_sizes"][0] for r in checks)
    passes = {g: sum(n for size, n in largest.items() if size <= orbit)
              for g, orbit in ORBIT_MAX.items()}
    write("STAGE1", dict(
        input_pins=[pin(f"{EDITCELLS}/{n}.json") for n in ("EYE_S3", "PROOF_S3")] +
                   [pin(f"{TIECORE}/EYE_S3.json")],
        repairs=checks, previous_branch_list_sha256=repair_hash, largest_component_histogram=dict(largest),
        fits_orbit_bound=passes, group_orbit_max=ORBIT_MAX,
        minimum_intact_windows=min(len(r["intact_parent_windows"]) for r in checks),
        raw_group_exclusion="Each repair retains intact original windows with pinned raw-label "
                            "rejection witnesses for all five groups and inherited affine mod83.",
        method="Cut at the two edited cells, keep direct arrows only, union across explicit runs. "
               "Breadth-first components and union-find agree for all repairs."))
    clock("stage1_checkpoint", stage_awake_seconds=round(elapsed() - started, 3),
          largest_component_histogram=largest, fits_orbit_bound=passes)


def gap_records(packet):
    # Step 1319 collapses duplicate shared-prefix observations by their later endpoint.
    cuts = []
    for body, row in enumerate(packet):
        prefixes = [next((k for k, (a, b) in enumerate(zip(row, other)) if a != b),
                         min(len(row), len(other))) for other in packet[:body]]
        cuts.append(max(prefixes, default=0))
    records = [(body, k, gap) for gap in GAPS for body, row in enumerate(packet)
               for k in range(max(0, cuts[body] - gap), len(row) - gap)
               if row[k] == row[k + gap]]
    old = read(f"{IDPRIOR}/POWER.json")["eye"]
    assert cuts == old["cuts"]
    assert len(records) == old["forbidden_returns"] == 138
    by_gap = Counter(gap for _, _, gap in records)
    assert {str(gap): by_gap[gap] for gap in GAPS} == old["by_gap"]
    return records, cuts
