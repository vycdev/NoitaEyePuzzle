"""Run the timed, synthetic 30-card family F reader-withheld trial."""
from collections import Counter
from difflib import unified_diff
from importlib.metadata import version
from pathlib import Path
from random import Random
import subprocess
import sys

import numpy as np

import ro30_1492_pipeline as pipe
from cl1466_checks import toy_root
from ds1484_packets import decrypt, replay
from lb1394_common import LENGTHS, PREFIXES
from ro30_1492_plants import HIST, PILOT, PILOT_SEED, archive_packet, manifest_pilot, pack, public_model
from ro30_1492_family import family
from ro30_1492_sources import select_recent_gutenberg
from ro30_1492_watch import GIB, OUT, PYTHON, WORK, awake, checkpoint, pin, read, remaining, setup, supervise, write
from sc1409_replay_io import Case

BASE = WORK / "baseline"
CHECKS = Path("scripts/ro30_1492_checks.py")
REVISION = "b06879a83b24d2484e07ba5718fd71852a42fd75"
SUPPLEMENT_BLOB = "14fd407e69efec990d92c446eb9cc93b7da5e1bc"
UPSTREAM = "results/eagersuffix30_1487_20261120"
MARKERS = ("engine", "run", "checks", "watch")
BASELINE = {
    "scripts/es1487_engine.py": "d47fd4afd91408affa7db5eb3c682461ab9d20ee",
    "scripts/es1487_run.py": "eb96e2210bfae0a8be089504a8cd6d019b37fe3a",
    "scripts/es1487_checks.py": "27617ad4ba03722e937bd57484e66512a6aed63d",
    "scripts/es1487_watch.py": "c4334d305ce7971c0f7500d10ec6deb96bd57acd",
    f"{UPSTREAM}/PINS.json": "fbbf9dbdd5225a175be189b5493ccdd85ddf4427",
    f"{UPSTREAM}/SIZE.json": "bdbeecf2156048b36f5f454c48782f289fed4aae",
    f"{UPSTREAM}/STAGE0.json": "84105fde496d63edb5efd4d82da48b834d7176d0",
}
ARCHIVE_MINIMUM = 30
ARCHIVE_LIMIT = 30
ARCHIVE_CAP = 1200


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=90).strip()


def published(path):
    data = subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=90)
    assert data == path.read_bytes(), path
    return git("log", "-1", "--format=%H", "origin/main", "--", str(path))


def baseline_pins():
    records = {}
    for origin, blob in BASELINE.items():
        path = BASE / Path(origin).name
        assert git("hash-object", str(path)) == blob
        records[origin] = dict(pin(path), git_blob=blob)
    records["revision"] = REVISION
    return records


def patch():
    destination = OUT / "PORT.patch"
    with destination.open("w") as stream:
        for part in MARKERS:
            old = BASE / f"es1487_{part}.py"
            new = Path(f"scripts/ro30_1492_{part}.py")
            stream.writelines(unified_diff(old.read_text().splitlines(keepends=True),
                                           new.read_text().splitlines(keepends=True),
                                           f"{REVISION}:scripts/{old.name}", str(new), n=0))
    return pin(destination)


def job_result(tag, mode, cap, *args):
    output = ((WORK / "outputs") / f"{tag}.json").resolve()
    timing = yield pipe.job(tag, cap, PYTHON, "-B", CHECKS, mode, output, *args)
    assert timing["reaped"] and timing["watchdog"] is None, (tag, timing["watchdog"])
    summary = read(output)
    return dict(summary, timing=timing)


def parallel(lanes):
    return supervise(**{f"lane{i}": queue for i, queue in enumerate(lanes)})


def run_tasks(tasks):
    def lane(items):
        result = {}
        for name, child in items:
            result[name] = yield from child
        return result
    if not tasks:
        return {}
    partitions = [tasks[i::2] for i in range(min(len(tasks), 2))]
    return {key: value for group in parallel([lane(items) for items in partitions]).values()
            for key, value in group.items()}


def layout_menu():
    return {row["id"]: row for row in read(OUT / "FAMILY.json")["layouts"]}


