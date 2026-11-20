"""Reserve, seal, search and grade the German and Swedish synthetic panels."""
from dataclasses import replace
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

from pb1507_run import (
    MINIMUM, OUT, PYTHON, ROOT, SCRIPTS, WORK, awake, checkpoint, child, clean, headroom,
    pin, read, remaining, verify, write,
)

from cl1466_engine import LayoutCase, load_case
from ds1484_packets import replay
from fg1389_run import match_null, model_source
from fg1389_sources import descriptors, evidence_record
from fg1412_sources import source_inventory as inherited_inventory
from lf1458_family import make_context
from lo1505_common import FLOOR, LanguageScore, agreement, decoded, eligible, merge
import lo1505_plants as sources
from pf1474_panel import aliases
from pf1474_select import save_case
from pb1507_archive import EAGER, ENGINE, LANGOFF, PROOFSEL, SAMPLER, grade_decision, proof_root, search_root
from pb1507_select import Proofs, cert, orders, root_export

PLANTS = ("p0", "p1", "p2", "p3")
CASE_ORDER = ("shuffle", *PLANTS)
METHODS = ("P-U", "P-A", "P-D")
SOLVER = WORK / "solver"
EVALUATOR = WORK / "evaluator"
PLAN = OUT / "STAGE2_PLAN.json"
INTAKE = OUT / "STAGE2_INPUTS.json"
SEARCH = OUT / "STAGE2_POOLS.json"
OUTPUTS = OUT / "STAGE2_DECISIONS.json"
ARCHIVE = OUT / "STAGE1.json"
BOOKS = (
    (46411, "German", "Die Chronik der Sperlingsgasse", "Wilhelm Raabe",
     ("The Chronicle of Sparrow Lane", "The Chronicle of Sparrow Alley", "Jakob Corvinus")),
    (30078, "Swedish", "Hemsöborna", "August Strindberg",
     ("The People of Hemsö", "Hemsöläiset", "Hemsöborna och Skärkarlsliv", "PG:30080")),
    (30097, "German", "Erinnerungen", "Ludwig Thoma", ("Ludwig Thomas Erinnerungen", "Ludwig Thoma's Reminiscences")),
    (10117, "Swedish", "Den siste Atenaren", "Viktor Rydberg",
     ("Den siste Athenaren", "The Last Athenian", "Viimeinen ateenalainen")),
)
ALTERNATES = (
    (45798, "German", "Die Judenbuche", "Annette von Droste-Hülshoff",
     ("Ein Sittengemälde aus dem gebirgichten Westfalen", "The Jew's Beech")),
    (14670, "Swedish", "Det går an", "Carl Jonas Love Almqvist",
     ("Sara Widebeck", "Sara Videbeck", "C. J. L. Almqvist")),
)
DEPENDENCIES = (
    "es1487_engine", "dc1483_lean", "w4r1482_paths", "cl1466_engine", "cs1464_engine",
    "cg1426_pool", "sc1409_replay_sat", "sc1409_sat", "sc1409_replay_io", "ds1484_packets",
    "ds1484_watch", "nm1399_run", "lb1394_common", "cn1420_run",
)
FORBIDDEN = ("pin1503", "pinsolve38", "ro25b_1506", "readersoff25b", "longjob", "long-job", "scratch")
METADATA = (
    "SOURCE_RESERVATION", "BOOK_RESERVATION", "SOURCES", "FRESH_SOURCES", "FRESH_CHOICE",
    "USED_WORKS", "S_FREEZE", "FRESH_SOURCE_SELECTION", "CALIBRATION_SOURCES",
    "SOURCE_REGISTRY", "CORPORA", "PANEL_PLAN", "FRESH_PLAN", "GATE_FREEZE",
)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


def committed(path):
    path = Path(path).relative_to(ROOT)
    assert git("show", f"HEAD:{path}") == path.read_bytes(), f"Seal {path} in Git first"


def elapsed_deadline():
    start = read(OUT / "STAGE2_START.json")["awake_anchor"]
    return min(start + 7200, awake() + remaining() - 160)


def fresh_time(seconds):
    headroom(seconds+160)
    if elapsed_deadline() - awake() < seconds:
        raise TimeoutError(f"Stage 2 has {elapsed_deadline()-awake():.1f} awake seconds left")


