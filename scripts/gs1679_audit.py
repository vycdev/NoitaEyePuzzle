"""Census the frozen 37-card practice formula without starting a key search."""

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from time import process_time

from cl1466_engine import load_case
from fm1577_worker import limit_reads
from ft1578_runtime import ROOT, Child, awake, environment, interruptible, pin, read, utc, verify, write
from hp1668_runtime import FREEZE, OUT as ARCHIVE, WORK as ARCHIVE_WORK, committed, verify_frozen
from sc1409_sat import CountOnly
from sp1665_search import prefix_case, stock
from w4r1482_paths import prefix_graph

WORK = ROOT / "generated/sightings37_1679"
OUT = ROOT / "results/sightings37_1679_20261123"
PRIOR = ROOT / "results/suffixnogood37_1674_20261123"
CASES = ("pilot-en-960", "fi0-960")
STAGE_CAP = 900
HARD_CAP = 14_400


class ClauseCounter(CountOnly):
    """Accept the stock builder's solver calls without retaining clauses."""

    def configure(self, _options):
        pass

    def set_phases(self, _literals):
        pass


def count_gaps(crop):
    n = crop.n
    gaps = defaultdict(lambda: dict(pairs=0, advance_misses=0, wrong_reader_visits=0,
                                    projected_aux_clause_upper_bound=0,
                                    projected_touch_clauses_before_simplification=0))
    for cipher, crib in zip(crop.ciphertext, crop.crib, strict=True):
        readers = [crop.readers[x] for x in crib]
        previous = {}
        for end, glyph in enumerate(cipher):
            start = previous.get(glyph)
            previous[glyph] = end
            if start is None:
                continue
            gap = end - start
            first_site = readers[start]
            row = gaps[gap]
            misses = (first_site - gap) % n != readers[end]
            wrong = sum((first_site - t + start) % n == readers[t]
                        for t in range(start + 1, end))
            row["pairs"] += 1
            row["advance_misses"] += misses
            row["wrong_reader_visits"] += wrong
            row["projected_touch_clauses_before_simplification"] += misses + wrong
            # A fixed-to-fixed one-step path needs one cell. For longer paths,
            # use n endpoint implications per end, n² middle implications per
            # step, and sequential exactly-one over n sites at interior times.
            row["projected_aux_clause_upper_bound"] += (
                1 if gap == 1 else 2 * n + (gap - 2) * n * n + (gap - 1) * (3 * n - 3)
            )
    return dict(sorted(gaps.items()))


def census(packet_path, root_path, output):
    packet_path, root_path, output = (path.resolve() for path in (packet_path, root_path, output))
    inputs = ARCHIVE_WORK / "inputs"
    allowed = {(inputs / f"{tag}.packet.json", inputs / f"{tag}.root.json") for tag in CASES}
    if (packet_path, root_path) not in allowed or not output.is_relative_to(WORK):
        raise PermissionError("Census is scoped to the two opened practice inputs and the task output directory")
    if output.exists():
        raise FileExistsError(output)
    limit_reads([packet_path, root_path, output, output.with_suffix(".json.tmp")])
    began, cpu = awake(), process_time()
    crop = prefix_case(load_case(packet_path))
    root = read(root_path)
    assert crop.n == 37 and sum(map(len, crop.crib)) == 960
    assert root["status"] == "ROOT_COMPLETE"
    gaps = count_gaps(crop)
    pool, _ = stock(ClauseCounter(), crop, root)
    _, _, _, _, short = prefix_graph(pool, root["root_domains"][crop.a * crop.n:])
    families = pool.formula.family_counts()
    assert len(short) == pool.topology["w4r_two_step_anchors"]
    assert len(short) <= gaps[2]["pairs"]
    assert families["w4r_prefix_two_step"]["clauses"] > 0
    assert families["w4r_prefix_links"]["clauses"] > 0
    write(output, dict(gaps=gaps, sighting_pairs=sum(row["pairs"] for row in gaps.values()),
                       exact_stock_two_step_anchors=len(short), stock_cnf=pool.formula.counts(),
                       stock_clause_families=families, stock_topology=dict(pool.topology),
                       awake_seconds=awake() - began, cpu_seconds=process_time() - cpu))


