"""Run the bounded Finnish suspect-row release pilot and archived diagnostics."""

from contextlib import contextmanager
from hashlib import sha256
from itertools import permutations
import json
from math import comb
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from stat import S_IMODE, S_IRUSR
import sys
from time import process_time, sleep

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, pin, read, task_info, utc, verify, write
from fp1885_intake import CASES, ORDER, OUT as PRIOR, WORK as ARCHIVE
from ml1870_run import READER_REVISION
from rc1879_moves import key_grade, row_grades
from rf1892_rank import rank
from rf1892_reader import candidate_count, worker
from se1731_panel import confirm_pushed
from wr1784_repair import fits, masks_for, menus

OUT = ROOT / "results/rowfree_1892_20261127"
WORK = OUT / "generated"
ASSETS = ARCHIVE / "assets"
VAULT = ARCHIVE / "evaluator/fp1885_vault.json"
LIMIT, TOTAL_CPU, READER_CPU, RESERVE = 10800, 9000, 1500, 180
PILOT_SEED = 1892
GOOD = {"exact key", "equivalence-class key"}
PREVIOUS = ("ROWREPAIR_20261126", "W4REPAIR_20261125", "JOINTREPAIR_20261125",
            "RELEASE720_20261126", "JOINTREL_20261126", "JOINTLONG_20261127")


def path(label):
    return OUT / f"rf1892_{label}.json"


def archive(label):
    return PRIOR / f"fp1885_{label}.json"


def load(spec):
    return read(ROOT / verify(spec)["path"])


def cpu_now():
    child = getrusage(RUSAGE_CHILDREN)
    return process_time() + child.ru_utime + child.ru_stime


def remaining():
    return read(path("start"))["start_awake"] + LIMIT - awake()


def checkpoint(label, **fields):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(LIMIT - left, 3), remaining_awake_seconds=round(left, 3),
               **fields)
    write(path(label), row)
    print(label, fields.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(label):
    if remaining() <= RESERVE:
        raise TimeoutError("Reached the three-hour closeout reserve")
    checkpoint(label + "_start", status="RUNNING", free_bytes=free_disk())


def locked():
    assert S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.R_OK)


def packet(tag):
    spec = read(archive("seal"))["packets"][tag]
    return ROOT / verify(spec)["path"]


def decision(tag):
    return read(archive(f"decision_{tag}"))


def proposals(tag):
    report = decision(tag)
    starts_tag = "S1" if tag == "shuffle" else tag
    batch = {"S2": "S1", "S4": "S3"}.get(starts_tag, starts_tag)
    manifests = read(ARCHIVE / "solve" / f"fp1885_starts_{batch}.json")
    by_start = manifests[f"fp1885_{starts_tag}"]
    ordered = list(by_start.values())
    winner = min(ordered, key=lambda item: (-item["hits"], item["loss"], item["index"]))
    assert winner == report["selected"] and len(ordered) == len(report["ranked_lists"]) == 19
    assert {row["proposal"]["path"] for row in ordered} == {row["path"] for row in report["ranked_lists"]}
    return report, ordered


def intake():
    begin("stage0")
    started = cpu_now()
    locked()
    pushed = {tag: confirm_pushed(archive(f"decision_{tag}")) for tag in ORDER}
    seal = read(archive("seal"))
    assert all(packet(tag) == ROOT / seal["packets"][tag]["path"] for tag in ORDER)
    protocol = read(archive("protocol"))
    dependencies = protocol["dependencies"]
    specs = {spec["path"]: spec for spec in protocol["code"] + protocol["copied_assets"] + seal["copied_assets"]
             + dependencies["code"] + dependencies["evidence"] + [dependencies["framing"], dependencies["baseline"]]}
    specs = {k: verify(spec) for k, spec in specs.items()}
    assert protocol["reader"] == READER_REVISION
    key = decision("S4")["witness"]
    replay = key_grade(read(packet("S4")), None, load(key))["replay"]
    assert all(replay[k] for k in ("forward", "decoded", "reverse")) and replay["messages"] == 9
    checkpoint("stage0", status="PASS", packets=seal["packets"], s4_known_key=key, s4_round_trip=replay,
               pushed_1885_decisions=pushed, verified_reader_and_proposal_pins=len(specs),
               reader=READER_REVISION, prior_notes=[pin(ROOT / f"notes/{name}.md") for name in PREVIOUS],
               nearest="1798 and 1819 worked on W4; 1784 used W4 small release sets; 1787 changed reader "
               "sites. 1880/1889 held the other winners during a separate L1249 pair/triple enumeration. "
               "None frees all ciphertext-selected suspects together inside the exact L1249 reader.",
               ledger=pin(ROOT / "notes/IDEAS.md"), research_map=pin(ROOT / "data/research-map.json"),
               per_row_answers_opened=False, cpu_seconds=round(cpu_now() - started, 6))