def as_case(data, layout):
    return pipe.clamped(Case(**(data | {field: dict(data[field]) for field in ("moves", "names")})), layout)


def root_for(case, directory, label):
    packet, root, job = pipe.root_job(case, directory, f"{label}_root")
    timing = yield job
    assert pipe.verdict(root, timing) == "ROOT_COMPLETE", (label, timing)
    masks = read(root)["root_domains"]
    assert all(0 < mask < 1 << case.n for mask in masks)
    return packet, root, dict(timing=timing, sum_support=sum(mask.bit_count() for mask in masks))


def controls(menu):
    # Size shells preserve the inherited opening and message geometry.
    generator = public_model()
    rng = Random(14920030)
    body = " ".join("".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=rng.randrange(2, 10)))
                    for _ in range(400))
    text, _ = generator["source"](body, 14920031)
    folder = WORK / "inputs/sizing"
    folder.mkdir(exist_ok=True)
    answers = WORK / "answers/sizing"
    answers.mkdir(exist_ok=True)
    tags = {}
    for i, name in enumerate(read(OUT / "FAMILY.json")["legal"]):
        layout = menu[name]
        data, key, _ = pack(30, "en", layout["readers"], text, 14920032+i)
        answer = answers / f"{name}.json"
        write(answer, key)
        tags[name] = as_case(data, layout), answer, folder / name
    return tags


def preflight():
    clock = checkpoint("STAGE0_START", status="PREPARING", family_commit=published(OUT/"FAMILY.json"))
    assets = pipe.assets()
    write(OUT / "ASSETS.json", assets)
    menu = layout_menu()
    inputs = controls(menu)
    roots = run_tasks([(name, root_for(case, directory, f"size_{name}"))
                       for name, (case, _, directory) in inputs.items()])
    # Reachable mask cells give a support-based ordering before count builds.
    ordered = sorted(roots, key=lambda name: -roots[name][2]["sum_support"])
    sizes = {}
    for name in ordered:
        packet, root, _ = roots[name]
        sizes[name] = run_tasks([(name, job_result(f"size_{name}", "estimate", 180, packet, root))])[name]
    largest = max(sizes, key=lambda name: sizes[name]["cnf"]["clauses"])
    rate = read(BASE / "SIZE.json")["historical_peak_bytes_per_clause"]
    estimate = round(sizes[largest]["cnf"]["clauses"]*rate)
    checkpoint("SIZE", status="PASS" if estimate <= 3.5*GIB else "MEMORY_PREFLIGHT_STOP",
               order=ordered, largest=largest, estimated_search_peak_bytes=estimate,
               historical_peak_bytes_per_clause=rate, maximum_allowed_bytes=int(3.5*GIB), formulas=sizes,
               roots={name: dict(packet=pin(p), root=pin(r), **info) for name, (p,r,info) in roots.items()})
    if estimate > 3.5*GIB:
        checkpoint("STAGE0", status="MEMORY_PREFLIGHT_STOP", start=clock)
        return
    correctness(menu, inputs, roots)


def wrong_layout_case(menu):
    true, false = (menu[name] for name in ("floor-00", "stride-01"))
    true_readers, false_readers = true["readers"], false["readers"]
    letter = next(x for x, site in enumerate(true_readers) if site not in false_readers)
    text = [[0]*k + [letter, *([0]*(length-k-1))] for length, k in zip(LENGTHS, PREFIXES, strict=True)]
    data, key, _ = pack(30, "en", true_readers, text, 149208830)
    a, b = (as_case(data, layout) for layout in (true, false))
    prefix = pipe.prefix_case(b)
    assert all(line[:30] == [key["q"][(t % 30)] for t in range(30)] for line in prefix.ciphertext)
    assert false_readers[0] == true_readers[0] == 0
    # The first row is structural and a full turn of zero reads fixes q.
    # The first hidden glyph then has exactly one location, a hole in b.
    for cipher, k in zip(b.ciphertext, PREFIXES, strict=True):
        assert key["q"].index(cipher[k]) == (k + true_readers[letter]) % b.n
    location = true_readers[letter]
    assert location not in false_readers
    target = WORK / "answers/sizing/wrong_layout.json"
    write(target, key)
    return a, b, target, dict(known_reads=449, first_hidden_location=location,
                             actual=true["id"], alternative=false["id"])


