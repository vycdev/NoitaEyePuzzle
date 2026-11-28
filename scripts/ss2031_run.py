"""Prepare, freeze, run, and audit the gated step 2031 practice-sheet study."""

import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from resource import RUSAGE_SELF, getrusage
from struct import unpack
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/schedsat_2031_20261128"
WORK = OUT / "generated"
PRICE = ROOT.with_name("NoitaEyePuzzle-lane3") / "results/schedprice_2027_20261128"
TAGS = tuple(f"price-{lang}{i}" for lang in ("en", "fi") for i in range(1, 5))
PILOT = ("price-en1", "price-fi1")
G1 = tuple(tag for tag in TAGS if tag not in PILOT)
G1_ABLATIONS = ("price-en2", "price-fi2")
BEFORE_CLOSEOUT = 180
SPACE = 26

environment(WORK / "tmp")

import pysat
import pysolvers

from fs1883_geometry import forks
from pc2016_phase import certificates, pairs, space_bits
from ss2031_model import CONFLICT_BATCH, EAGER_GAP, PROMOTE_AT, PuzzleSAT, copy_edges, percentile
from ss2031_oracle import literal_encode, run_oracle
from wb2008_model import replay


def clock(stage0=False):
    start = read(OUT / "START.json")
    duration = start["stage0_awake_s"] if stage0 else start["hard_awake_s"] - BEFORE_CLOSEOUT
    limit = start["uptime_start"] + duration
    if awake() >= limit:
        raise TimeoutError(f"step 2031 {'stage 0' if stage0 else 'research'} awake deadline")
    return limit


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["uptime_start"], 6), **fields)
    write(OUT / f"{name}.json", row)
    print(name, fields.get("status", ""), row["awake_s"], flush=True)


def path_pair(tag):
    return WORK / f"{tag}.packet.json", WORK / f"{tag}.answer.json"


def intake():
    limit = clock(stage0=True)
    checkpoint("STAGE0_START", status="STARTED", stage0_deadline_uptime=limit)
    started = process_time()
    oracle = run_oracle(20310101, limit)
    clock(stage0=True)
    ties = read(PRICE / "TIES.json")
    history = read(PRICE / "STAGE3.json")
    assert history["status"] == "PASS"
    windows = ties["trim_windows"]
    edges = copy_edges(windows)
    assert len(ties["prefix_edges"]) == 240
    assert len(windows) == 18 and len(edges) == 246
    assert edges == sorted(tuple(map(tuple, pair)) for pair in ties["trim_edges"])
    packets = {}
    for tag in TAGS:
        row, = (row for row in history["rows"] if row["label"] == tag)
        upstream = PRICE / "generated" / "sheets" / f"{tag}.json"
        verify(row["sheet"], upstream)
        sheet = read(upstream)
        cipher, answer = sheet["packet"]["ciphertext"], sheet["answer"]
        deck, move, sites, plain = (answer[k] for k in ("q", "separator_row", "sites", "plaintext"))
        assert len(cipher) == 9 and sum(map(len, cipher)) == 1027
        assert sum(i != p for i, p in enumerate(move)) == 16
        assert all(g != h for body in cipher for g, h in pairwise(body))
        cuts = [0] * len(cipher)
        for i, a, j, b, _ in sheet["packet"]["windows"]:
            cuts[i], cuts[j] = max(cuts[i], a), max(cuts[j], b)
        assert cuts == row["cuts"]
        assert sheet["packet"]["planted"] == ties["original_windows"]
        expected_open = forks(plain)
        assert forks(cipher) == expected_open
        reference = ties["prefix_edges"]
        misses = sum(plain[i][s] != plain[j][t] for (i, s), (j, t) in reference)
        assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in edges)
        assert literal_encode(plain, deck, move, sites) == cipher
        checked = replay(cipher, deck, move, sites[-1], size=len(sites))
        assert checked and checked[0] == [[sites[a] for a in body] for body in plain]
        flags = space_bits(plain, SPACE)
        phase = certificates(cipher, pairs(list(map(len, cipher)), expected_open, len(move)))
        assert all(clause.supported(flags) for clause in phase)
        packet_path, answer_path = path_pair(tag)
        write(packet_path, dict(ciphertext=cipher, move=move, cuts=cuts, windows=windows, readers=len(sites)))
        write(answer_path, dict(deck=deck, move=move, sites=sites, plaintext=plain))
        packets[tag] = dict(upstream=pin(upstream), packet=pin(packet_path), answer=pin(answer_path),
                            cuts=cuts, native_opening_pairs=sum(depth for _, _, depth in expected_open),
                            reference_240_mismatches=misses, copy_pairs=len(edges), phase_pairs=len(phase))
        clock(stage0=True)
    checkpoint("STAGE0", status="PASS", oracle=oracle, packets=packets,
               input_pins=[pin(PRICE / "TIES.json"), pin(PRICE / "STAGE3.json")],
               ledger_scope="1956 labelled-site crib SAT; 1959 and 1971 crib/move readers; "
                            "2021, 2022, 2028 schedule tree/backjump/propagation. "
                            "No exact move-supplied schedule-plus-deck SAT repeat found.",
               cpu_s=round(process_time() - started, 6), eye_reads=0)