def freeze():
    begin("freeze")
    started = cpu_now()
    locked()
    assert read(path("stage0"))["status"] == "PASS"
    ranking = {}
    input_pins = {}
    for tag in CASES:
        report, starts = proposals(tag)
        inputs = [dict(hits=start["hits"], loss=start["loss"], index=start["index"],
                       rows=load(start["proposal"])["T"]) for start in starts]
        raw = load(report["solver"])
        fallback = load(report["fallback"]) if report["fallback"] else {}
        ranking[tag] = rank(read(packet(tag)), inputs, raw["ranking"], fallback.get("events", []))
        assert sorted(row["row"] for row in ranking[tag]) == list(range(27))
        input_pins[tag] = dict(decision=pin(archive(f"decision_{tag}")), proposals=report["ranked_lists"],
                               solver=report["solver"], fallback=report["fallback"])
    verify(read(archive("seal"))["packets"]["shuffle"])
    checkpoint("rankings", status="FROZEN_WITH_VAULT_LOCKED", rankings=ranking)
    checkpoint("protocol", status="FROZEN_BEFORE_ANY_VAULT_ACCESS", stage0=pin(path("stage0")),
               code=[pin(ROOT / f"scripts/rf1892_{part}.py") for part in ("reader", "rank", "run")],
               ranking_inputs=input_pins, rankings=pin(path("rankings")),
               rule="Rank the other 18 starts by descending prefix hits, ascending loss and index. "
               "Weight each by reciprocal rank among all starts (winner excluded from disagreement). "
               "Greedily prefer more root-conflicting cells, then larger sum of twice weighted winner "
               "disagreement and inverse-size weights of still-unhit archived route cores. Break ties "
               "by fewer supplied occurrences then row number. Fixed rows follow every mutable row.",
               pilot=dict(case="S4", seed=PILOT_SEED, k=[4, 6], sampling="one uniform nested sample from "
                          "mutable rows, regardless of use counts; stage closes if k=4 fails",
                          damage="remove planted rows from all rankings on selected indices; replace a "
                          "matching winner with the next archived choice before freeing it"),
               release=dict(reader=READER_REVISION, family="1870 L1249 on 83 cards", sites=27, known_letters=600,
                            menu="implicit complete L1249 domain intersected with sound supplied-prefix "
                            "masks; keep the union of the 19 archived lists for each other row",
                            winner_awake_seconds=45, cpu_per_reader=READER_CPU, workers=1,
                            success="at least 98% correct out of 1,027 with a legal exact nine-message replay"),
               gate="Find each capped deck's smallest top k covering every replay-wrong winner row, "
               "up to the largest qualifying pilot. Use the maximum of those minima as the common "
               "k for every qualifying deck, S1 and the shuffle. Use the S1 ranking on its shuffle. "
               "Follow up a cap only with the true rows added to the old lists.",
               cpu_seconds=round(cpu_now() - started, 6))


@contextmanager
def answers():
    """Read the committed archive only following both publication checks."""
    confirm_pushed(path("protocol"))
    confirm_pushed(path("rankings"))
    amendment = read(path("runner_correction"))
    if amendment:
        confirm_pushed(path("runner_correction"))
        assert amendment["original_protocol"] == pin(path("protocol"))
    for spec in read(path("protocol"))["code"]:
        replacement = amendment["runner"] if amendment and spec["path"] == amendment["runner"]["path"] else spec
        verify(replacement)
    lift = read(archive("lift"))
    for tag, revision in lift["decisions"].items():
        assert confirm_pushed(archive(f"decision_{tag}")) == revision
    locked()
    seal = read(archive("seal"))
    assert lift["vault"] == seal["vault"]
    spec = seal["vault"]
    VAULT.chmod(S_IRUSR)
    try:
        descriptor = VAULT.open("rb")
    finally:
        VAULT.chmod(0)
    with descriptor:
        raw = descriptor.read()
    assert len(raw) == spec["bytes"] and sha256(raw).hexdigest() == spec["sha256"]
    locked()
    yield json.loads(raw)
    locked()


def count_checks():
    from ml1870_arm import shape

    rng = Random(PILOT_SEED)
    n = 7
    legal = [row for row in permutations(range(n)) if shape(row)]
    for _ in range(128):
        masks = [rng.randrange(1, 1 << n) for _ in range(n)]
        assert candidate_count(masks) == sum(fits(row, masks, n) for row in legal)
    n = 83
    assert candidate_count([(1 << n) - 1] * n) == 1 + 2 * comb(n, 3) + 3 * comb(n, 4)
    return 129