def paired_layout_control(menu):
    a, b, answer, metadata = wrong_layout_case(menu)
    folder = WORK / "inputs/sizing"
    result = {}
    for (label, case, mode) in (("correct", a, "witness"), ("wrong", b, "wrong_layout")):
        packet, root, timing = yield from root_for(case, folder / f"wrong_layout_{label}", f"layout_{label}")
        result[label] = dict((yield from job_result(f"layout_{label}", mode, 180, packet, root, answer)),
                             root_timing=timing["timing"])
    return dict(metadata, **result)


def archive_control():
    regenerated, layout, answer, seals = archive_packet()
    raw = read(regenerated)
    case = Case(**(raw | {field: dict(raw[field]) for field in ("names", "moves")}))
    directory = WORK / "inputs/archive1475"
    scan_path = directory / "refute/scan.json"
    if scan_path.is_file():
        scanned = read(scan_path)
    else:
        scanned = yield from pipe.refute(case, [layout], directory / "refute", "archive1475")
    assert scanned["survivors"] == [layout["id"]] and scanned["rows"][0]["status"] == "ROOT_COMPLETE"
    native = directory / "replay/native.json"
    saved = read(native) if native.is_file() else {}
    if len(saved.get("certificates", ())) >= ARCHIVE_MINIMUM:
        # An independent control triggered supervisor cleanup after this
        # snapshot. The child was reaped. Keep the timed certificates.
        timing = dict(reaped=True, budget_seconds=ARCHIVE_CAP, watchdog="supervisor_cleanup",
                      last_snapshot_awake_seconds=saved["elapsed"]+saved["solver_startup_seconds"],
                      last_snapshot_peak_rss_bytes=saved["peak_rss_bytes"], planned_text_limit=300)
    else:
        legacy = pipe.ROOT / "scripts/cl1466_engine.py"
        result = yield from pipe.search(case, layout, directory / "replay", "archive1475", engine=legacy,
                                        limit=ARCHIVE_LIMIT, cap=ARCHIVE_CAP)
        timing = result["timing"]
    records = pipe.accepted(native, timing)[1]
    assert len(records) >= ARCHIVE_MINIMUM
    expected = read(HIST / "STAGE2.json")["cases"]["en1"]["union"]
    anchors = {}
    for selector in ("C2", "C1"):
        row = expected[selector]
        rank = row["layout_rank"]
        if len(records) >= rank:
            assert records[rank-1]["text_sha256"] == row["text_sha256"], (selector, rank)
            anchors[selector] = dict(rank=rank, text_sha256=row["text_sha256"])
    assert "C2" in anchors
    # Audit at least 30 actual keys against the same root clauses and all nine reads.
    folder = directory / "refute" / layout["id"]
    audited = yield from job_result("archive1475_audit", "archive", 240, directory/"replay/packet.json",
                                   folder/"prop.json", native, ARCHIVE_MINIMUM)
    assert audited["checked"] == ARCHIVE_MINIMUM
    return dict(audited, regenerated=len(records), anchors=anchors, replay_timing=timing,
                historical_input=seals["input"], historical_answer_sha256=seals["answer_sha256"],
                historical_output=read(HIST/"OUTPUT_SEAL.json")["cases"]["en1"]["layouts"][layout["id"]]["native"],
                regenerated_input=pin(regenerated), refuter=scanned["rows"][0],
                provenance="Deterministic replay of the published 1475 packet and enumeration, with rank anchors. Original timing-bearing bulk was not read.")