def freeze():
    headroom(120)
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS" and stage["search_reads_language_assets"] is False
    protocol_code = [pin(src) for src in sorted(SCRIPTS.glob("pb1507_*.py"))]
    const_inputs = [
        PROOFSEL / "FREEZE.json", PROOFSEL / "PINS.json", LANGOFF / "FREEZE.json",
        LANGOFF / "STAGE1.json", EAGER / "GATE_FREEZE.json", SAMPLER,
        ROOT / "results/known25_1493_20261120/FREEZE.json",
        ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json", OUT / "STAGE0.json",
    ]
    inputs = [*map(pin, const_inputs), *stage["code"], *stage["assets"], stage["proof_root"], stage["search_root"]]
    deps = [pin(SCRIPTS / (mod + ".py")) for mod in DEPENDENCIES]
    checkpoint(
        "FREEZE", status="FROZEN", protocol_code=protocol_code, inputs=inputs, solver_dependencies=deps,
        versions=dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy")),
        proof="Pinned 1474 full-eager compact SAT at hidden Hamming distance >20. A legal witness "
              "and completed UNSAT alone accept. Pool witnesses must re-encrypt. Timeout abstains.",
        legal="L1249, identity update for symbol 0, supplied readers and all packet cribs/supplied components.",
        archive=dict(order="Step 1505 distinct views. First view of each ciphertext/truth pair in "
                           "inherited order, seven shuffles, then remaining distinct views.",
                     continued_after_sat_cap="Pool refutations and reusable exact results still count.",
                     inputs="All physically verified eligible raw certificates; supplied 1505 C1 choice "
                           "is replayed as the first P-C1 nominee if present. No historical watchdog-C1 admission "
                            "filters the raw ranking/evidence pool.",
                     removed="Discard every text matching 1007+ planted positions, before ordering/refuting.",
                     distance_cache="Exact SAT/UNSAT reused within identical hard packets across views. "
                                    "Timeout shared only within one full, removed, or null view.",
                     max_view_s=900, max_stage_s=4500, max_sat_s=3600, max_query_s=300,
                     card_counts=[29, 30, 31], continuation="No wrong pick and at least one 7/16 "
                            "supplied-C1-correct archive view retained by any rule."),
        rules={
            "P-C1": "Supplied C1 choice first where published, then supplied five-gram leaders; three distinct total.",
            "P-A": "Top three by frozen hidden-position English and Finnish five-grams, alternate EN first, deduplicate.",
            "P-D": "First three in ascending sum of Hamming distances to all distinct pool texts.",
            "P-U": "Alternate P-D and P-A with P-D first, deduplicate, first six. Primary on fresh plants.",
            "ties": "Original pool encounter order. Try candidates until first proof, else abstain.",
        },
        fresh=dict(cards=29, law="L1249", known=449, framing=read(SAMPLER)["framing"], sampler="1498 FRESH_PLAN "
                   "implementation: 1412 source law with fixed 7/16 prefixes and lf1458 floor-reader keygen.",
                   proposed_books=BOOKS, alternate_books=ALTERNATES, order=CASE_ORDER,
                   search_s_per_case=900, proof_s_per_case=900,
                   max_query_s=300, root_s=60, max_texts=400,
                   language_assets="One 900s E+P run. E+P does not open either language asset. Native root "
                                   "input parser reads zero-filled tables in place of language data; masks "
                                   "matched the pinned real-table replay.",
                   pool="Keep all eligible independently re-encrypted certificates. Reject memory-watchdog outputs.",
                   null="1498 suffix-shuffle recipe on p0; prefix fixed; exact suffix histogram; no adjacent repeat.",
                   proof_order="Primary P-U for plants, P-A for plants, shuffle proof, then P-D for plants. "
                               "Standalone rules share prior results and the same per-case cap. No truth access.",
                   gate="Three of four P-U at 1007+ matching positions, all nine exact re-encryptions, "
                        "zero wrong accepts, shuffle solved and silent. Shuffle also reports whether any "
                        "legal witness crosses the frozen legacy EN/FI four-gram readability floor.",
                   timeout_order="Keep every shuffle search; omit P-D-alone reporting first, then shuffle "
                                 "proof, then stop and grade completed cases. P-A requires remaining "
                                 "case proof allowance."),
        )