def freeze():
    clock()
    intake_row = read(OUT / "STAGE0.json")
    assert intake_row["status"] == "PASS" and not (OUT / "FREEZE.json").exists()
    files = ["ss2031_model.py", "ss2031_oracle.py", "ss2031_run.py", "wb2008_model.py",
             "pc2016_phase.py", "fs1883_geometry.py", "ft1578_runtime.py"]
    checkpoint(
        "FREEZE", status="FROZEN", solver="ss2031-v1 / CaDiCaL 1.9.5 / python-sat",
        build=[pin(ROOT / "scripts" / name) for name in files],
        pysat=pysat.__version__, pysolvers=pin(Path(pysolvers.__file__)), python=sys.version,
        intake=pin(OUT / "STAGE0.json"),
        input_packets={tag: row["packet"] for tag, row in intake_row["packets"].items()},
        cut_measurement="Permanent tracked CaDiCaL root assignments / distinct native "
                        "pre-window opening-prefix decisions. Neither sample consensus "
                        "nor a full SAT backbone query. Window aliases count in both arms.",
        theory_measurement="Exact replay explanations added externally, nearest-rank percentiles. "
                           "Internal CDCL clauses and definition CNF excluded.",
        model="Full resets and bodies; explicit one-hot reset glyph slots, space reader, and separated "
              "shared bank of 27 sites. Supplied destination-to-source width-16 row. Physical no-double "
              "reader rule. Native ciphertext prefixes remain identical in all arms. Repaired T1/T2 and "
              "fact 168 phase clauses enabled together. No language priors or known letters.",
        eager_gap=EAGER_GAP, promotion_misses=PROMOTE_AT, conflict_batch=CONFLICT_BATCH,
        pilot=dict(tags=PILOT, arms=["ties-phase", "off"], cpu_s_each=600,
                   gate="Either a full legal nine-body witness on >=1 of 2 main sheets, or pooled main-arm "
                        "theory-clause median <=40 and a strict increase in the total number of permanently "
                        "fixed stretch decisions across both main sheets between CPU samples 540 and 600. "
                        "The progress branch requires both 600 CPU samples."),
        g1=dict(tags=G1, ties_off=G1_ABLATIONS, cpu_s_each=1200,
                gate="At least 4/6 plant schedules and decks exact or nine-body replay-equivalent, each "
                     "reading >=98% when chained to co2000, and 0/6 controls with a legal key. "
                     "Report proof versus cap separately.",
                controls=["W4", "histogram/zero-doubles/opening-tree shuffle",
                          "EN unrelated derangement", "EN 12/16 correct active arrows",
                          "FI unrelated derangement", "FI 12/16 correct active arrows"]),
        stage3=dict(condition="G1 passes", cpu_s_each=1200, tags=["fresh-en1", "fresh-en2", "fresh-fi1", "fresh-fi2"],
                    gate="Sealed 3/4 reads at >=98%, all residual differences in an exactly re-encrypting "
                         "legal key and 0/3 controls with a legal key or readable result. One FI starts with a space.",
                    controls=["W4", "shuffle", "wrong move"], portfolio="First EN and first FI, eight "
                    "candidate width-16 moves including truth, 1200 CPU seconds per candidate; report every proof time."),
        prohibited=["Eye glyphs", "step 2026 lazy SAT", "step 2030 spacetrim", "known letters"])


def checked_freeze():
    frozen = read(OUT / "FREEZE.json")
    assert frozen["status"] == "FROZEN"
    for spec in [*frozen["build"], frozen["pysolvers"], frozen["intake"]]:
        verify(spec)
    return frozen


def result_path(tag, arm):
    return WORK / f"{tag}.{arm}.sealed.json"


def transcript_path(tag, arm):
    return WORK / f"{tag}.{arm}.clauses.bin.gz"


def solve_case(tag, arm, budget, limit, frozen):
    clock()
    verify(frozen["input_packets"][tag])
    packet = read(path_pair(tag)[0])
    output = result_path(tag, arm)
    assert not output.exists()
    started = process_time()
    solver = PuzzleSAT(packet, arm == "ties-phase", limit)
    transcript = transcript_path(tag, arm)

    def show(row):
        print(tag, arm, row, flush=True)

    try:
        with transcript.open("xb") as stream, gzip.GzipFile(fileobj=stream, mode="wb",
                                                          compresslevel=1, mtime=0) as sink:
            result = solver.search(started, budget, callback=lambda clause, raw: sink.write(raw), progress=show)
    finally:
        solver.close()
    if result["solutions"]:
        assert len(result["solutions"]) == 1
    write(output, dict(tag=tag, arm=arm, packet=frozen["input_packets"][tag],
                       transcript=pin(transcript), finished_utc=utc(),
                       peak_rss_bytes=getrusage(RUSAGE_SELF).ru_maxrss, **result))
    print(tag, arm, "sealed", result["status"], result["cpu_s"], flush=True)