def correctness(menu, inputs, roots):
    partial = WORK/"outputs/stage0_partial.json"
    saved = read(partial) if partial.exists() else {}
    checkpoint("STAGE0_COUNTS_DONE", status="CHECKING_TOYS_AND_WITNESSES", already_checked=list(saved))
    cases = [(f"toy_{n}_{i}", job_result(f"toy_{n}_{i}", "toy", 180, n, i))
             for n in (7, 9) for i in range(6)]
    witness = [(name, job_result(f"witness_{name}", "witness", 180, roots[name][0], roots[name][1], answer))
               for name, (_, answer, _) in inputs.items()]
    alternate = job_result("wrong_row", "wrong_row", 240,
                           WORK/"inputs/sizing/wrong_layout_correct/packet.json",
                           WORK/"answers/sizing/wrong_layout.json")

    def first():
        results = saved.copy()
        for tag, child in (*cases, *witness, ("wrong_layout", paired_layout_control(menu)), ("wrong_row", alternate)):
            if tag in results:
                continue
            print("Stage 0", tag, flush=True)
            results[tag] = yield from child
            write(partial, results)
        return results

    result = parallel([first(), archive_control()])
    checkpoint("STAGE0", status="PASS", toys={name: value for name, value in result["lane0"].items()
                                               if name.startswith("toy_")},
               supplied_keys={name: result["lane0"][name] for name in inputs},
               wrong_layout=result["lane0"]["wrong_layout"], wrong_row=result["lane0"]["wrong_row"],
               archive=result["lane1"], compiled_engine=baseline_pins())


def resume_correctness():
    size = read(OUT / "SIZE.json")
    assert size["status"] == "PASS"
    if not (OUT/"STAGE0_PORT_REPLAY.json").exists():
        unchanged = {}
        for name in size["order"]:
            info = size["roots"][name]
            result = run_tasks([(name, job_result(f"size_parity_{name}", "estimate", 180,
                                                  info["packet"]["path"], info["root"]["path"]))])[name]
            assert all(result[k] == size["formulas"][name][k] for k in ("cnf", "families", "topology"))
            unchanged[name] = result
        checkpoint("STAGE0_PORT_REPLAY", status="PASS", exact_count_parity=unchanged,
                   corrective_change="After a required read has no available site, the E+P port can complete an already contradictory formula without calling the empty routing mux.")
    roots = {name: (Path(row["packet"]["path"]), Path(row["root"]["path"]), row)
             for name, row in size["roots"].items()}
    menu = layout_menu()
    correctness(menu, controls(menu), roots)



def native_toys():
    """Complete the toy parity check at the native refuter boundary."""
    stage = read(OUT / "STAGE0.json")
    checkpoint("STAGE0_NATIVE_TOYS_START", status="CHECKING")
    todo = []
    for label, evidence in stage["toys"].items():
        n, t = evidence["cards"], evidence["toy"]
        expected = {name for name, count in evidence["layouts"].items()
                    if isinstance(count, int) and count > 0}

        def scan(name, cards, trial, legal):
            result = yield from job_result(f"{name}_packet", "toy_input", 90, cards, trial)
            raw = {field: result[field] for field in ("n", "a", "names", "moves", "ciphertext", "crib", "lm", "source_model")}
            for field in ("names", "moves"):
                raw[field] = {int(key): value for key, value in raw[field].items()}
            layouts, _ = family(cards, raw["a"])
            traces = yield from pipe.refute(Case(**raw), layouts, WORK/"inputs/toy_prop"/name, f"{name}_native")
            if not legal <= set(traces["survivors"]):
                raise AssertionError((name, legal, traces["survivors"]))
            return dict(survivors=traces["survivors"], valid_layouts=sorted(legal), checked=len(layouts),
                        receipt=pin(WORK/"inputs/toy_prop"/name/"scan.json"), seconds=traces["seconds"])

        todo.append((label, scan(label, n, t, expected)))
    checkpoint("STAGE0_NATIVE_TOYS", status="PASS", cases=run_tasks(todo))