def reader(tag, label, released, *, pilot_truth=None, oracle_truth=None):
    from sh1723_run import Worker
    import sh1723_run
    import wr1784_repair
    from wr1784_run import make_first
    from unittest.mock import patch

    started = cpu_now()
    config = read(path("protocol"))["release"]
    previous = sum(read(p)["cpu_seconds"] for p in OUT.glob("rf1892_trial_*.json"))
    # Retain headroom for parent-side grading, Git and ledger checks.
    if previous + READER_CPU + 45 > TOTAL_CPU:
        return checkpoint(f"skip_{label}", status="TOTAL_CPU_LIMIT", case=tag, spent_trial_cpu_seconds=previous)
    if remaining() <= RESERVE:
        return checkpoint(f"skip_{label}", status="AWAKE_LIMIT", case=tag)
    free_disk()
    report = decision(tag)
    packet_path = packet(tag)
    prepared = read(ARCHIVE / "inputs" / f"fp1885_{tag}.prepared.json")
    domain_path = ROOT / verify(prepared["domains"])["path"]
    first_path = WORK / f"{label}.first.json"
    menu_paths = [ROOT / verify(spec)["path"] for spec in report["ranked_lists"]]
    make_first(load(report["selected"]["proposal"]), ROOT / verify(report["selected"]["soft"])["path"], first_path)
    first = read(first_path)
    damage = None
    if pilot_truth is not None:
        pool = menus(menu_paths, first)
        damage = {}
        for x in released:
            true = tuple(pilot_truth["T"][x])
            damage[x] = dict(archived_exact_move_removed=true in pool[x],
                             winner_changed=tuple(first["guess"]["T"][x]) == true)
            pool[x] = tuple(row for row in pool[x] if row != true)
            if damage[x]["winner_changed"]:
                assert pool[x], "No archived replacement for a pilot row"
                first["guess"]["T"][x] = pool[x][0]
        first["rankings"] = pool
        menu_paths = []
        write(first_path, first)
    if oracle_truth is not None:
        pool = menus(menu_paths, first)
        for x in released:
            true = tuple(oracle_truth["T"][x])
            pool[x] = (pool[x][0], true, *(row for row in pool[x][1:] if row != true))
        first["rankings"] = pool
        menu_paths = []
        write(first_path, first)
    source = WORK / f"{label}.input.json"
    write(source, dict(menus=list(map(str, menu_paths)), released=released, reader_cpu=READER_CPU,
                       winner_awake_seconds=config["winner_awake_seconds"]))
    output = WORK / f"{label}.reader.json"
    horizon = min(awake() + 2 * READER_CPU, awake() + remaining() - RESERVE)
    mode = "oracle" if oracle_truth is not None else "release"
    # The guard backs up the live CPU watchdog and enforces the 1885 footprint.
    guard = ASSETS / "sh1723_footprint"
    launch = list(map(str, (guard, 5 * GIB, READER_CPU, sys.executable, "-B", Path(__file__).resolve(),
                           "worker", 5 * GIB, mode, ASSETS, WORK, packet_path, domain_path, first_path,
                           source, output, horizon, os.getpid())))
    checkpoint(f"launch_{label}", status="RUNNING", case=tag, released=released, mode=mode,
               domain=prepared["domains"], manifest=pin(source), first=pin(first_path), damage=damage)
    with patch.multiple(sh1723_run, SOLVER=WORK, command=lambda *_: launch):
        job = Worker(label, mode, READER_CPU, ())
        try:
            while True:
                live_cpu = task_info(job.child.pid)[1]
                at_cpu = live_cpu is not None and live_cpu >= READER_CPU - 0.5
                timing = job.poll(stop=at_cpu or awake() >= horizon)
                if timing is not None:
                    if at_cpu and timing["status"] == "SESSION_LIMIT":
                        timing.update(status="CPU_CAP", sampled_cpu_at_stop=round(live_cpu, 6))
                    break
                sleep(.2 if live_cpu is not None and live_cpu >= READER_CPU - 3 else .5)
        finally:
            if job.child.returncode is None:
                job.poll(True)
    raw = read(output) or {}
    fallback = read(output.with_suffix(".fallback.json")) or {}
    key = raw.get("key") or fallback.get("key")
    assert timing["status"] != "ERROR", (timing, (ROOT / timing["log"]["path"]).read_text())
    grade = key_grade(read(packet_path), pilot_truth or oracle_truth, key) if key else None
    returned = pin(output) if raw.get("key") else (pin(output.with_suffix(".fallback.json")) if key else None)
    return checkpoint(f"trial_{label}", status=grade["status"] if grade else
                      (timing["status"] if timing["status"] != "FINISHED" else raw.get("status")),
                      case=tag, mode=mode, released=released, key_found=key is not None, witness=returned,
                      grade=grade, reader_cpu_seconds=timing["cpu_seconds"], timing=timing,
                      cpu_seconds=round(cpu_now() - started, 6),
                      trace={k: raw[k] for k in ("phase", "cpu_seconds", "events", "formula", "replay",
                                                 "root_candidate_counts", "narrowed_candidate_counts",
                                                 "retained_list_sizes", "status") if k in raw})