def pilot(tag):
    limit = clock()
    frozen = checked_freeze()
    assert tag in PILOT
    budget = frozen["pilot"]["cpu_s_each"]
    for arm in frozen["pilot"]["arms"]:
        if not result_path(tag, arm).exists():
            solve_case(tag, arm, budget, limit, frozen)


def grade(tag, arm, *, truth=True):
    output = result_path(tag, arm)
    sealed_pin = pin(output)
    result = read(output)
    verify(result["packet"])
    verify(result["transcript"])
    packet = read(ROOT / result["packet"]["path"])
    started = process_time()
    positive = None
    oracle_result = {}
    if truth:
        answer_path = path_pair(tag)[1]
        answer = read(answer_path)
        reference = replay(packet["ciphertext"], answer["deck"], packet["move"],
                           answer["sites"][-1], size=len(answer["sites"]))
        assert reference is not None
        trace, _ = reference
        solver = PuzzleSAT(packet, arm == "ties-phase", clock())
        try:
            positive = solver.true_literals(answer["deck"], answer["sites"][-1], trace)
        finally:
            solver.close()
        assert all((lit in positive) if lit > 0 else (-lit not in positive)
                   for lit in result["root_fixed_literals"])
        oracle_result["answers"] = pin(answer_path)
    counts = Counter()
    digest = sha256()
    with gzip.open(ROOT / result["transcript"]["path"], "rb") as stream:
        while header := stream.read(4):
            length, = unpack("<i", header)
            raw = stream.read(4 * length)
            clause = unpack(f"<{length}i", raw)
            digest.update(header)
            digest.update(raw)
            counts[length] += 1
            if positive is not None:
                assert any((lit in positive) if lit > 0 else (-lit not in positive) for lit in clause)
    assert dict(counts) == {int(k): v for k, v in result["clause_histogram"].items()}
    assert digest.hexdigest() == result["clause_sha256"]
    oracle_result["planted_clause_checks"] = sum(counts.values()) if truth else None
    solutions = result.pop("solutions")
    if solutions:
        found, = solutions
        bank = [p for p in found["bank"] if p != found["space_site"]] + [found["space_site"]]
        names = {p: a for a, p in enumerate(bank)}
        unnamed = [[names[p] for p in body] for body in found["trace"]]
        exact = literal_encode(unnamed, found["deck"], packet["move"], bank) == packet["ciphertext"]
        assert exact
        oracle_result["replay_exact"] = True
        if truth:
            oracle_result["deck_exact"] = found["deck"] == answer["deck"]
            oracle_result["schedule_exact"] = all(
                found["schedule"][i][t] == (answer["plaintext"][i][t] == SPACE)
                for i, cut in enumerate(packet["cuts"]) for t in range(cut))
            oracle_result["nine_traces_exact"] = found["trace"] == trace
    return dict(**result, witness_count=len(solutions), audit=oracle_result, sealed=sealed_pin,
                audit_cpu_s=round(process_time() - started, 6))


def sample_at(row, target):
    return next((s["fixed"] for s in row["samples"] if s["target_cpu_s"] == target), None)


def pilot_gate():
    clock()
    main, ablation = {}, {}
    histogram = Counter()
    for tag in PILOT:
        main[tag] = grade(tag, "ties-phase")
        ablation[tag] = grade(tag, "off")
        histogram.update({int(length): count for length, count in main[tag]["clause_histogram"].items()})
    count = sum(row["witness_count"] for row in main.values())
    median = percentile(histogram, .5)
    before = [sample_at(row, 540) for row in main.values()]
    at_cap = [sample_at(row, 600) for row in main.values()]
    progress = None not in (*before, *at_cap) and sum(at_cap) > sum(before)
    passed = count >= 1 or (median is not None and median <= 40 and progress)
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", sheets=main, ablation=ablation,
               legal_witnesses=count, pooled_clause_median=median, pooled_clause_p90=percentile(histogram, .9),
               fixed_540=before, fixed_600=at_cap, increased_at_cap=progress,
               cpu_s=round(sum(r["cpu_s"] for arm in (main, ablation) for r in arm.values()), 6),
               audit_cpu_s=round(sum(r["audit_cpu_s"] for arm in (main, ablation) for r in arm.values()), 6))
    if not passed:
        checkpoint("STAGE2", status="GATED", reason="Stage 1 failed gate P", runs=0)
        checkpoint("STAGE3", status="GATED", reason="Stage 2/G1 was not opened", runs=0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("intake", "freeze", "pilot", "pilot-gate"))
    parser.add_argument("tag", nargs="?")
    args = parser.parse_args()
    if args.action == "pilot":
        pilot(args.tag)
    else:
        assert args.tag is None
        {"intake": intake, "freeze": freeze, "pilot-gate": pilot_gate}[args.action]()


if __name__ == "__main__":
    main()