def reserve():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("SOURCES_START", status="CHECKING_ALIASES")
    write(OUT / "SOURCES.json", select_recent_gutenberg(PILOT))


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "STAGE0_NATIVE_TOYS.json")["status"] == "PASS"
    assert "scripts/es1487_*" in read(OUT / "SOURCES.json")["exclusions"]
    copied = baseline_pins()
    files = [pin(path) for path in sorted(Path("scripts").glob("ro30_1492_*.py"))]
    upstream_files = [item for item in read(BASE / "PINS.json")["files"] if item["path"].startswith("scripts/")]
    for item in upstream_files:
        pipe.checked(item)
    # The E+P supplement was imported dynamically by the frozen engine.
    supplement = Path("scripts/w4r1482_paths.py")
    saved_supplement = BASE / supplement.name
    assert git("hash-object", str(saved_supplement)) == SUPPLEMENT_BLOB
    assert saved_supplement.read_bytes() == supplement.read_bytes()
    upstream_files.append(dict(pin(supplement), git_blob=SUPPLEMENT_BLOB))
    refuter = ["ro1475_pipeline.py", "ro1475_sources.py", "lf1458_refute.py", "rs1455_solve.py",
               "rs1455_model.py", "ro1475_grade.py", "ps1472_pool.py", "ps1472_selector.py",
               "fg1389_run.py", "fg1412_sources.py", "lf1458_family.py", "sg1470_packets.py"]
    checkpoint("FREEZE", status="FROZEN", upstream=copied, engine_dependencies=upstream_files,
               refuter_and_pipeline=[pin(Path("scripts") / name) for name in refuter],
               files=files, patch=patch(), assets=pin(OUT / "ASSETS.json"),
               family=pin(OUT/"FAMILY.json"), stage0=pin(OUT/"STAGE0.json"), sources=pin(OUT/"SOURCES.json"),
               native_toys=pin(OUT/"STAGE0_NATIVE_TOYS.json"),
               selection_pins=[pin(Path(name)) for name in (
                   "results/poolsel_1472_20261119/C2_FREEZE.json",
                   "results/guard38_1404_20261118/GUARD_THRESHOLDS.json")],
               versions=dict(python=sys.version.split()[0], python_sat=version("python-sat"), numpy=version("numpy")),
               framing=dict(law="L1249", alphabet=27, cards=30, lengths=LENGTHS, known=PREFIXES,
                            known_characters=449, total=1027),
               budget=dict(per_layout_seconds=pipe.CAP, root_seconds=90, text_cap=pipe.LIMIT,
                           prop_seconds=pipe.PROP_CAP, clause_seconds=pipe.CLAUSE_CAP,
                           pilot_stage_seconds=3000, workers=2, per_child_limit=4*GIB, disk_floor=6*GIB),
               pilot=dict(seed=PILOT_SEED, order=PILOT, layouts="Sample both non-default layouts without replacement",
                          continuation="Both true layouts survive and at least one C1 or C2 return is >=1007",
                          sources="Fresh distinct public works chosen by the pinned alias audit"),
               panel=dict(primary="C1", secondary="C2", target="3/4 >=1007 under C1 with silent suffix shuffle",
                          layouts="Four distinct legal layouts without replacement in FAMILY.json order",
                          control="Parent en0 suffix independently permuted within each message with the frozen 1475 rule",
                          feasible=read(OUT/"FAMILY.json")["dev_four_distinct_possible"]),
               equivalence="Every returned key independently reproduces each of the nine full ciphertexts.",
               synthetic_only=True)