def pilot():
    begin("stage1")
    started = cpu_now()
    checks = count_checks()
    with answers() as keyring:
        truth = keyring["S4"]["answer"]
        pkt = read(packet("S4"))
        assert key_grade(pkt, truth, truth)["status"] == "exact key"
        mutable = sorted(set(range(pkt["a"])) - {x for x, _ in pkt["moves"]})
        sampled = Random(PILOT_SEED).sample(mutable, 6)
        results = {}
        for k in (4, 6):
            label = f"pilot{k}"
            row = read(path(f"trial_{label}")) or reader("S4", label, sorted(sampled[:k]), pilot_truth=truth)
            results[k] = dict(status=row["status"], cpu_seconds=row.get("reader_cpu_seconds"))
            if k == 4 and row["status"] not in GOOD:
                break
    largest = max((k for k, row in results.items() if row["status"] in GOOD), default=0)
    checkpoint("stage1", status="PASS" if largest >= 4 else "STOP",  candidate_count_checks=checks,
               seed=PILOT_SEED, sample=sampled, trials=results, largest_readable_k=largest,
               vault_relocked=True, cpu_seconds=round(cpu_now() - started, 6))


def grade_ranking():
    begin("stage2")
    started = cpu_now()
    largest = read(path("stage1"))["largest_readable_k"]
    assert largest >= 4
    ranks = read(path("rankings"))["rankings"]
    reports, gates = {}, {}
    with answers() as keys:
        for tag in CASES:
            pkt = read(packet(tag))
            truth = (load(read(archive("seal"))["pilot"]) if tag == "P" else keys[tag])["answer"]
            selected = load(decision(tag)["selected"]["proposal"])["T"]
            wrong = row_grades(pkt, truth, selected)["wrong_letters"]
            order = [entry["row"] for entry in ranks[tag]]
            recall = [len(set(wrong).intersection(order[:k])) for k in range(1, largest + 1)]
            reports[tag] = dict(wrong_rows=wrong, wrong_row_ranks={x: order.index(x) + 1 for x in wrong},
                                top_k_recall=recall, denominator=len(wrong))
            if tag in {"S2", "S3"} and recall[-1] == len(wrong):
                gates[tag] = recall.index(len(wrong)) + 1
    checkpoint("stage2", status="PASS" if gates else "STOP", largest_readable_k=largest, decks=reports,
               release_k=gates, freeze_commit=confirm_pushed(path("protocol")), vault_relocked=True,
               cpu_seconds=round(cpu_now() - started, 6))


def release_runs():
    begin("stage3")
    started = cpu_now()
    gate = read(path("stage2"))
    assert gate["release_k"]
    ranks = read(path("rankings"))["rankings"]
    k = max(gate["release_k"].values())
    arms = (*gate["release_k"], "S1", "shuffle")
    records = {}
    for tag in arms:
        label = f"{tag}_k{k}"
        ranked_tag = "S1" if tag == "shuffle" else tag
        rows = [row["row"] for row in ranks[ranked_tag][:k]]
        records[label] = read(path(f"trial_{label}")) or reader(tag, label, rows)
    grades, oracles = {}, {}
    with answers() as keys:
        for label, record in records.items():
            tag = record.get("case")
            if record.get("witness"):
                grades[label] = key_grade(read(packet(tag)), keys[tag]["answer"] if tag != "shuffle" else None,
                                          load(record["witness"])["key"])
            if tag in gate["release_k"] and record["status"] in {"CPU_CAP", "TIME_CAP"}:
                truth = keys[tag]["answer"]
                rows = gate["decks"][tag]["wrong_rows"]
                oracles[label] = reader(tag, f"oracle_{tag}", rows, oracle_truth=truth)["status"]
    plants_pass = all(any(label.startswith(tag + "_") and grade["status"] in GOOD
                          for label, grade in grades.items()) for tag in ("S2", "S3", "S1"))
    controls_pass = all(not row.get("key_found") and row["status"] in {"CPU_CAP", "PROVED_KEYLESS"}
                        for label, row in records.items() if label.startswith("shuffle_"))
    checkpoint("stage3", status="PASS" if plants_pass and controls_pass else "MISS", grades=grades,
               outcomes={label: record["status"] for label, record in records.items()}, oracles=oracles,
               vault_relocked=True, cpu_seconds=round(cpu_now() - started, 6))


def main():
    action, *args = sys.argv[1:]
    if action == "worker":
        return worker(*args)
    environment(WORK / "tmp")
    actions = {"intake": intake, "freeze": freeze, "pilot": pilot, "rank": grade_ranking,
               "release": release_runs}
    actions[action]()


if __name__ == "__main__":
    main()