def run(start_utc):
    sample = datetime.now(timezone.utc)
    start = datetime.fromisoformat(start_utc)
    assert start.tzinfo is not None and start <= sample
    started = awake() - (sample - start).total_seconds()
    end = started + STAGE_CAP
    if awake() >= end:
        raise TimeoutError("The 15-minute stage 0 limit has passed")
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT / "START.json").exists():
        raise FileExistsError("The stage 0 receipt already exists. Use census to reproduce a case.")
    write(OUT / "START.json", dict(start_utc=start.isoformat(), clock="CLOCK_UPTIME_RAW",
                                   start_uptime_raw=started, hard_awake_seconds=HARD_CAP,
                                   stage0_awake_cap_seconds=STAGE_CAP))
    write(OUT / "STAGE0_START.json", dict(utc=utc(), status="RUNNING",
                                         awake_seconds=awake() - started, deadline_awake=end))
    interruptible()
    inherited = verify_frozen()
    decoder = read(ROOT / inherited["historical_decoder"]["path"])
    inherited["decoder_dependencies"] = [verify(spec) for spec in decoder["dependencies"]]
    manifest_path = ARCHIVE / "PACKETS.json"
    manifest = read(manifest_path)
    provenance = [FREEZE, manifest_path, PRIOR / "STAGE0.json",
                  ROOT / "scripts/sn1674_worker.py", ROOT / "scripts/sn1674_replay.py"]
    commitments = [pin(path) | dict(commit=committed(path)) for path in provenance]
    rows = {}
    for tag in CASES:
        cap = end - awake() - 5
        if cap <= 0:
            raise TimeoutError("Stage 0 ran out of time before the count-only rebuild")
        inputs = {field: verify(manifest["inputs"][tag][field]) for field in ("packet", "root")}
        packet, root = (ROOT / inputs[field]["path"] for field in ("packet", "root"))
        output = WORK / f"{tag}.census.json"
        log = WORK / f"{tag}.log"
        child = Child("gs1679_audit.py", ("census", packet, root, output), log, cap)
        timing = child.wait()
        if timing["watchdog"] or timing["returncode"]:
            raise RuntimeError(f"Count-only audit failed for {tag}: {timing}; see {log}")
        rows[tag] = dict(inputs=inputs, timing=timing, census=read(output),
                         artifacts=[pin(output), pin(log)])
        print(f"{tag}: count-only audit finished after {timing['awake_seconds']:.2f} s", flush=True)

    write(OUT / "STAGE0.json", dict(
        utc=utc(), awake_seconds=awake() - started, status="STOP_EXISTING_TRAJECTORY_CHANNELS",
        cases=rows, commitments=commitments, frozen=inherited, cutoff=None, new_clauses=0,
        launch_workers=1, resident_cap_per_child_bytes=5 * 2**30,
        worker_cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in rows.values()),
        proof_chain=["sn1674_worker.search calls sp1665_search.stock before partition and key search",
                     "sp1665_search.stock calls the frozen ck1571_worker.build in stock mode",
                     "ck1571_worker.build calls kn25_1493_eager.build with E+P",
                     "For 37 cards E+P calls w4r1482_paths.add_prefix_paths",
                     "w4r_prefix_links channels glyph positions to exact move cells in both directions",
                     "w4r_prefix_two_step equates the first and second arc literals through each feasible "
                     "intermediate slot between equal-glyph endpoint reads two moves apart"],
        projection="Per raw consecutive pair, count one advance-only touch disjunction for a missed endpoint "
                   "and each incompatible intervening read. The separate position-clause upper bound uses all "
                   "sites and forward transition implications. Ignore domains, aliasing, tautologies, "
                   "duplicates and constants. These are projections, with no augmented CNF constructed.",
        downstream="Stages 1 through 4 skipped under the explicit stage 0 stop rule.",
        sealed_files_opened=0, eye_runs=0,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    preflight = commands.add_parser("preflight")
    preflight.add_argument("start_utc")
    meter = commands.add_parser("census")
    for name in ("packet", "root", "output"):
        meter.add_argument(name, type=Path)
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.command == "preflight":
        run(args.start_utc)
    else:
        census(args.packet, args.root, args.output)
