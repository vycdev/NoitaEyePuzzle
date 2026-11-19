"""Refute family F layouts and select from the union of legal puzzle texts."""
from dataclasses import replace
from pathlib import Path

from ro1475_runtime import GIB, OUT, PYTHON, ROOT, WORK, Job, awake, read, write
from cl1466_engine import LayoutCase, load_case
from lb1394_common import LENGTHS, PREFIXES
from lf1458_refute import CLAUSE_CAP, PROP_CAP, format_rows, prop_packet, retain
import numpy as np
from ps1472_pool import Pool, build_pool
from ps1472_selector import decide, features
from sc1409_replay_io import Case, native_input

CAP = 1200
LIMIT = 400
MAX_SURVIVORS = 3
FAMILY = ROOT / "results/layoutfam_1458_20261119/FAMILY.json"
C2_FREEZE = ROOT / "results/poolsel_1472_20261119/C2_FREEZE.json"
PROP = WORK / "build/prop1458"
ROOT_BIN = WORK / "build/root_export"
DRIVER = ROOT / "scripts/cl1466_engine.py"
REFUTER = ROOT / "scripts/lf1458_refute.py"


def solver_data(case):
    return dict(n=case.n, a=case.a, names=list(case.names.items()), moves=list(case.moves.items()),
                ciphertext=case.ciphertext, crib=case.crib, lm=case.lm, source_model=case.source_model)


def withheld(path):
    raw = read(path)
    assert "sites" not in raw and "readers" not in raw
    fields = {field: dict(raw[field]) for field in ("moves", "names")}
    assets = {field: str(ROOT / raw[field]) for field in ("lm", "source_model")}
    return Case(**(raw | fields | assets))


def clamped(case, layout):
    return LayoutCase(**solver_data(case) | {"names": case.names, "moves": case.moves,
                                            "sites": layout["readers"]})


def job(directory, cap, *argv):
    return Job(directory, cap, lambda _: argv)


def prefix_case(case):
    sizes = [next((i for i, x in enumerate(row) if x is None), len(row)) for row in case.crib]
    if (case.n, case.a) == (29, 27):
        assert tuple(sizes) == PREFIXES and tuple(map(len, case.crib)) == LENGTHS
    return replace(case, ciphertext=[row[:n] for row, n in zip(case.ciphertext, sizes, strict=True)],
                   crib=[row[:n] for row, n in zip(case.crib, sizes, strict=True)])


def verdict(path, timing):
    if timing["watchdog"]:
        return {"status": "CAPPED"}
    data = read(path)
    assert data["status"] in ("UNSAT", "ROOT_COMPLETE", "CAPPED"), data["status"]
    return data


def refute(case, layouts, directory, toy=False):
    """Use both published 1458 root tests and retain every unresolved verdict."""
    directory.mkdir(parents=True, exist_ok=False)
    prefix = prefix_case(case)
    packet = directory / "prefix.txt"
    prop_packet(prefix, packet)
    rows = []
    for layout in layouts:
        row = dict(id=layout["id"], status="UNSAT", layer="identity", depth=0)
        rows.append(row)
        if not layout["row_zero_legal"]:
            continue
        folder = directory / layout["id"]
        folder.mkdir()
        readers, prop, candidate, clause = (folder / f for f in
                                             ("readers.txt", "prop.json", "case.json", "clause.json"))
        readers.write_text(format_rows([layout["readers"]]))
        ptime = yield job(folder / "prop", PROP_CAP, PROP, packet, prop, "--rd-free",
                          "--rv-prop", "--rv-root-only", "--reader-layout", readers)
        root = verdict(prop, ptime)
        row.update(status=root["status"], layer="PROP", depth=1, prop_seconds=ptime["awake_seconds"])
        if row["status"] != "ROOT_COMPLETE":
            continue
        write(candidate, dict(vars(prefix), sites=layout["readers"]))
        args = ("toy-exhaustive",) if toy else ()
        ctime = yield job(folder / "clause", CLAUSE_CAP, PYTHON, "-B", REFUTER, "clause",
                          candidate, prop, clause, *args)
        result = verdict(clause, ctime)
        row.update(status=result["status"], layer="clauses", depth=2,
                   clause_seconds=ctime["awake_seconds"])
        if toy:
            row["exact_sat"] = result.get("exact_sat")
    survivors = sorted((row for row in rows if retain(row["status"])), key=lambda row: -row["depth"])
    receipt = dict(survivors=[row["id"] for row in survivors], rows=rows)
    write(directory / "summary.json", receipt)
    return receipt