def source_inventory():
    records, excluded, inherited = inherited_inventory()
    roots = (ROOT, ROOT.with_name("NoitaEyePuzzle"), ROOT.with_name("NoitaEyePuzzle-lane2"))
    patterns = [f"results/*/{name}.json" for name in METADATA]
    seen, valid = set(), {item["path"] for item in inherited}
    for clone in roots:
        output = subprocess.check_output(["git", "-C", str(clone), "ls-files", "-z", "--", *patterns],
                                         timeout=30)
        for name in output.decode().split("\0"):
            if not name or any(term in name.lower() for term in FORBIDDEN):
                continue
            path = clone / name
            if path.parent == OUT or not path.is_file():
                continue
            item = pin(path)
            if item["sha256"] in seen:
                continue
            seen.add(item["sha256"])
            valid.add(item["path"])
            data = read(path)
            records.extend(evidence_record(row) for row in descriptors(data))
            # Several freezing receipts record Gutenberg numbers as 'pg'.
            if isinstance(data, dict) and isinstance(data.get("sources"), list):
                records.extend(evidence_record(row | {"id": f"PG:{row['pg']}"})
                               for row in data["sources"] if isinstance(row, dict) and isinstance(row.get("pg"), int))
    return records, excluded, sorted(valid)


def reserve_book(spec, records, excluded):
    pg, lang, title, author, titles = spec
    probe = evidence_record(dict(id=f"PG:{pg}", title=title, author=author, title_aliases=titles))
    if probe["ids"] & excluded or any(aliases(probe, previous) for previous in records):
        raise ValueError(f"{pg} overlaps a reserved source")
    terms = (f"PG:{pg}", f"/ebooks/{pg}", f"/epub/{pg}/", title, author, *titles)
    proc = subprocess.run(
        ["rg", "--threads", "1", "-ilF", "-g", "*.md", "-g", "*.py",
         "-g", "!pb1507_*", *[arg for term in FORBIDDEN for arg in ("-g", f"!*{term}*")],
         *[arg for term in terms for arg in ("-e", term)], "notes", "scripts"],
        text=True, capture_output=True, timeout=30)
    assert proc.returncode in (0, 1), proc.stderr
    if proc.stdout:
        raise ValueError(f"{pg} matches earlier text: {proc.stdout.splitlines()}")
    row = sources.catalog_text(pg, lang, title, author, titles)
    descriptor = evidence_record(row)
    if any(aliases(descriptor, previous) for previous in records):
        raise ValueError(f"{pg} shares downloaded edition bytes with a reserved source")
    records.append(descriptor)
    return row


def reserve():
    assert read(ARCHIVE)["status"] == "GO"
    committed(OUT / "FREEZE.json")
    headroom(120)
    checkpoint("STAGE2_START", status="RESERVING", awake_anchor=awake())
    records, excluded, metadata = source_inventory()
    sources.WORK = WORK
    (WORK / "sources").mkdir(exist_ok=True)
    books, rejected = {}, []
    used_alternates = set()
    for label, primary in zip(PLANTS, BOOKS, strict=True):
        for candidate in (primary, *(book for book in ALTERNATES if book[1] == primary[1])):
            if candidate[0] in used_alternates:
                continue
            fresh_time(120)
            try:
                books[label] = reserve_book(candidate, records, excluded)
                if candidate != primary:
                    used_alternates.add(candidate[0])
                break
            except (ValueError, RuntimeError) as error:
                rejected.append(dict(label=label, pg=candidate[0], reason=str(error)))
        if label not in books:
            raise RuntimeError(f"Public source reservations exhausted: {rejected}")
    checkpoint("STAGE2_PLAN", status="RESERVED", freeze=pin(OUT / "FREEZE.json"), sources=books,
               inventory_metadata=metadata, prior_records=len(records)-4, rejected=rejected,
               seed_recipe="256 random evaluator bits. SHA256(seed+ASCII label) interpreted big endian.")


def digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def generate(plan, seed):
    framing = read(SAMPLER)["framing"]
    sizes = framing["known_prefixes"]
    readers = framing["readers"]
    assert readers == [29*x//27 for x in range(27)] and sum(sizes) == 449
    source = model_source(framing)["source"]
    keyring = make_context(readers)

    def branch(label):
        return int.from_bytes(sha256(seed + label.encode("ascii")).digest(), "big")

    cases, answers, offsets = {}, {}, {}
    for label, book in plan["sources"].items():
        body = verify(book["body"]).read_text()
        text, offsets[label] = source(body, branch("source:"+label))
        key, _ = keyring["keygen"](branch("key:"+label), 29)
        ciphertext = keyring["encrypt"](text, key, 29)
        crib = [line[:k] + [None]*(len(line)-k) for line, k in zip(text, sizes, strict=True)]
        case = LayoutCase(29, 27, {}, {0: list(range(29))}, ciphertext, crib, "-", "-", readers)
        answer = dict(key, plaintext=text)
        assert len(replay(case.packet(), answer)) == 1027
        cases[label] = case
        answers[label] = answer
    shuffled, tries = match_null(cases["p0"].packet(), branch("shuffle"))
    cases["shuffle"] = replace(cases["p0"], ciphertext=shuffled["ciphertext"])
    return cases, answers, offsets, tries


def seal():
    fresh_time(600)
    committed(PLAN)
    plan = read(PLAN)
    EVALUATOR.mkdir(mode=0o700)
    file = EVALUATOR / "seed.bin"
    with file.open("xb") as stream:
        stream.write(secrets.token_bytes(32))
    file.chmod(0o600)
    cases, answers, _, tries = generate(plan, file.read_bytes())
    (SOLVER/"inputs").mkdir(parents=True)
    (SOLVER/"scripts").mkdir()
    exported = []
    for spec in read(OUT/"FREEZE.json")["solver_dependencies"]:
        source = verify(spec)
        target = SOLVER/"scripts"/source.name
        shutil.copyfile(source, target)
        exported.append(pin(target))
    entries = {}
    for label in CASE_ORDER:
        path = SOLVER / "inputs" / f"{label}.json"
        save_case(cases[label], path)
        entries[label] = pin(path)
    checkpoint("STAGE2_INPUTS", status="SEALED_ANSWERS_AND_PACKETS", plan=pin(PLAN),
               paths=entries, seed_commitment=pin(file), commitments={label:digest(key) for label,key in answers.items()},
               shuffle_tries=tries, solver_export=exported)


def search():
    committed(INTAKE)
    sealed = read(INTAKE)
    for spec in sealed["solver_export"]:
        verify(spec)
    engine = SOLVER/"scripts"/ENGINE.name
    jobs, stop = {}, None
    for label in CASE_ORDER:
        try:
            fresh_time(1040)
        except (TimeoutError, RuntimeError) as reason:
            stop = str(reason)
            break
        packet = verify(sealed["paths"][label])
        case = load_case(packet)
        directory = SOLVER/"runs"/label
        root, timing = root_export(case, directory, search_root(), awake()+61, neutral=True,
                                   supplied_layout=False)
        assert root is not None
        output = directory/"pool.json"
        run = child(directory/"search_child", 900, lambda start: [
            PYTHON, "-B", engine, packet, root, output, start+899, 400, start, "E+P"], cwd=SOLVER)
        jobs[label] = dict(packet=pin(packet), root=pin(root), root_child=timing, search_child=run,
                           output=pin(output) if output.is_file() else None)
        write(WORK/"search_progress.json", jobs)
        print(label, "search reaped", run["awake_seconds"], run["watchdog"], flush=True)
        if not run["watchdog"]:
            clean(run)
    checkpoint("STAGE2_POOLS", status="SEALED_RAW_POOLS" if len(jobs) == len(CASE_ORDER) else "SEALED_PARTIAL",
               inputs=pin(INTAKE), cases=jobs, stop=stop, unsearched=[label for label in CASE_ORDER if label not in jobs])


def prove():
    committed(SEARCH)
    headroom(60)
    checkpoint("STAGE2_PROOF_START", status="RUNNING")
    entries = read(SEARCH)["cases"]
    results, active = {}, {}
    for label, job in entries.items():
        case = load_case(verify(job["packet"]))
        run = job["search_child"]
        raw = read(verify(job["output"])) if job["output"] and run["watchdog"] != "memory" else {}
        pool = merge({"E+P":decoded(case, eligible(raw, 900))})
        deadline = elapsed_deadline()
        account = dict(seconds=0, limit=900, calls=0)
        prover = Proofs(case, WORK/"proofs"/label, proof_root(), account,
                        packet=verify(job["packet"]))
        choices = orders(case, pool)
        active[label] = (case, pool, prover, choices, {}, account)
        results[label] = dict(search_status=raw.get("status", "NO_ADMITTED_OUTPUT"), certificates=len(pool),
                              first_model_seconds=raw.get("first_model_seconds"),
                              search_wall=run["awake_seconds"], search_watchdog=run["watchdog"], methods={})
    def apply(label, method):
        case, pool, prover, choices, memo, account = active[label]
        deadline = min(elapsed_deadline()-.4, awake()+max(0, 900-account["seconds"]))
        pick, attempts = prover.decide(choices[method], pool, deadline, memo)
        decision = dict(attempts=attempts, selected=None)
        if pick:
            cert(case, pick)
            dest = WORK/"decisions"/label/(method+".json")
            write(dest, pick["witness"])
            decision.update(selected=pin(dest), text_sha256=pick["text_sha256"])
        results[label]["methods"][method] = decision
        results[label]["proof_s"] = round(account["seconds"], 3)
        results[label]["proof_calls"] = account["calls"]
        write(WORK/"proof_progress.json", results)
        print(label, method, decision.get("text_sha256", "abstained"), account["seconds"], flush=True)
    for label in PLANTS:
        if label in active and elapsed_deadline() - awake() >= 5:
            apply(label, "P-U")
    for label in PLANTS:
        if label in results and "P-U" in results[label]["methods"] and elapsed_deadline() - awake() > 10:
            apply(label, "P-A")
    if "shuffle" in active and elapsed_deadline() - awake() >= 20:
        apply("shuffle", "P-U")
        if elapsed_deadline() - awake() > 10:
            apply("shuffle", "P-A")
        case, pool, *_ = active["shuffle"]
        results["shuffle"]["legacy_readability_counts"] = {
            lang: sum(row["old4"] >= FLOOR for row in LanguageScore(case, lang).scores(pool))
            for lang in ("en", "fi")}
    for label in CASE_ORDER:
        if elapsed_deadline() - awake() > 10 and label in results and "P-U" in results[label]["methods"]:
            apply(label, "P-D")
    checkpoint("STAGE2_DECISIONS", status="SEALED_DECISIONS", search=pin(SEARCH), cases=results)


def grade():
    headroom(60)
    for path in (PLAN, INTAKE, SEARCH, OUTPUTS):
        committed(path)
    sealed = read(INTAKE)
    source_seed = verify(sealed["seed_commitment"]).read_bytes()
    cases, truths, offsets, tries = generate(read(PLAN), source_seed)
    assert tries == sealed["shuffle_tries"]
    assert {label:digest(key) for label,key in truths.items()} == sealed["commitments"]
    results, wrong, successes = {}, 0, 0
    search_jobs = read(SEARCH)["cases"]
    for label, data in read(OUTPUTS)["cases"].items():
        case = load_case(verify(sealed["paths"][label]))
        assert case == cases[label]
        is_null = label == "shuffle"
        truth = replay(case.packet(), truths[label]) if not is_null else None
        row = dict(certificates=data["certificates"], search_status=data["search_status"],
                   search_watchdog=data["search_watchdog"], methods={})
        if not is_null:
            job = search_jobs[label]
            raw = read(verify(job["output"])) if job["output"] and job["search_child"]["watchdog"] != "memory" else {}
            pool = decoded(case, eligible(raw, 900))
            row["best_pool_correct"] = max((agreement(witness, truth) for witness in pool), default=None)
            row["qualifying_pool"] = sum(agreement(witness, truth) >= MINIMUM for witness in pool)
        for method, item in data["methods"].items():
            pick = None
            if item["selected"]:
                key = read(verify(item["selected"]))
                pick = dict(witness=key, flat=replay(case.packet(), key), text_sha256=item["text_sha256"])
                cert(case, pick)
                assert item["attempts"][-1]["status"] == "UNSAT"
            decision = grade_decision(pick, item["attempts"], truth, null=is_null)
            if pick is not None and not is_null:
                decision["certified_residuals"] = [
                    [m+1, i+1] for m, (left, right) in enumerate(zip(pick["witness"]["plaintext"],
                                                                  truths[label]["plaintext"], strict=True))
                    for i, (x,y) in enumerate(zip(left,right,strict=True)) if x != y]
                assert len(decision["certified_residuals"]) == 1027-decision["correct"]
            row["methods"][method] = decision
            wrong += decision["outcome"] == "wrong"
            successes += method == "P-U" and decision["outcome"] == "proved"
        if is_null:
            row["legacy_readability_counts"] = data.get("legacy_readability_counts")
        results[label] = row
    null = results.get("shuffle", {})
    silent = (null.get("methods", {}).get("P-U", {}).get("outcome") == "abstained"
              and null.get("legacy_readability_counts") is not None
              and not any(null["legacy_readability_counts"].values()))
    all_graded = all(results.get(label, {}).get("methods", {}).get("P-U") for label in CASE_ORDER)
    checkpoint("STAGE2", status=("PASS" if all_graded and successes >= 3 and not wrong and silent
                                else "FAIL" if all_graded else "INCOMPLETE"),
               primary_passes=successes, wrong=wrong, shuffle_silent=silent, cases=results,
               input_replay="exact", seed_hex=source_seed.hex(), offsets=offsets, shuffle_tries=tries,
               search_sequence=CASE_ORDER)


actions = dict(freeze=freeze, reserve=reserve, seal=seal, search=search, prove=prove, grade=grade)
