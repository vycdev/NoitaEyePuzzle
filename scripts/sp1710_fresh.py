"""Freeze, publish, solve and grade a fresh synthetic 43-card panel."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

from ft1578_runtime import ROOT, awake, pin, read, verify, write
from sp1710_run import (
    ASSETS, LANE1, NATIVE, OPENED, OUT, PRIOR, SEALED, TMP, WORK, checkpoint,
    good, launch, make_first, output, remaining, run_proof, setup, stage,
)

FRESH_LABELS = ("en0-sp1710", "fi0-sp1710", "en1-sp1710", "fi1-sp1710")
FRESH_TAGS = tuple(f"43-{label}-960" for label in FRESH_LABELS)
FRESH_SEED = 1710000000
FRESH_ELIGIBILITY = 4200
PROPOSAL_CAP = 210
PLANT_CAP = 1800
REPAIR_CAP = 2400
SHUFFLE_CAP = 480
CLOSEOUT_RESERVE = 220
SOLVER = WORK / "sp1710_solver"
EVALUATOR = WORK / "sp1710_evaluator"
SOURCE_RECEIPT = EVALUATOR / "sp1710_sources.json"
FREEZE = OUT / "FREEZE.json"
PACKETS = OUT / "SEALED_INPUTS.json"

PRIOR_SOURCE_PATHS = (
    "results/prefixrepair43_1695_20261123/PILOT_SOURCES.json",
    "results/prefixrepair43_1695_20261123/SEALED43_SOURCES.json",
    "results/prefixrepair43_1695_20261123/SEALED43_INPUTS.json",
    "results/hiddenengine43_1699_20261123/STAGE0.json",
    "results/hiddenengine43_1699_20261123/FREEZE.json",
    "results/multistart43_1705_20261123/SEALED_INPUTS.json",
    "results/smoothseed43_1691_20261123/PILOT_SOURCES.json",
    "results/wholetext57_1694_20261123/FREEZE.json",
    "results/decktext83_1568_20261121/STAGE0.json",
    "results/split43_1665_20261123/STAGE0.json",
    "results/fulltextlong_1578_20261122/INPUTS.json",
    "results/jointend780_37_1707_20261123/SEALED_SOURCES.json",
    "results/jointend780_37_1707_20261123/SEALED_INPUTS.json",
)


def git(*args, capture=False):
    cap = min(60, remaining() - 2)
    if cap <= 0:
        raise TimeoutError("Publication reached the awake deadline")
    return subprocess.run(["git", *map(str, args)], cwd=ROOT, check=True, text=True,
                          capture_output=capture, timeout=cap).stdout


def push(paths, title):
    assert remaining() > 0
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True)
    git("commit", "-m", title)
    for _ in range(6):
        try:
            git("push", "origin", "main")
        except subprocess.CalledProcessError:
            git("pull", "--rebase", "origin", "main")
        else:
            return git("rev-parse", "HEAD", capture=True).strip()
    raise RuntimeError("Unable to push step 1710 after six attempts")


def filter_paths(ref):
    folders = git("ls-tree", "-d", "--name-only", f"{ref}:results", capture=True).splitlines()
    metadata = {"SOURCES.json", "PILOT_SOURCES.json", "SEALED_SOURCES.json",
                "SEALED_INPUTS.json", "FREEZE.json"}
    extra = []
    for folder in folders:
        if "_1709_" in folder or "1709" == folder.split("_")[0]:
            names = git("ls-tree", "--name-only", f"{ref}:results/{folder}", capture=True).splitlines()
            extra.extend(f"results/{folder}/{name}" for name in names if name in metadata)
    return sorted(set((*PRIOR_SOURCE_PATHS, *extra)))


def git_records(ref, paths):
    for path in paths:
        blob = subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, check=True,
                              capture_output=True, timeout=30).stdout
        yield dict(path=path, commit=ref, bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest()), blob.decode()


def expected_native():
    freeze_1705 = read(PRIOR / "FREEZE.json")
    freeze_1708 = read(ROOT / "results/exacthit57_1708_20261123/FREEZE.json")
    root = next(row for row in freeze_1708["frozen_dependencies"] if row["path"].endswith("eh1708_root.dylib"))
    return {
        "rank.dylib": freeze_1705["native"]["rank.dylib"],
        "deadline.dylib": freeze_1705["native"]["deadline.dylib"],
        NATIVE.name: root,
    }


def freeze():
    import numpy
    import pysolvers
    import scipy
    import px1695_packets as builder
    from sp1710_search import (BRANCH_CAP, BRANCH_PHASE, ROW_BOUND, SHUFFLE_RADIUS_LEVELS,
                               SHUFFLE_RADIUS_SECONDS, SHUFFLE_RANKED_SECONDS, TIMER_RESERVE)

    old = read(PRIOR / "FREEZE.json")
    previous = read(ROOT / "results/exacthit57_1708_20261123/FREEZE.json")
    extra = {"scripts/px1695_packets.py", "scripts/gp1581_sources.py", "scripts/ro1475_sources.py",
             "scripts/hp1668_sources.py", "scripts/px1695_runtime.py", "scripts/nj1606_prepare.py",
             "scripts/dt1568_prepare.py", "scripts/dc1483_lean.py", "scripts/sp1665_checks.py"}
    deps = {row["path"] for row in old["code"].values()}
    deps.update(row["path"] for row in previous["frozen_dependencies"] if row["path"].startswith("scripts/"))
    deps.update(extra)
    deps.update(str(path.relative_to(ROOT)) for path in (ROOT / "scripts").glob("sp1710_*.py"))
    git("fetch", "origin", "main")
    ref = git("rev-parse", "origin/main", capture=True).strip()
    records = filter_paths(ref)
    source_inputs = [spec for spec, _ in git_records(ref, records)]
    native = {name: verify(spec, ASSETS/name) for name, spec in expected_native().items()}
    native.update({name: pin(SEALED/"assets"/name)
                   for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin", "root_export")})
    catalog = LANE1 / "generated/fg1605/sources"
    checkpoint("FREEZE", status="FROZEN_BEFORE_FRESH_GENERATION", cards=43, alphabet=27,
               framing="L1249, independent resets, floor readers, terminal hidden letters",
               matched_controls="Step 1695 suffix shuffle with 185 protected positions and identical crib/root",
               cuts=builder.CUTS_960, source_inputs=source_inputs,
               source_geometry=pin(ROOT/builder.GEOMETRY), source_contract=pin(ROOT/builder.CONTRACT),
               source_catalogue=[pin(catalog / name) for name in ("GUTINDEX.ALL", "nlfcl-fi-vrt.zip",
                                                                  "nlfcl-fi-vrt.zip.md5")],
               source_rule="1695 corpus chooser, first eligible local/public works after identity, alias and "
                           "body hash comparison with the pinned input receipts; 1709/780-letter receipts included",
               source_seed=FRESH_SEED, tags=list(FRESH_TAGS), starts=old["starts"],
               selector=old["selector"], prefix_cache=old["prefix_cache"], engine=old["engine"],
               code=[pin(ROOT / path) for path in sorted(deps)],
               archived_protocols=[pin(PRIOR / "FREEZE.json"),
                                   pin(ROOT / "results/exacthit57_1708_20261123/FREEZE.json")],
               native=native, python=sys.version.split()[0], numpy=numpy.__version__,
               scipy=scipy.__version__, pysolvers=pin(Path(pysolvers.__file__)),
               screen=dict(proposal_cap=PROPOSAL_CAP, primary_plant_cap=PLANT_CAP, fallback_plant_cap=REPAIR_CAP,
                           shuffle_cap=SHUFFLE_CAP, exact_row_bound=ROW_BOUND, branch_cap=BRANCH_CAP,
                           branch_phase=BRANCH_PHASE, radius_levels=SHUFFLE_RADIUS_LEVELS,
                           radius_seconds=SHUFFLE_RADIUS_SECONDS, ranked_seconds=SHUFFLE_RANKED_SECONDS,
                           cutoff_reserve=TIMER_RESERVE, workers=1, child_rss_bytes=5<<30),
               acceptance=dict(min_cases=3, min_letters=1007, text_letters=1027, shuffles_proved_keyless=4,
                               require="All nine messages independently re-encrypt and reverse-replay. "
                                       "Every differing position is certified by the identical whole ciphertext.",
                               caps="Record bounded proofs and caps separately. A legal shuffle key defeats the gate.",
                               sealing="Push input hashes before solve. Push decision hashes before any evaluation.",
                               scheduling="Process proposals and primary trials by EN0, FI0, EN1, FI1; "
                                          "then all shuffles, then fallbacks for unresolved plants."),
               regeneration="Run python -B scripts/sp1710_fresh.py fresh with the retained assets and "
                            "source catalogue. The complete solver task runs with one worker.")
    return FREEZE


def verify_protocol():
    config = read(FREEZE)
    for spec in config["code"]:
        verify(spec)
    for spec in config["native"].values():
        verify(spec)
    return config


def prepare(end):
    import px1695_packets as builder

    config = verify_protocol()
    for target in (EVALUATOR, SOLVER, WORK / "sources"):
        target.mkdir(exist_ok=True)
    EVALUATOR.chmod(0o700)
    for name in ("lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin", "root_export"):
        target = ASSETS / name
        if not target.exists():
            shutil.copy2(SEALED / "assets" / name, target)
        verify(config["native"][name], target)

    builder.ASSETS = ASSETS
    builder.WORK = WORK
    builder.TMP = TMP
    builder.EVALUATOR = EVALUATOR
    builder.CATALOG = LANE1 / "generated/fg1605/sources"
    builder.LABELS = FRESH_LABELS
    builder.SEED = FRESH_SEED
    builder.inputs = lambda tag: tuple(SOLVER / f"sp1710_{tag}.{kind}.json" for kind in ("packet", "root"))
    builder.child = lambda entry,args,label,cap: launch(entry,args,label,cap,end)
    builder.prior_records = lambda: list(git_records(config["source_inputs"][0]["commit"],
                                                      [row["path"] for row in config["source_inputs"]]))
    builder.select_sources(FRESH_LABELS, SOURCE_RECEIPT)
    SOURCE_RECEIPT.chmod(0o600)
    bulk = EVALUATOR / "sp1710_intake.json"
    builder.build(43, SOURCE_RECEIPT, bulk, end, True)
    bundle = read(bulk)
    rows = {}
    for tag, entry in bundle["inputs"].items():
        rows[tag] = {key: value for key, value in entry.items() if key not in ("source", "shuffle")}
        path, root = (ROOT / entry[field]["path"] for field in ("packet","root"))
        verify(entry["packet"], path)
        verify(entry["root"], root)
        if tag.endswith("-shuffle"):
            rows[tag]["shuffle_changed"] = entry["shuffle"]["changed"]
    return checkpoint("SEALED_INPUTS", status="UNOPENED_FOR_SOLVER", inputs=rows,
                      commitments=bundle["answer_commitments"], source_commitment=pin(SOURCE_RECEIPT),
                      protocol=pin(FREEZE), evaluator_intake=pin(bulk))


def select(tag, pair, end):
    from ss1686_moves import prefix_hits

    config, scores, ranked = read(FREEZE), [], []
    packet = read(pair[0])
    for index, spec in enumerate(config["starts"]):
        if end - awake() < 4:
            break
        path = output(f"{tag}.start-{index:02d}")
        timing = launch("sp1710_worker.py", ("start", *pair, FREEZE, path, index),
                        f"{tag}-start-{index:02d}", PROPOSAL_CAP, end)
        row = dict(index=index, timing=timing)
        if good(timing):
            value = read(path)
            hits = prefix_hits(packet, value)
            assert hits == value["prefix_hits"]
            loss = value["stats"]["best_surrogate_loss"]
            ranked.append((-hits, loss, index, path))
            row.update(prefix_hits=hits, loss=loss, iterations=value["stats"]["iterations"])
        scores.append(row)
    complete = len(scores) == len(config["starts"])
    receipt = dict(attempted=len(scores), complete=complete, scores=scores, proposal=None)
    if not ranked or not complete:
        return receipt
    _, _, index, selected = min(ranked)
    guess = read(selected)
    first = make_first(guess, selected.with_suffix(".npz"), output(f"{tag}.first"),
                       selected_start=index)
    return receipt | dict(index=index, proposal=pin(selected), first=pin(first),
                          prefix_hits=guess["prefix_hits"])


def primary(tag, pair, selected, end):
    raw_path = output(f"{tag}.primary")
    cap = min(PLANT_CAP, end-awake()-1)
    args = lambda invoked: ("archive", *pair, ROOT/selected["proposal"]["path"], raw_path,
                             invoked, cap, os.getpid())
    timing = launch("sp1710_worker.py", args, f"{tag}-primary", cap, end)
    raw = read(raw_path) or {}
    status = raw.get("status", "ERROR")
    if timing["watchdog"] == "time" and status != "REPLAY":
        status = "TIME_CAP"
    if not good(timing) and timing["watchdog"] != "time":
        status = "ERROR"
    return dict(status=status, timing=timing, raw=pin(raw_path) if raw_path.exists() else None,
                replay=raw.get("physical"), expected_cap=PLANT_CAP)


def seal_decisions(end, intake):
    pairs = {tag: tuple(ROOT / row[field]["path"] for field in ("packet", "root"))
             for tag, row in intake["inputs"].items()}
    decisions = {}
    for tag in FRESH_TAGS:
        if end-awake() < 4:
            break
        selection = select(tag, pairs[tag], end)
        decisions[tag] = dict(selection=selection)
        if selection["proposal"] is not None and end-awake() >= 4:
            decisions[tag]["primary"] = primary(tag, pairs[tag], selection, end)
        checkpoint("SEALED_PROGRESS", status="SOLVER_ONLY", cases=decisions)
    for tag in FRESH_TAGS:
        null = tag+"-shuffle"
        selection = decisions.get(tag, {}).get("selection", {})
        if end-awake() >= 4 and selection.get("first"):
            assert read(pairs[null][0])["crib"] == read(pairs[tag][0])["crib"]
            from ss1686_moves import adapter

            assert adapter(read(pairs[null][0])) == adapter(read(pairs[tag][0]))
            assert pin(pairs[null][1])["sha256"] == pin(pairs[tag][1])["sha256"]
            decisions[null] = run_proof(null, "shuffle", f"{null}.proof", SHUFFLE_CAP, end,
                                        pair=pairs[null], first=ROOT/selection["first"]["path"])
            checkpoint("SEALED_PROGRESS", status="SOLVER_ONLY", cases=decisions)
    for tag in FRESH_TAGS:
        case = decisions.get(tag, {})
        selection = case.get("selection", {})
        if (case.get("primary", {}).get("status") in ("TIME_CAP", "ERROR") and selection.get("first")
                and end - awake() >= 4):
            case["repair"] = run_proof(tag, "repair", f"{tag}.repair", REPAIR_CAP, end,
                                       pair=pairs[tag], first=ROOT/selection["first"]["path"])
            checkpoint("SEALED_PROGRESS", status="SOLVER_ONLY", cases=decisions)
    return checkpoint("SEALED_DECISIONS", status="SEALED_BEFORE_EVALUATION", cases=decisions,
                      inputs=pin(PACKETS), protocol=pin(FREEZE))


def grade_sealed(intake, sealed):
    from nj1606_common import grade

    graded = {}
    for tag in FRESH_TAGS:
        case = sealed["cases"].get(tag, {})
        primary, repair = case.get("primary", {}), case.get("repair", {})
        if primary.get("status") == "REPLAY":
            source = read(ROOT/verify(primary["raw"])["path"])
            key = source["certificate"]["witness"]
        elif repair.get("status") == "LEGAL_KEY":
            key = read(ROOT/verify(repair["raw"])["path"])["key"]
        else:
            continue
        packet = read(ROOT/verify(intake["inputs"][tag]["packet"])["path"])
        planted = read(ROOT/verify(intake["commitments"][tag])["path"])
        score = grade(packet, planted, key, "L1249")
        graded[tag] = {x: score[x] for x in ("correct","total","hidden_correct","hidden",
                                             "ciphertext_equivalent","residuals","text_sha256")}
    good_reads = sum(row["correct"] >= 1007 and row["ciphertext_equivalent"] for row in graded.values())
    shuffles = {f"{tag}-shuffle": sealed["cases"].get(f"{tag}-shuffle", {}).get("status","UNRUN")
                for tag in FRESH_TAGS}
    passed = (good_reads >= 3 and all(status == "PROVED_KEYLESS" for status in shuffles.values())
              and read(OUT / "STAGE1.json")["status"] != "LEGAL_SHUFFLE_KEY")
    return checkpoint("STAGE3", status="PASS" if passed else "DID_NOT_PASS",
                      grades=graded, qualifying=good_reads, shuffles=shuffles,
                      evaluator_still_closed=[tag for tag in FRESH_TAGS if tag not in graded])


def fresh():
    stage(3, max(95, remaining()-90))
    entered = remaining()
    if not FREEZE.exists():
        freeze()
    owned = sorted((ROOT / "scripts").glob("sp1710_*.py"))
    core_receipts = [p for p in OUT.glob("*.json") if p.name != "SEALED_PROGRESS.json"]
    freeze_commit = push([*owned, *sorted(core_receipts), WORK/".gitignore"],
                         "Freeze the 43-card hidden-letter proof and repair pipeline")
    checkpoint("FREEZE_PUSH", status="PUSHED", commit=freeze_commit)
    if entered < FRESH_ELIGIBILITY:
        checkpoint("STAGE3", status="DEFERRED_UNGENERATED_TIME_LIMIT", entered_seconds=entered,
                   minimum_seconds=FRESH_ELIGIBILITY, deferred_tags=list(FRESH_TAGS))
        return
    end = awake() + remaining() - CLOSEOUT_RESERVE
    intake = prepare(end)
    intake_commit = push([PACKETS], "Seal fresh 43-card puzzle input hashes")
    checkpoint("INPUT_PUSH", status="PUSHED", commit=intake_commit)
    sealed = seal_decisions(end, intake)
    decision_commit = push([OUT/"SEALED_DECISIONS.json"], "Seal blind 43-card puzzle decisions")
    checkpoint("DECISION_PUSH", status="PUSHED", inputs_commit=intake_commit, commit=decision_commit)
    grade_sealed(intake, sealed)


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["fresh"]:
        fresh()
    else:
        raise ValueError(sys.argv[1:])
