"""Run the synthetic L1249 practice comparison within awake and CPU limits."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
import resource
from subprocess import run
from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/classq_1882_20261126"
WORK = OUT / "generated"
BRIDGE = WORK / "cq1882_deadline.dylib"
BRIDGE_SOURCE = ROOT / "scripts/cq1882_deadline.cpp"
ARCHIVE = ROOT / "results/menul_1870_20261126"
RECALL = ROOT / "results/recall_1879_20261126"
READER_FREEZE = ROOT / "results/w4repair_1784_20261125/FREEZE.json"
FLOOR_PROTOCOL = ROOT / "results/sealw4na2_1791_20261125/FLOOR_PROTOCOL.json"
DECKS = ("en0", "en1", "fi0")
ORDER = (*DECKS, "shuffle")
START = "2026-11-26T23:53:06+00:00"
AWAKE_LIMIT = 10800
TOTAL_CPU = 10000
PILOT_CAP = 900
LADDER_CAP = 1500
LEVELS = (840, 720, 600)
VERSION = "cq1882-v1"


def setup():
    OUT.mkdir(exist_ok=True)
    environment(WORK / "cq1882_tmp")
    if not (OUT / "cq1882_start.json").exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START)).total_seconds()
        write(OUT / "cq1882_start.json", dict(
            utc=START, start_awake=awake() - elapsed, awake_limit=AWAKE_LIMIT, workers=2,
            clock="CLOCK_UPTIME_RAW anchored to the initial UTC disk check"))
    return read(OUT / "cq1882_start.json")["start_awake"] + AWAKE_LIMIT


def checkpoint(label, **fields):
    end = read(OUT / "cq1882_start.json")["start_awake"] + AWAKE_LIMIT
    result = dict(utc=utc(), awake_seconds=round(awake() - (end - AWAKE_LIMIT), 3),
                  remaining_awake_seconds=round(end - awake(), 3), **fields)
    write(OUT / f"cq1882_{label}.json", result)
    print(label, fields.get("status"), result["awake_seconds"], flush=True)
    return result


def begin(label):
    end = setup()
    if awake() >= end - 180:
        raise TimeoutError(f"Awake closeout reserve before {label}")
    checkpoint(label + "_start", status="RUNNING", free_bytes=free_disk())
    return end - 180


def load(spec):
    return read(ROOT / verify(spec)["path"])


def source_cases():
    prior = read(RECALL / "rc1879_stage0.json")
    assert prior["status"] == "PASS"
    spec = next(item for item in prior["historical"]
                if item["path"] == str((ARCHIVE / "PILOT_INPUTS_600.json").relative_to(ROOT)))
    intake = load(spec)
    assert set(intake["cases"]) == set(ORDER)
    return intake


def stage0():
    start = process_time()
    begin("stage0")
    ledger, research = (ROOT / name for name in ("notes/IDEAS.md", "data/research-map.json"))
    pattern = re.compile(r"class[ -]space|observation[ -]restricted|"
                         r"proposal[ -]free.{0,40}L1249|L1249.{0,40}proposal[ -]free", re.I)
    ledger_hits = [line for line in ledger.read_text().splitlines() if pattern.search(line)]
    map_hits = [node["id"] for node in read(research)["nodes"] if pattern.search(
        " ".join(node[field] for field in ("title", "rule", "observed", "description")))]
    if ledger_hits or map_hits:
        return checkpoint("stage0", status="OVERLAP_REVIEW", ledger_hits=ledger_hits, map_hits=map_hits)
    from rc1879_moves import key_grade

    intake = source_cases()
    for tag in ORDER:
        load(intake["cases"][tag]["packet"])
        if tag in DECKS:
            load(intake["cases"][tag]["answer"])
    en0 = intake["cases"]["en0"]
    key = load(en0["answer"])
    grade = key_grade(load(en0["packet"]), key, key)
    assert grade["status"] == "exact key"
    assert grade["replay"] == read(RECALL / "rc1879_stage0.json")["round_trip"]
    return checkpoint("stage0", status="PASS", free_bytes=free_disk(), cases={
        tag: {name: spec for name, spec in intake["cases"][tag].items() if name in ("packet", "answer")}
        for tag in ORDER}, rounds=grade["replay"], cpu_seconds=process_time() - start,
        ledger=pin(ledger), research_map=pin(research), exact_duplicate=False,
        prior_scope="1878 tested fixed row substitutions; 1858 free W4 moves; "
                    "323 absent-card quotient on another model; 1405 L1249 with names and some moves supplied")



def stage1():
    end = begin("stage1")
    start = process_time()
    assert read(OUT / "cq1882_stage0.json")["status"] == "PASS"
    argv = ["clang++", "-std=c++17", "-O2", "-dynamiclib", str(BRIDGE_SOURCE), "-o", str(BRIDGE)]
    run(argv, check=True, timeout=90)
    from cq1882_checks import archived_controls, census

    toys, plants, canonical = census(BRIDGE, end)
    alternatives = archived_controls(RECALL, source_cases(), load)
    prior = read(OUT / "cq1882_stage1.json")
    return checkpoint("stage1", status="PASS", provisional_stage1_cpu_seconds=prior["cpu_seconds"] if prior else 0, toys=toys, plants=plants, canonical=canonical, alternatives=alternatives,
                      deadline_bridge=pin(BRIDGE), deadline_source=pin(BRIDGE_SOURCE),
                      cpu_seconds=process_time() - start)


def supply():
    from fm1577_common import LENGTHS

    intake = source_cases()
    old = load(intake["cases"]["en0"]["packet"])
    cuts = {1027: list(LENGTHS), 840: read(READER_FREEZE)["cuts"], 720: read(FLOOR_PROTOCOL)["cuts"],
            600: [sum(x is not None for x in body) for body in old["crib"]]}
    assert all(sum(cut) == level for level, cut in cuts.items())
    return {str(level): cut for level, cut in cuts.items()}


def protocol():
    begin("protocol")
    assert read(OUT / "cq1882_stage1.json")["status"] == "PASS"
    import pysat

    paths = ["cq1882_deadline.cpp", "cq1882_solver.py", "cq1882_checks.py", "cq1882_run.py",
             "sc1409_sat.py", "sc1409_replay_sat.py", "fs1808_paths.py", "wt1694_solver.py",
             "fm1577_common.py", "rc1879_moves.py", "if1878_floor.py", "lw1780_layout.py",
             "ml1870_data.py", "nj1606_common.py", "ft1578_runtime.py"]
    return checkpoint("protocol", status="FROZEN", version=VERSION,
                      engine={"pysat": pysat.__version__, "backend": "CaDiCaL 3.0.0", "seed": 1409},
                      code=[pin(ROOT / "scripts" / name) for name in paths],
                      stage0=pin(OUT / "cq1882_stage0.json"), stage1=pin(OUT / "cq1882_stage1.json"),
                      allocations=supply(), cut_sources=[pin(READER_FREEZE), pin(FLOOR_PROTOCOL)],
                      pilot={"decks": ["fi0", "en0"], "arms_in_order_per_deck": ["direct", "class"],
                             "supplied": 1027, "cpu_per_case": PILOT_CAP,
                             "advance": "Both class cases must return an exact or same reset-and-text key."},
                      ladder={"order": list(LEVELS), "decks": list(ORDER), "cpu_per_case": LADDER_CAP,
                              "advance": "At least two planted decks must return an exact or same "
                                         "reset-and-text key with nine-message replay.",
                              "bar": "At least two qualifying decks at 720 or 600. A shuffle key "
                                     "fails the comparison and a capped shuffle is unresolved.",
                              "shuffle": "Use the exact archived 600 shuffle, or apply the same "
                                         "1870 law and seed while preserving the longer supplied prefix."},
                      cap={"awake": AWAKE_LIMIT, "cpu": TOTAL_CPU, "workers": 2},
                      canonical="Fresh fixed-order SAT query for each returned reset and full text; "
                                "complete its observed rows with fewest extra sites, then smallest row.")


def frozen():
    record = read(OUT / "cq1882_protocol.json")
    assert record["status"] == "FROZEN"
    for spec in record["code"] + record["cut_sources"] + [record["stage0"], record["stage1"]]:
        verify(spec)
    return record


def case_input(tag, level, cuts):
    from nj1606_common import mask

    intake = source_cases()
    record = intake["cases"][tag]
    archived = load(record["packet"])
    planted = load(record["answer"]) if record["answer"] else None
    if level == 600:
        packet = archived
    elif tag == "shuffle":
        source = intake["cases"]["en0"]
        parent = load(source["packet"])
        text = load(source["answer"])["plaintext"]
        parent = mask(dict(parent, crib=text), cuts)
        # The exact 1870 shuffle law protects the new allocated known prefix.
        # Only the packet copy is shuffled and no new archived file is created.
        packet = matched_shuffle(parent, cuts, intake["seeds"]["shuffle"])
    else:
        packet = mask(dict(archived, crib=planted["plaintext"]), cuts)
    assert [sum(x is not None for x in row) for row in packet["crib"]] == cuts
    return packet, planted


def matched_shuffle(parent, cuts, master):
    from collections import Counter

    from cz1759_model import prefix_lengths
    from ml1870_data import FRAME, seed
    from nj1606_common import shuffle

    frame = read(FRAME)["framing"]
    protected = {(m, t + k) for a, i, b, j, width in frame["planted_windows"]
                 for m, t in ((a, i), (b, j)) for k in range(width)}
    protected.update((m, t) for a, b, depth in frame["opening_pairs"]
                     for m in (a, b) for t in range(depth + 1))
    packet, _ = shuffle(parent, cuts, protected, seed(master, "shuffle"))
    for before, after, cut in zip(parent["ciphertext"], packet["ciphertext"], cuts, strict=True):
        assert before[:cut] == after[:cut] and Counter(before) == Counter(after) and before != after
        assert all(a != b for a, b in zip(after, after[1:]))
    assert all(parent["ciphertext"][m][t] == packet["ciphertext"][m][t] for m, t in protected)
    assert prefix_lengths(packet["ciphertext"]) == list(map(tuple, frame["opening_pairs"]))
    return packet


def digest(value):
    return sha256(json.dumps(value, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def run_case(tag, level, arm, record, wall_end, cap):
    from cq1882_solver import canonical, identity, search
    from rc1879_moves import key_grade

    label = f"{level}_{tag}_{arm}"
    existing = read(OUT / f"cq1882_{label}.json")
    if existing is not None:
        return existing
    start = process_time()
    checkpoint(label + "_start", status="RUNNING", deck=tag, supplied=level, arm=arm)
    free_disk()
    packet, planted = case_input(tag, level, record["allocations"][str(level)])
    deadline = start + cap
    status, key, search_stats = search(packet, arm == "class", deadline, wall_end, BRIDGE)
    details = dict(search=search_stats, qualifying=False, key=None)
    if key is not None:
        if arm == "class":
            status, canonical_key, canonical_stats = canonical(packet, key, deadline, wall_end, BRIDGE)
            details["canonical"] = canonical_stats
            if canonical_key is None:
                status = "capped during canonical selection"
            else:
                assert identity(canonical_key) == identity(key)
                key = canonical_key
        grade = key_grade(packet, planted, key)
        assert grade["status"] != "wrong key" or grade.get("replay", {}).get("forward")
        same_class = planted is not None and identity(key) == identity(planted)
        details.update(grade=grade, same_reset_and_text=same_class, key=dict(
            q=key["q"], changed_arcs=[[[i, j] for i, j in enumerate(row) if i != j] for row in key["T"]],
            plaintext_sha256=digest(key["plaintext"]), key_sha256=digest(key)))
        if status == "key found":
            status = "exact key" if key == planted else ("equivalent key" if same_class else "other legal key")
            details["qualifying"] = same_class
    return checkpoint(label, status=status, deck=tag, supplied=level, arm=arm, cpu_cap=cap,
                      cpu_seconds=process_time() - start, peak_rss_bytes=resource.getrusage(
                          resource.RUSAGE_SELF).ru_maxrss, packet_sha256=digest(packet), **details)


def pilot(tag):
    end = begin(f"stage2_{tag}")
    record = frozen()
    for arm in record["pilot"]["arms_in_order_per_deck"]:
        run_case(tag, 1027, arm, record, end, PILOT_CAP)


def cases_at(level, tags, arms):
    return [row for tag in tags for arm in arms
            if (row := read(OUT / f"cq1882_{level}_{tag}_{arm}.json")) is not None]


def stage2():
    rows = cases_at(1027, ("fi0", "en0"), ("direct", "class"))
    assert len(rows) == 4, "Use both pilot runs before closing Stage 2"
    good = sum(row["qualifying"] for row in rows if row["arm"] == "class")
    return checkpoint("stage2", status="PASS" if good == 2 else "PILOT_STOP", qualifying=good,
                      cpu_seconds=sum(row["cpu_seconds"] for row in rows),
                      cases=[pin(OUT / f"cq1882_1027_{row['deck']}_{row['arm']}.json") for row in rows])


def ladder():
    from se1731_panel import confirm_pushed

    assert read(OUT / "cq1882_stage2.json")["status"] == "PASS"
    record = frozen()
    freeze = confirm_pushed(OUT / "cq1882_protocol.json")
    assert all(confirm_pushed(ROOT / spec["path"]) for spec in record["code"]
               if spec["path"].startswith("scripts/cq1882_"))
    base = sum(read(OUT / f"cq1882_{stage}.json")["cpu_seconds"] for stage in ("stage0", "stage1", "stage2"))
    levels = []
    for level in LEVELS:
        end = begin(f"stage3_{level}")
        rows = []
        for tag in ORDER:
            spent = base + sum(rung["cpu_seconds"] for rung in levels) + sum(row["cpu_seconds"] for row in rows)
            cap = min(LADDER_CAP, TOTAL_CPU - spent)
            if cap <= 0 or awake() >= end:
                break
            rows.append(run_case(tag, level, "class", record, end, cap))
        complete = len(rows) == len(ORDER)
        good = sum(row["qualifying"] for row in rows)
        shuffle = next((row["status"] for row in rows if row["deck"] == "shuffle"), "not run")
        levels.append(checkpoint(f"stage3_{level}", status="COMPLETE" if complete else "TOTAL_LIMIT",
                                 cases={row["deck"]: row["status"] for row in rows}, qualifying=good,
                                 cpu_seconds=sum(row["cpu_seconds"] for row in rows), shuffle=shuffle))
        if not complete or good < 2 or shuffle not in ("proved keyless", "capped"):
            break
    bar = any(item["qualifying"] >= 2 and item["shuffle"] in ("proved keyless", "capped")
              for item in levels[1:])
    return checkpoint("stage3", status="BAR_MET" if bar else "BAR_NOT_MET",
                      freeze_commit=freeze, levels=levels, cpu_seconds=sum(row["cpu_seconds"] for row in levels))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["stage0", "stage1", "protocol", "pilot", "stage2", "ladder"])
    parser.add_argument("deck", choices=["fi0", "en0"], nargs="?")
    args = parser.parse_args()
    if args.action == "pilot":
        if not args.deck:
            parser.error("pilot requires a deck")
        pilot(args.deck)
    else:
        globals()[args.action]()


if __name__ == "__main__":
    main()