def prepare_root(case, layout, directory):
    directory.mkdir(parents=True, exist_ok=False)
    case = clamped(case, layout)
    packet, native, readers, root = (directory / f for f in
                                      ("packet.json", "input.txt", "readers.txt", "root.json"))
    write(packet, dict(solver_data(case), sites=case.readers))
    native_input(prefix_case(case), native, 90)
    readers.write_text(format_rows([case.readers]))
    return packet, root, job(directory / "root", 90, ROOT_BIN, native, root, "root", readers)


def load_certificates(output, timing):
    raw = read(output) if output.is_file() else {}
    rows = raw.get("certificates", [])
    usable = [row for row in rows
              if row["seconds"] + raw["solver_startup_seconds"] <= CAP and row["peak_rss_bytes"] < 4*GIB]
    assert len(rows) <= LIMIT and len({r["text_sha256"] for r in rows}) == len(rows)
    state = timing.get("watchdog") or raw.get("status", "BEFORE_SNAPSHOT")
    return state, usable


def solve(case, layout, directory):
    packet, root, root_job = prepare_root(case, layout, directory)
    begun = awake()
    root_time = yield root_job
    state = verdict(root, root_time)["status"]
    if state != "ROOT_COMPLETE":
        return dict(state=state, certificates=0, root_timing=root_time, solve_timing=None, output=None)
    native = directory / "solve/native.json"
    launch = lambda start: [PYTHON, "-B", DRIVER, "solve", packet, root, native,
                            start + CAP - .8, LIMIT, start, "lean"]
    timing = yield Job(directory / "solve", CAP, launch)
    state, records = load_certificates(native, timing)
    assert timing["reaped"]
    return dict(state=state, certificates=len(records), root_timing=root_time,
                solve_timing=timing, output=str(native) if native.is_file() else None,
                awake_seconds=awake()-begun)


def packet_for_scores(case):
    return dict(case.packet(), language=Path(case.lm).stem.removeprefix("lm_"))


def layout_pool(case, layout, result):
    packet = packet_for_scores(clamped(case, layout))
    records = [] if not result["output"] else load_certificates(Path(result["output"]), result["solve_timing"])[1]
    records = [dict(row, layout=layout["id"], layout_rank=i) for i, row in enumerate(records, 1)]
    pool, _, replayed = build_pool(packet, records)
    assert replayed == result["certificates"]
    return pool


def union(case, pools):
    """Deduplicate selector rows by text and keep every certifying layout."""
    sources, indices = {}, []
    packets = [pool for pool in pools.values() if pool.records]
    for pool in packets:
        for i, record in enumerate(pool.records):
            digest = record["text_sha256"]
            if digest not in sources:
                indices.append((pool, i))
                sources[digest] = []
            else:
                first, j = sources[digest][0]
                assert np.array_equal(first.texts[j], pool.texts[i])
            sources[digest].append((pool, i))
    records = [dict(pool.records[i], layouts=[p.records[j]["layout"] for p, j in
                    sources[pool.records[i]["text_sha256"]]]) for pool, i in indices]
    return Pool(packet_for_scores(case),
                np.asarray([pool.texts[i] for pool, i in indices], dtype=np.uint8).reshape(-1, 1027),
                np.asarray([pool.old4[i] for pool, i in indices]),
                np.asarray([pool.message4[i] for pool, i in indices]).reshape(-1, 9),
                np.asarray([pool.s5[i] for pool, i in indices]), records)


def select(pool):
    config = read(C2_FREEZE)
    c2 = decide(pool.texts, pool.old4, pool.message4, config)
    c1, route = pool.c1()
    info = features(pool.texts, pool.old4, pool.message4).get(config["method"])
    leader = None if info is None else dict(pool.records[info[0]], features=info[1])
    return dict(C2=pool.grade(c2, None), C1=pool.grade(c1, None), C1_route=route, C2_leader=leader)


def run(case, layouts, directory, archived=None, known_refutation=None, schedule=None):
    """Return answer-free layout results, union decisions, and launch omissions."""
    archived = archived or {}
    scanned = known_refutation or (yield from refute(case, layouts, directory / "refute"))
    by_id = {row["id"]: row for row in layouts}
    results = {}
    survivors = scanned["survivors"]
    omitted = {name: "survivor limit" for name in survivors[MAX_SURVIVORS:]}
    for rank, name in enumerate(survivors[:MAX_SURVIVORS], 1):
        if name in archived:
            results[name] = archived[name]
        elif schedule is None or schedule(rank):
            results[name] = yield from solve(case, by_id[name], directory / name)
        else:
            omitted[name] = "awake time drop order"
    pools = {name: layout_pool(case, by_id[name], result) for name, result in results.items()}
    combined = union(case, pools)
    decisions = dict(union=select(combined), per_layout={name: select(pool) for name, pool in pools.items()})
    return dict(refutation=scanned, results=results, omitted=omitted, decisions=decisions,
                union_size=len(combined.records)), pools, combined
