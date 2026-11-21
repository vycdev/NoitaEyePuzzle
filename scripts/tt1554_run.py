"""Measure edge-trimmed copy ties on synthetic Noita practice puzzles."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time

WORK = Path("generated/tt1554")
OUT = Path("results/tietrim360_1554_20261121")
DEV = Path("results/tieblind360_1553_20261121")
OLD = Path("results/tiecore360_1549_20261121")
CORE = Path("results/tiecore_1310_20261111")
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
SCRIPT = Path(__file__).relative_to(Path.cwd())
PLANTS = ("en0", "en1", "fi1", "fi0")
PREFIXES = (34, 36, 42, 35, 48, 43, 41, 41, 40)
GIB = 1 << 30
CLOSEOUT = 180

for folder in ("tmp", "cache", "inputs", "outputs", "answers", "ties", "certificates", "assets"):
    (WORK / folder).mkdir(parents=True, exist_ok=True)
for variable in ("TMPDIR", "TMP", "TEMP"):
    os.environ[variable] = str((WORK / "tmp").resolve())
for variable in ("XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX", "CLANG_MODULE_CACHE_PATH"):
    os.environ[variable] = str((WORK / "cache").resolve())
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS",
                 "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[variable] = "1"
sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)

from cn1420_run import resident
from lb1394_common import awake, utc
from sc1409_replay_io import pin, read, verify, write

START = read(OUT / "START.json")["awake_clock"]
END = START + 12600


def checkpoint(name, **fields):
    now = awake()
    assert now < END, "Awake limit"
    row = dict(utc=utc(), awake_seconds=round(now - START, 3),
               remaining_seconds=round(END - now, 3), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_seconds"], flush=True)
    return row


def child(label, cap, command, *, deadline=END - CLOSEOUT):
    launched = awake()
    free = shutil.disk_usage(WORK).free
    if free < 6 * GIB or launched + cap > deadline:
        raise RuntimeError(f"{label}: {free} free bytes, {deadline-launched:.1f}s until launch deadline")
    argv = list(map(str, command(launched)))
    log = WORK / "tmp" / f"{label}.log"
    launched_utc = utc()
    peak, watchdog = 0, None
    with log.open("w") as stream:
        proc = subprocess.Popen(argv, stdout=stream, stderr=subprocess.STDOUT)
        try:
            while True:
                peak = max(peak, resident(proc.pid))
                waited, status, metrics = os.wait4(proc.pid, os.WNOHANG)
                if waited:
                    break
                if peak >= 4 * GIB or awake() >= launched + cap:
                    watchdog = "memory" if peak >= 4 * GIB else "time"
                    proc.kill()
                    _, status, metrics = os.wait4(proc.pid, 0)
                    break
                time.sleep(.20)
            proc.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if proc.returncode is None:
                proc.kill()
                proc.wait()
    peak = max(peak, metrics.ru_maxrss)
    if peak >= 4 * GIB:
        watchdog = "memory"
    row = dict(command=argv, launched_utc=launched_utc, budget_seconds=cap,
               awake_seconds=round(awake()-launched, 6), cpu_seconds=metrics.ru_utime+metrics.ru_stime,
               free_bytes_before=free, peak_rss_bytes=peak, watchdog=watchdog,
               returncode=proc.returncode, reaped=True, log=pin(log))
    write(WORK / "outputs" / f"{label}.timing.json", row)
    return row


def checked(label, cap, command, **kwargs):
    timing = child(label, cap, command, **kwargs)
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"{label}: {timing}\n{Path(timing['log']['path']).read_text()[-2500:]}")
    return timing


def git_pin(path, revision):
    expected = subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=20)
    observed = pin(path)
    assert observed["sha256"] == sha256(expected).hexdigest(), path
    return observed


def canonical(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def partition(lengths, edges):
    parent = {(b, t): (b, t) for b, n in enumerate(lengths) for t in range(n)}

    def find(cell):
        while cell != parent[cell]:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    for a, b in edges:
        a, b = find(a), find(b)
        if a != b:
            parent[b] = a
    groups = defaultdict(list)
    for cell in parent:
        groups[find(cell)].append(cell)
    return sorted(groups.values())


def allpairs(groups):
    return {pair for g in groups for pair in combinations(sorted(map(tuple, g)), 2)}


def support(windows):
    edges = defaultdict(list)
    for w in windows:
        for t in range(w["n"]):
            a = (w["i"], w["s"] + t)
            b = (w["j"], w["t"] + t)
            edges[tuple(sorted((a, b)))].append(min(t, w["n"] - 1 - t))
    return edges


def trimmed_core(geo, windows, repairs, k):
    # Distance is zero at the boundary. Remove a pair with any edge support.
    # Close each frozen branch, then intersect the partitions.
    assert repairs
    lengths = geo["lengths"]
    base = [tuple(map(tuple, pair)) for pair in geo["S3"]["fixed_background"]]
    direct = [pair for pair, distances in support(windows).items() if min(distances) > k]
    base_groups = partition(lengths, base)
    cell_class = {cell: i for i, group in enumerate(base_groups) for cell in group}
    branches = set()
    for repair in repairs:
        holes = set(map(tuple, repair))
        branches.add(tuple((cell_class[a], cell_class[b]) for a, b in direct
                           if a not in holes and b not in holes))
    labels = [0] * len(base_groups)
    for branch in sorted(branches):
        collapsed = partition([len(labels)], (((0, a), (0, b)) for a, b in branch))
        branch_labels = {i: g for g, group in enumerate(collapsed) for _, i in group}
        ids = {}
        labels = [ids.setdefault((label, branch_labels[i]), len(ids)) for i, label in enumerate(labels)]
    groups = defaultdict(list)
    for old, label in enumerate(labels):
        groups[label].extend(base_groups[old])
    return sorted(sorted(g) for g in groups.values())


def wrong_pairs(pairs, truth):
    return {((i, s), (j, t)) for (i, s), (j, t) in pairs if truth[i][s] != truth[j][t]}


def score(groups, crib, truth=None):
    tied = allpairs(groups)
    implied, conflict = 0, 0
    for g in groups:
        letters = {crib[b][t] for b, t in g if crib[b][t] is not None}
        if len(letters) == 1:
            implied += sum(crib[b][t] is None for b, t in g)
        conflict += len(letters) > 1
    row = dict(pairs=len(tied), classes=len(groups), tied_classes=sum(len(g)>1 for g in groups),
               implied=implied, conflicting_crib_classes=conflict)
    if truth is not None:
        row["wrong_pairs"] = len(wrong_pairs(tied, truth))
    return row


def dev_inputs(tag, is_null=False):
    receipt = read(DEV / "STAGE1.json")["shuffles" if is_null else "plants"][tag]
    raw = read(verify(receipt["blind_raw"])["path"])
    assert canonical(raw["repairs"]) == receipt["pipeline"]["alternatives_sha256"]
    assert raw["windows"] == receipt["windows"]
    local = read(verify(receipt["tie_file"])["path"])
    assert local["nonsingleton_classes"] == [g for g in raw["groups"] if len(g)>1]
    return receipt, raw


def local_case(path):
    from cl1466_engine import load_case
    case = load_case(path)
    case.lm, case.source_model = (str(WORK / "assets" / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def stage0():
    checkpoint("STAGE0_START", status="RUNNING")
    previous = read(DEV / "PINS.json")
    solver = previous["solver"]
    from sc1409_sat import SEED
    import pysolvers
    assert SEED == solver["native_seed"] == 1409
    verified = [git_pin(DEV / "PINS.json", "109543730")]
    for key in ("dependencies", "archives", "assets", "historical"):
        verified.extend(verify(item) for item in solver[key])
    for key in ("pins", "actual_python", "geometry", "oracle_ties", "original_plants", "comparison"):
        verified.append(verify(solver[key]))
    assert Path(pysolvers.__file__).resolve() in {Path(p["path"]).resolve() for p in solver["dependencies"]}
    for asset in solver["assets"]:
        target = WORK / "assets" / Path(asset["path"]).name
        if not target.exists():
            target.symlink_to(Path(asset["path"]).absolute())
        verify(dict(asset, path=str(target)))
    pipeline = previous["pipeline"]
    verified.extend(verify(item) for item in [pipeline["protocol"], *pipeline["source"], *pipeline["predecessors"]])
    # The 1310 verification harness was updated after the pipeline freeze.
    # Pin that distinction without substituting it into the detector or repair.
    verifier = next(p for p in read(CORE / "PROTOCOL.json")["code_pins"]
                    if p["path"] == "scripts/tk1310_verify.py")
    current_verifier = pin(verifier["path"])
    verified.extend(git_pin(path, "109543730") for path in
                    [DEV / "STAGE1.json", DEV / "STAGE3.json", DEV / "STAGE2.json"])
    geo = read(GEOMETRY)
    positions = read(DEV / "STAGE3.json")["plants"]
    rows = {}
    for tag in PLANTS:
        spec = solver["plants"][f"{tag}-360"]
        verified.extend(verify(record) for record in spec.values())
        truth = read(verify(solver["answers"][tag])["path"])
        receipt, raw = dev_inputs(tag)
        archive = DEV / f"BLIND_{tag}.json"
        verified.append(git_pin(archive, "109543730"))
        assert read(archive) == read(receipt["tie_file"]["path"])
        groups = trimmed_core(geo, raw["windows"], raw["repairs"], -1)
        assert json.loads(json.dumps(groups)) == raw["groups"]
        wrong = wrong_pairs(allpairs(groups), truth["plaintext"])
        location = {tuple(map(tuple, r["pair"])): r["edge_distance"]
                    for r in positions[tag]["wrong_pair_locations"]}
        assert wrong == location.keys()
        edges = support(raw["windows"])
        assert all(location[p] == (min(edges[p]) if p in edges else None) for p in wrong)
        rows[tag] = dict(wrong=len(wrong), direct=sum(p in edges for p in wrong),
                         edge_le3=sum(p in edges and min(edges[p])<=3 for p in wrong),
                         blind_raw=receipt["blind_raw"])
        assert len(wrong) == receipt["wrong_pairs"]
    assert [r["wrong"] for r in rows.values()] == [8,63,17,11]
    assert sum(r["direct"] for r in rows.values()) == 35
    assert sum(r["edge_le3"] for r in rows.values()) == 34
    from ds1484_packets import replay
    from lf1458_family import make_context
    case = local_case(solver["plants"]["en0-360"]["packet"]["path"])
    key = read(solver["answers"]["en0"]["path"])
    assert (case.n, case.a, case.readers) == (29, 27, [29*x//27 for x in range(27)])
    assert len(replay(case.packet(), key)) == 1027
    assert make_context(case.readers)["encrypt"](key["plaintext"], key, case.n) == case.ciphertext
    write(OUT / "PINS.json", dict(seed=SEED, verified=verified, source_pins=previous,
                                 archived_verifier=verifier, current_verifier=current_verifier))
    assert awake() < START + 1500
    checkpoint("STAGE0", status="PASS", dev=rows, direct_wrong=35, edge_le3=34,
               known_key_roundtrip=dict(plant="en0", exact_messages=9, characters=1027,
                                        independent_push_encryption=True))


def keyed_grid(packet, root, answer, groups_path, output):
    import kn25_1493_eager as eager
    from ct1544_worker import ARM, add_equalities, matches
    from ds1484_packets import replay
    from kn25_1493_checks import assumptions, extract
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import FALSE
    from sc1409_sat import SEED
    case, truth = local_case(packet), read(answer)
    assert sum(x is not None for row in case.crib for x in row) == 360
    assert len(replay(case.packet(), truth)) == 1027
    grids = read(groups_path)
    output_rows = {}
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        model = eager.build(solver, case, read(root), ARM)
        given = assumptions(model, truth)
        assert FALSE not in given
        prior_pairs = set()
        # From strongest trim to least trim, each later partition adds ties only.
        for k, groups in sorted(grids.items(), key=lambda row: int(row[0]), reverse=True):
            pairs = allpairs(groups)
            assert prior_pairs <= pairs
            add_equalities(model, [g for g in groups if len(g)>1])
            sat = solver.solve(assumptions=given)
            assert sat == matches(truth["plaintext"], groups)
            if sat:
                recovered, _ = extract(model, solver, "eager")
                assert recovered == truth
            output_rows[k] = "SAT" if sat else "UNSAT"
            prior_pairs = pairs
    write(output, dict(key_checks=output_rows, assumptions=len(given)))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    geo = read(GEOMETRY)
    solver = read(DEV / "PINS.json")["solver"]
    rows = {str(k): {} for k in range(1, 6)}
    timings = {}
    for tag in PLANTS:
        receipt, raw = dev_inputs(tag)
        null_receipt, null_raw = dev_inputs(tag, True)
        spec = solver["plants"][f"{tag}-360"]
        case = local_case(spec["packet"]["path"])
        null = local_case(verify(null_receipt["shuffle"]["packet"])["path"])
        assert case.crib == null.crib
        key = solver["answers"][tag]["path"]
        truth = read(key)["plaintext"]
        grid = {}
        for k in rows:
            g = trimmed_core(geo, raw["windows"], raw["repairs"], int(k))
            ng = trimmed_core(geo, null_raw["windows"], null_raw["repairs"], int(k))
            control = score(ng, null.crib)
            control["extra_pairs"] = control["pairs"] - 257
            assert control["extra_pairs"] == 0
            rows[k][tag] = dict(score(g, case.crib, truth), shuffle=control)
            grid[k] = g
        groups_path = WORK / "outputs" / f"{tag}-dev-grid.json"
        replay_path = WORK / "outputs" / f"{tag}-dev-keyed.json"
        write(groups_path, grid)
        timings[tag] = checked(f"{tag}-dev-keyed", 240, lambda _: [
            PYTHON, "-B", SCRIPT, "keyed", spec["packet"]["path"], spec["root"]["path"],
            key, groups_path, replay_path])
        for k, status in read(replay_path)["key_checks"].items():
            row = rows[k][tag]
            row["planted_key"] = status
            assert (status == "SAT") == (row["wrong_pairs"] == 0)
        print("Dev", tag, {k: (r[tag]["wrong_pairs"], r[tag]["planted_key"]) for k,r in rows.items()}, flush=True)
    chosen = next((int(k) for k, table in rows.items()
                   if all(row["wrong_pairs"] == 0 and row["planted_key"] == "SAT" for row in table.values())), None)
    best = min(map(int, rows), key=lambda k: (sum(r["wrong_pairs"] for r in rows[str(k)].values()), k))
    checkpoint("STAGE1", status="FROZEN" if chosen else "TRIM-FAILS", chosen_k=chosen, best_k=best,
               dev=rows, timings=timings)


def public_branches():
    contract_path = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
    receipt = next(row for row in read(CORE / "PINS.json")["contracts"]
                   if row["path"] == contract_path)
    contract = read(verify(receipt)["path"])["selections"]["S3"]
    assert contract["enumeration_status"] == "COMPLETE" and contract["minimum_physical_edits"] == 2
    branches = contract["optimal_edit_sets"]
    assert len(branches) == len({tuple(sorted(map(tuple, edit))) for edit in branches}) == 940
    assert canonical(sorted(map(sorted, branches))) == read(CORE / "EYE_S3.json")["branch_list_canonical_sha256"]
    return contract, branches, receipt


def window_shape(windows):
    return [tuple(w[k] for k in ("id", "i", "s", "j", "t", "n")) for w in windows]


def stage4():
    checkpoint("STAGE4_START", status="RUNNING")
    decision = read(OUT / "STAGE1.json")
    frozen = decision["chosen_k"] is not None
    k = decision["chosen_k"] if frozen else decision["best_k"]
    assert not frozen or (OUT / "STAGE3.json").is_file()
    contract, branches, receipt = public_branches()
    geo = read(GEOMETRY)
    windows = contract["original_windows"]
    assert len(windows) == 18 and window_shape(windows) == window_shape(geo["S3"]["windows"])
    assert contract["background"] == geo["S3"]["fixed_background"]
    original = read(CORE / "TIE_CORE.json")["classes"]
    original_pairs = allpairs(original)
    assert len(original_pairs) == 641 and len(original) == 724
    trimmed = trimmed_core(geo, windows, branches, k)
    retained = allpairs(trimmed)
    assert retained <= original_pairs
    original_tied = {tuple(map(tuple,g)) for g in original if len(g)>1}
    trimmed_tied = {tuple(g) for g in trimmed if len(g)>1}
    membership = {cell: len(g) for g in trimmed for cell in g}
    stats = dict(pairs=len(retained), classes=len(trimmed), overlap=len(retained & original_pairs),
                 dropped_pairs=len(original_pairs - retained), tied_classes=len(trimmed_tied),
                 original_tied_classes=len(original_tied),
                 original_tied_classes_changed=len(original_tied - trimmed_tied),
                 original_tied_classes_lost_entirely=sum(all(membership[cell] == 1 for cell in g)
                                                        for g in original_tied),
                 independent_ties_lost=len(trimmed)-len(original))
    destination = OUT / "EYE_TRIMMED_TIES.json"
    write(destination, dict(body_order=geo["body_order"], lengths=geo["lengths"], trim_k=k,
                            rule_status="frozen" if frozen else "not frozen",
                            windows=len(windows), repairs=len(branches), **stats,
                            nonsingleton_classes=[g for g in trimmed if len(g)>1]))
    checkpoint("STAGE4", status="COMPLETE", trim_k=k, rule_frozen=frozen, **stats,
               public_contract=receipt, tie_file=pin(destination), eye_solver_runs=0)


def main():
    action, *args = sys.argv[1:]
    {"stage0": stage0, "stage1": stage1, "stage4": stage4, "keyed": keyed_grid}[action](*args)


if __name__ == "__main__":
    main()
