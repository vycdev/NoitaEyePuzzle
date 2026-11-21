"""Verify historical inputs and list the complete synthetic repair choices."""
from hashlib import sha256
import itertools
import json
from pathlib import Path
import subprocess

from cg1551_runtime import OUT, PYTHON, ROOT, SOLVER, WORK, copy_pin, local_pin, verify_local
from sc1409_replay_io import read, text_hash, verify, write

OLD = ROOT / "results/tiecore360_1549_20261121"
COPY = ROOT / "results/copytie29_1544_20261121"
TIECORE = ROOT / "results/tiecore_1310_20261111"
CONTRACT = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
S3 = ROOT / "results/editcells_1267_20261110/EYE_S3.json"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
GEG = Path("results/eyegate360_1547_20261121/replacement")
TIES = OLD / "CORE_TIES.json"
BRANCHES = WORK / "branches.json"
PINS = OUT / "PINS.json"
EXPORT = WORK / "root_export"


def revision_bytes(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path.relative_to(ROOT)}"],
                                   cwd=ROOT, timeout=30)


def canonical_sha(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def check_record(record):
    path = ROOT / record["path"]
    verify(dict(record, path=str(path)))
    return dict(path=record["path"], bytes=record["bytes"], sha256=record["sha256"])


def check_scripts():
    import pysolvers

    old = read(OLD / "PINS.json")
    original = read(verify_local(old["inputs"]))
    files = {}
    for record in old["dependencies"] + original["frozen_scripts"] + [old["geometry"], old["ties"]]:
        files[record["path"]] = check_record(record)
    for name, record in old["archive"].items():
        record = check_record(record)
        revision = old["archive"][name]["revision"]
        assert sha256(revision_bytes(revision, ROOT / name)).hexdigest() == record["sha256"], name
        files[name] = record
    assert str(Path(pysolvers.__file__).resolve()) in files and str(PYTHON.resolve()) in files
    for source in (OLD / "PLAN.md", OLD / "PINS.json", OLD / "STAGE1.json",
                   COPY / "PLAN.md", ROOT / "scripts/tc1549_worker.py", ROOT / "scripts/tc1549_run.py"):
        assert source.read_bytes() == revision_bytes("origin/main", source), source
        record = local_pin(source)
        files[record["path"]] = record

    # The corrected 1547 export contains the dynamic imports omitted by its first launch.
    island = read(LANE1 / GEG / "PINS.json")
    smoke = read(LANE1 / GEG / "ISOLATED_SMOKE.json")
    assert smoke["status"] == "PASS" and smoke["known_seed"] == island["cadical_seed"] == 1409
    specs = {name: local_pin(ROOT / name) for name in island["solver_scripts"]}
    for record in smoke["dynamic_scripts"]:
        assert specs[record["path"]] == check_record(record)
    for source in (ROOT / "scripts/tc1549_worker.py", ROOT / "scripts/cg1551_worker.py"):
        record = local_pin(source)
        specs[record["path"]] = record
    copies = [copy_pin(record, ROOT / name, SOLVER / name) for name, record in sorted(specs.items())]
    assets = []
    for historical, prior in zip(original["assets"], old["assets"], strict=True):
        source = verify_local(prior["local"])
        assert historical["sha256"] == prior["local"]["sha256"] == prior["source"]["sha256"]
        assets.append(copy_pin(historical, source, SOLVER / "assets" / source.name))
    assert island["exporter"]["sha256"] == original["exporter"]["sha256"]
    exporter = copy_pin(original["exporter"], LANE1 / original["exporter"]["path"], EXPORT)
    closed = [copy_pin(old["ties"], TIES, SOLVER / "CORE_TIES.json"), *copies, *assets]
    write(PINS, dict(frozen=list(files.values()), solver_export=closed, assets=assets,
                     exporter=exporter, core_ties=closed[0], seed=1409,
                     references=[local_pin(OLD / "PINS.json"), old["inputs"]]))


def pairs(groups):
    return {tuple(pair) for group in groups
            for pair in itertools.combinations(sorted(map(tuple, group)), 2)}


def list_branches():
    from cr1413_common import recipe

    prior = read(TIECORE / "PINS.json")
    for spec in prior["contracts"]:
        if ROOT / spec["path"] in (CONTRACT, S3):
            check_record(spec)
    contract = read(CONTRACT)["selections"]["S3"]
    s3 = read(S3)
    choices = contract["optimal_edit_sets"]
    assert contract["enumeration_status"] == "COMPLETE" and contract["minimum_physical_edits"] == 2
    assert sorted(map(sorted, choices)) == sorted(map(sorted, s3["optimal_sets"]))
    assert len(choices) == len({tuple(map(tuple, sorted(e))) for e in choices}) == 940
    assert canonical_sha(choices) == read(TIECORE / "EYE_S3.json")["branch_list_canonical_sha256"]
    core = read(TIECORE / "TIE_CORE.json")
    assert [g for g in core["classes"] if len(g) > 1] == read(TIES)["nonsingleton_classes"]
    core_pairs = pairs(core["classes"])
    assert len(core_pairs) == 641 and len(core["classes"]) == 724
    env = recipe()
    g = env["geometry"]()
    windows, background = contract["original_windows"], contract["background"]
    def coordinates(window):
        return tuple(window[k] for k in ("id", "i", "s", "j", "t", "n"))

    assert list(map(coordinates, g["S3"]["windows"])) == list(map(coordinates, windows))
    assert g["S3"]["fixed_background"] == background
    edges = [(list((w["i"], w["s"] + k)), list((w["j"], w["t"] + k)))
             for w in windows for k in range(w["n"])]
    common = None
    for edits in choices:
        holes = set(map(tuple, edits))
        kept = [[left, right] for left, right in edges
                if tuple(left) not in holes and tuple(right) not in holes]
        branch = pairs(env["partition"](g["lengths"], background + kept))
        assert core_pairs <= branch, edits
        common = branch if common is None else common & branch
    assert common == core_pairs
    write(BRANCHES, dict(order="1310 S3 contract order, zero-based", choices=choices))
    return dict(branches=940, core_pairs=641, classes=724, checks=940 * 641,
                exact_intersection=True, order_sha256=canonical_sha(choices), manifest=local_pin(BRANCHES))


def known_replay():
    from ag1539_grade import complete_lines
    from bg1535_run import verify_certificate
    from ds1484_packets import encrypt, legal_row, replay
    from sc1409_replay_io import parse
    from ct1544_worker import matches
    from nm1399_run import physical

    old = read(OLD / "PINS.json")
    row = read(OLD / "CORE-EN0-360.json")
    pool = ROOT / check_record(row["certificate_file"])["path"]
    packet = verify_local(old["files"]["en0-360"]["packet"]["local"])
    case = parse(packet)
    cert = next(c for c in complete_lines(pool) if c["text_sha256"] == row["C1_pick_sha256"])
    verify_certificate(case, cert)
    key = cert["witness"]
    assert text_hash(key["plaintext"]) == cert["text_sha256"]
    assert matches(key["plaintext"], read(TIES)["nonsingleton_classes"])
    assert len(replay(case.packet(), key)) == 1027
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    identity = list(range(case.n))
    for letter in range(1, case.a):
        if key["T"][letter] == identity or not legal_row(identity, letter, case.readers, case.n):
            continue
        moves = key["T"].copy()
        moves[letter] = identity
        observed = encrypt(key["plaintext"], key["q"], moves, case.readers)
        bad = [b for b, (a, c) in enumerate(zip(observed, case.ciphertext, strict=True)) if a != c]
        if bad:
            return dict(packet=local_pin(packet), pool=local_pin(pool), text_sha256=cert["text_sha256"],
                        exact_messages=9, characters=1027, legal_altered_row=letter, failed_messages=bad)
    raise AssertionError("No legal one-row mutation broke the replay")


if __name__ == "__main__":
    from cg1551_runtime import START, awake, setup, stage

    setup()
    deadline = read(START)["awake_clock"] + 1500
    stage("STAGE0_START", status="RUNNING", stage_awake_deadline=deadline)
    try:
        assert awake() < deadline
        check_scripts()
        branches, replay = list_branches(), known_replay()
        assert awake() < deadline
    except Exception as error:
        stage("STAGE0", status="FAIL", error=repr(error))
        raise
    stage("STAGE0", status="PASS", pins=local_pin(PINS), branches=branches, known_key_replay=replay)