def pilot():
    started = awake()
    deadline = started + 3000
    release = published(OUT / "FREEZE.json")
    config = read(OUT/"FREEZE.json")
    assert read(OUT/"STAGE0.json")["status"] == "PASS"
    for item in (*config["files"], *config["engine_dependencies"], *config["refuter_and_pipeline"],
                 *config["selection_pins"], config["patch"], config["assets"], config["family"], config["stage0"], config["native_toys"], config["sources"]):
        pipe.checked(item)
    checkpoint("STAGE1_START", status="RUNNING", freeze_commit=release, maximum_awake_seconds=3000)
    menu = layout_menu()
    plan = manifest_pilot(menu)
    data = {tag: pipe.withheld(WORK / "inputs/pilot" / f"{tag}.json") for tag in PILOT}
    answers = {tag: WORK / "answers/pilot" / f"{tag}.json" for tag in PILOT}
    truth = {tag: read(path) for tag, path in answers.items()}

    def pilot_checks(tag):
        case = pipe.clamped(data[tag], menu[truth[tag]["layout"]])
        packet, root, limits = yield from root_for(case, WORK/"inputs/pilot_checks"/tag, f"pilot_{tag}_truth")
        key_path = answers[tag].with_suffix(".key.json")
        write(key_path, truth[tag]["answer"])
        item = yield from job_result(f"pilot_{tag}_truth", "witness", 180, packet, root, key_path)
        return dict(item, root=limits)

    scans = run_tasks([(tag, pipe.refute(data[tag], list(menu.values()),
                                        WORK/"inputs/pilot_refute"/tag, f"pilot_{tag}")) for tag in PILOT])
    checkpoint("STAGE1_REFUTE", status="REAPED", cases=scans)
    supplied_keys = run_tasks([(tag, pilot_checks(tag)) for tag in PILOT])
    checkpoint("STAGE1_WITNESSES", status="PASS", cases=supplied_keys)
    searches = {tag: {} for tag in PILOT}
    omitted = {tag: [] for tag in PILOT}
    queue = [(tag, name) for i in range(max(len(v["survivors"]) for v in scans.values()))
             for tag in PILOT for name in scans[tag]["survivors"][i:i+1]]
    while queue:
        if min(deadline - awake(), remaining()-180) < pipe.CAP + 90:
            for tag, name in queue:
                omitted[tag].append(name)
            break
        batch, queue = queue[:2], queue[2:]
        jobs = []
        for tag, name in batch:
            where = WORK/"inputs/pilot_search"/tag/name
            jobs.append(((tag, name), pipe.search(data[tag], menu[name], where, f"pilot_{tag}_{name}")))
        for (tag, name), item in run_tasks(jobs).items():
            searches[tag][name] = item
            print(tag, name, item["state"], item["certificates"], flush=True)
        write(WORK/"outputs/pilot_searches.json", searches)

    cases = {}
    threshold = pipe.MINIMUM
    for tag in PILOT:
        layout = truth[tag]["layout"]
        case = pipe.clamped(data[tag], menu[layout])
        text = np.frombuffer(replay(case.packet(), truth[tag]["answer"]), dtype=np.uint8)
        pools, combined = pipe.pools(data[tag], menu, searches[tag])
        union = pipe.score(combined, text)
        grades = {name: pipe.score(pool, text) for name, pool in pools.items()}
        cuts = Counter(row["layer"] for row in scans[tag]["rows"] if row["status"] == "UNSAT")
        cases[tag] = dict(true_layout=layout, true_survived=layout in scans[tag]["survivors"],
                          layout_survivors=scans[tag]["survivors"], refuter_seconds=scans[tag]["seconds"],
                          refuter_cuts=dict(cuts), searches=searches[tag], omissions=omitted[tag],
                          union=union, by_layout=grades,
                          reencrypted_certificates=sum(len(pool.records) for pool in pools.values()),
                          input=pin(WORK/"inputs/pilot"/f"{tag}.json"))
    eligibility = all(row["true_survived"] for row in cases.values())
    passes = {selector: sum(bool(row["union"][selector] and row["union"][selector]["correct"] >= threshold)
                            for row in cases.values()) for selector in ("C1", "C2")}
    advance = eligibility and any(passes.values()) and not any(omitted.values())
    checkpoint("STAGE1", status="ADVANCE" if advance else "STOP", cases=cases, passes=passes,
               sources=pin(OUT/"SOURCES.json"), plan=plan, stage_seconds=awake()-started,
               complete=not any(omitted.values()), freeze_commit=release)
    stages_after_pilot(advance)


def stages_after_pilot(advance):
    family = read(OUT / "FAMILY.json")
    assert not family["dev_four_distinct_possible"]
    checkpoint("STAGE2", status="BLOCKED" if advance else "PILOT_STOP",
               legal_layouts=family["legal"], distinct_required=4, generated=0, searched=0,
               blocker="Three legal family F coordinate sets at 30 cards. Multiple offset aliases have identical coordinates.",
               supplied_layout_comparison="No development plants generated.",
               suffix_shuffle="No development shuffle generated.")
    checkpoint("STAGE3", status="STAGE2_PASS_REQUIRED", generated=0, searched=0,
               handoff_required=False)


if __name__ == "__main__":
    setup()
    operation = {"preflight": preflight, "resume": resume_correctness, "native-toys": native_toys, "reserve": reserve, "freeze": freeze, "pilot": pilot}[sys.argv[1]]
    operation()
