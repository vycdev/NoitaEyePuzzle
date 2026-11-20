"""Freeze, seal, solve and grade the four German and Swedish puzzle packets."""
from collections import Counter
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

from lb1510_run import (
    MINIMUM, OUT, PYTHON, ROOT, SCRIPTS, WORK, awake, checkpoint, child, clean, headroom,
    pin, read, remaining, verify, write,
)
from cl1466_engine import load_case
from ds1484_packets import graph
from lb1510_select import GRID, select
from lb1510_sources import inventory, reserve
from lo1505_common import FLOOR, agreement, decoded, eligible, merge, physical, summary
from pb1507_archive import ENGINE, LANGOFF, SAMPLER, proof_root, search_root
from pb1507_fresh import CASE_ORDER, DEPENDENCIES, PLANTS, digest, generate
from pf1474_select import save_case
import pb1507_select

PROOF = ROOT / "results/proofblind_1507_20261120"
FREEZE = OUT / "FREEZE.json"
PLAN = OUT / "STAGE2_PLAN.json"
INTAKE = OUT / "STAGE2_INPUTS.json"
POOLS = OUT / "STAGE2_POOLS.json"
DECISIONS = OUT / "STAGE2_DECISIONS.json"
SOLVER = WORK / "solver"
EVALUATOR = WORK / "evaluator"
LANGUAGES = ("German", "Swedish", "German", "Swedish")
ROOT_CAP = 60
CAP = 900
TEXT_CAP = 400
FAR_CAP = 300
FAR_RADIUS = 40


def published(path):
    relative = Path(path).relative_to(ROOT)
    for ref in ("HEAD", "refs/remotes/origin/main"):
        published_bytes = subprocess.check_output(
            ["git", "show", f"{ref}:{relative}"], cwd=ROOT, timeout=30)
        if published_bytes != path.read_bytes():
            raise RuntimeError(f"Publish pending checkpoint {relative} before continuing")


def freeze():
    headroom(5800)
    trial = read(OUT / "STAGE1.json")
    training = read(OUT / "TRAINING.json")
    stage0 = read(OUT / "STAGE0.json")
    inherited = read(PROOF / "FREEZE.json")
    assert stage0["status"] == "PASS"
    assert trial["primary"] in {"U", "A"}
    for item in [*inherited["protocol_code"], *inherited["inputs"], *inherited["solver_dependencies"],
                 training["table"], *stage0["replay_pins"]]:
        verify(item)
    framing = read(SAMPLER)["framing"]
    assert framing["known_prefixes"] == [43, 45, 51, 44, 59, 54, 52, 52, 49]
    assert framing["readers"] == [29 * x // 27 for x in range(27)]
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_FRESH_WORK_SELECTION",
        primary=trial["primary"], cutoff=trial["cutoff"], grid=GRID,
        c_cutoff=read(LANGOFF / "STAGE1.json")["lomo_cutoff"],
        m_table=training["table"], training=pin(OUT / "TRAINING.json"),
        training_rule="Exact 40,000 a-z letters per work after skipping 1,000 folded symbols; spaces "
                      "included in the table. Pool counts over works, no crossing. Step 1370 recurrence "
                      "with concentration 10 and unigram alpha 0.1. Float64 natural log.",
        m_rule="Rank the full eligible deduplicated pool by mean hidden-position log probability, with "
               "preceding crib context and message resets. Original encounter order breaks ties. "
               "Pick leader at or above cutoff. Lowest fixed grid cut with zero M wrong full picks "
               "and no M truth-removed or shuffle picks.",
        u_rule="Apply each pinned C1 independently and M independently. Pick if at least one "
               "nominates and all nominees have identical text, otherwise abstain.",
        archive_rule="Qualify U with zero full wrong picks, zero shuffle picks and zero new truth-removed "
                     "picks. The 1495 1006-letter pick is tolerated only if C1 alone makes it. Otherwise use A. "
                     "C1 retains the archived watchdog admission behavior. M uses the physical pool.",
        report_A="Step 1505 A, same text from both C1 tables or sole C1 nominee.",
        report_C="Step 1505 C, leave-one-message-out three-gram with its fixed archived cutoff.",
        languages_withheld=True, plant_languages=LANGUAGES, framing=framing, case_order=CASE_ORDER,
        seed="Random 256-bit seed. Branch = SHA256(seed || ASCII label), big endian, per pinned generator.",
        eligibility="All physically replayed E+P texts within 900 s, at most 400, with 4 GiB peak "
                    "limit. Discard memory-watchdog or faulty outputs. Time cutoff keeps completed "
                    "in-budget snapshots. No language assets enter search.",
        shuffle="Pinned 1507 suffix shuffle of first German plant, same prefixes and suffix multisets.",
        gate="Primary at least 1007/1027 in at least 3 of 4 plants; each residual ciphertext-equivalent; "
             "one legal key re-encrypts all nine messages; zero wrong primary picks; shuffle abstains and "
             "no certificate crosses either legacy four-gram readability floor.",
        far="After grading, begin if at least 1800 awake s remain. One exact 1507 query against the "
            "planted text at hidden Hamming distance strictly above 40 per plant; 300 s cap.",
        limits=dict(worker_count=1, awake_seconds=12600, root_seconds=ROOT_CAP,
                    search_seconds=CAP, search_engine_deadline_offset=899, texts=TEXT_CAP,
                    far_seconds=FAR_CAP, far_radius=FAR_RADIUS, disk_floor_gib=6, rss_gib=4),
        versions=dict(python=sys.version.split()[0], numpy=version("numpy"), pysat=version("python-sat")),
        stage0=pin(OUT / "STAGE0.json"), archive=pin(OUT / "STAGE1.json"),
        inherited_freeze=pin(PROOF / "FREEZE.json"), inherited_inputs=inherited["inputs"],
        assets=read(PROOF / "STAGE0.json")["assets"],
        engine=pin(ENGINE), solver_dependencies=[pin(SCRIPTS / f"{name}.py") for name in DEPENDENCIES],
        roots=dict(search=pin(search_root()), proof=pin(proof_root())),
        code=[pin(SCRIPTS / f"lb1510_{name}.py") for name in ("run", "archive", "sources", "select", "panel")],
    )


def check_freeze():
    published(FREEZE)
    frozen = read(FREEZE)
    for item in [*frozen["code"], *frozen["assets"], *frozen["solver_dependencies"], frozen["m_table"],
                 *frozen["inherited_inputs"], *frozen["roots"].values(), frozen["training"], frozen["archive"]]:
        verify(item)
    return frozen


def seal():
    headroom(5400)
    frozen = check_freeze()
    checkpoint("STAGE2_START", status="RESERVING", freeze=pin(FREEZE))
    records, excluded, metadata = inventory()
    from fg1389_sources import evidence_record
    records.extend(evidence_record(row) for row in read(verify(frozen["training"]))["sources"].values())
    candidates = read(WORK / "plant_candidates.json")
    books, rejected = {}, []
    for label, language in zip(PLANTS, LANGUAGES, strict=True):
        for spec in candidates[label]:
            assert spec[1] == language
            try:
                books[label], descriptor = reserve(spec, records, excluded)
            except (ValueError, RuntimeError) as error:
                rejected.append(dict(label=label, pg=spec[0], reason=str(error)))
                continue
            records.append(descriptor)
            break
        else:
            raise RuntimeError(f"Public fresh works exhausted for {label}: {rejected}")
    plan = checkpoint("STAGE2_PLAN", status="RESERVED", freeze=pin(FREEZE), sources=books,
                      candidate_file=pin(WORK / "plant_candidates.json"), candidate_lists=candidates,
                      inventory=metadata, rejected=rejected)
    EVALUATOR.mkdir(mode=0o700, exist_ok=True)
    file = EVALUATOR / "seed.bin"
    if not file.exists():
        with file.open("xb") as stream:
            stream.write(secrets.token_bytes(32))
        file.chmod(0o600)
    cases, answers, _, tries = generate(plan, file.read_bytes())
    assert tuple(cases) == (*PLANTS, "shuffle")
    for case in cases.values():
        assert case.n == 29 and case.a == 27 and case.lm == case.source_model == "-"
        assert [sum(value is not None for value in crib) for crib in case.crib] == frozen["framing"]["known_prefixes"]
        assert case.readers == frozen["framing"]["readers"]
    for original, shuffled, known in zip(cases["p0"].ciphertext, cases["shuffle"].ciphertext,
                                         frozen["framing"]["known_prefixes"], strict=True):
        assert original[:known] == shuffled[:known] and Counter(original[known:]) == Counter(shuffled[known:])
        assert original[known:] != shuffled[known:] and all(a != b for a, b in zip(shuffled, shuffled[1:]))
    (SOLVER / "inputs").mkdir(parents=True, exist_ok=True)
    (SOLVER / "scripts").mkdir(exist_ok=True)
    exported = []
    for item in frozen["solver_dependencies"]:
        source = verify(item)
        target = SOLVER / "scripts" / source.name
        shutil.copyfile(source, target)
        exported.append(pin(target))
    entries = {}
    for label in CASE_ORDER:
        packet = SOLVER / "inputs" / f"{label}.json"
        save_case(cases[label], packet)
        assert load_case(packet) == cases[label]
        entries[label] = pin(packet)
    checkpoint("STAGE2_INPUTS", status="SEALED_ANSWERS_AND_PACKETS", plan=pin(PLAN), paths=entries,
               seed_commitment=pin(file), commitments={label:digest(key) for label,key in answers.items()},
               shuffle_tries=tries, solver_export=exported)


def root_export(case, directory, binary, *, supplied_layout):
    # Retain the 1507 exporter and its neutral placeholder tables with this
    # run's output directory, disk floor, awake clock and child watchdog.
    pb1507_select.WORK = WORK
    pb1507_select.child = child
    path, run = pb1507_select.root_export(case, directory, binary, awake()+ROOT_CAP+1,
                                         neutral=True, supplied_layout=supplied_layout)
    if path:
        assert len(read(path)["root_domains"]) == (graph(case.packet())[0] + case.a) * case.n
    return path, run


def solve():
    check_freeze()
    published(INTAKE)
    seal = read(INTAKE)
    for item in seal["solver_export"]:
        verify(item)
    frozen = read(FREEZE)
    binary = verify(frozen["roots"]["search"])
    engine = SOLVER / "scripts" / ENGINE.name
    progress = WORK / "search_progress.json"
    entries = read(progress) if progress.exists() else {}
    stop = None
    for label in CASE_ORDER:
        if label in entries:
            continue
        try:
            headroom(ROOT_CAP + CAP + 240)
        except RuntimeError as error:
            stop = str(error)
            break
        packet = verify(seal["paths"][label])
        case = load_case(packet)
        directory = SOLVER / "runs" / label
        root, timing = root_export(case, directory, binary, supplied_layout=False)
        entry = dict(packet=pin(packet), root=pin(root) if root else None, root_child=timing,
                     search_child=None, output=None)
        if root:
            output = directory / "pool.json"
            run = child(directory / "search_child", CAP, lambda start: [
                PYTHON, "-B", engine, packet, root, output, start+899, TEXT_CAP, start, "E+P"], cwd=SOLVER)
            entry.update(search_child=run, output=pin(output) if output.is_file() else None)
            print(label, "search reaped", run["awake_seconds"], run["watchdog"], flush=True)
        entries[label] = entry
        write(progress, entries)
    checkpoint("STAGE2_POOLS", status="SEALED_RAW_POOLS" if len(entries) == len(CASE_ORDER) else "SEALED_PARTIAL",
               inputs=pin(INTAKE), cases=entries, stop=stop,
               unsearched=[label for label in CASE_ORDER if label not in entries])


def pool_for(case, job):
    timing = job["search_child"]
    raw = read(verify(job["output"])) if job["output"] else {}
    if (timing is None or timing["watchdog"] == "memory" or
            (timing["returncode"] and timing["watchdog"] != "time") or raw.get("replay_rejections")):
        return {}, raw.get("status", "NO_ADMITTED_OUTPUT")
    pool = decoded(case, eligible(raw, CAP))
    assert len(pool) <= TEXT_CAP
    return {"E+P": pool}, raw.get("status", "NO_ADMITTED_OUTPUT")


def decide():
    headroom(240)
    frozen = check_freeze()
    published(INTAKE)
    seal = read(INTAKE)
    model = verify(frozen["m_table"])
    decisions = {}
    for label, job in read(POOLS)["cases"].items():
        case = load_case(verify(seal["paths"][label]))
        arms, status = pool_for(case, job)
        picks, diagnostic = select(case, arms, model, frozen["cutoff"], frozen["c_cutoff"])
        decisions[label] = dict(search_status=status, certificates=len(merge(arms)), methods={
            name: summary(row, rule, None) for name, (row, rule) in picks.items()
        }, **diagnostic)
    checkpoint("STAGE2_DECISIONS", status="SEALED_WITHOUT_OPENING_ANSWERS", primary=frozen["primary"],
               pools=pin(POOLS), cases=decisions)


def answers_after_seal():
    for path in (PLAN, INTAKE, DECISIONS):
        published(path)
    sealed = read(INTAKE)
    seed = verify(sealed["seed_commitment"]).read_bytes()
    cases, truths, offsets, tries = generate(read(PLAN), seed)
    for label, case in cases.items():
        assert case == load_case(verify(sealed["paths"][label]))
    assert tries == sealed["shuffle_tries"]
    assert {label:digest(key) for label,key in truths.items()} == sealed["commitments"]
    return cases, truths, offsets, seed


def grade():
    headroom(200)
    frozen = check_freeze()
    assert not (OUT / "STAGE2.json").exists(), "Primary has already been graded"
    decisions = read(DECISIONS)
    verify(decisions["pools"])
    cases, answers, offsets, seed = answers_after_seal()
    results = {}
    search = read(POOLS)["cases"]
    for label, opened in decisions["cases"].items():
        case = cases[label]
        is_null = label == "shuffle"
        truth = physical(case, answers[label]) if not is_null else None
        arms, _ = pool_for(case, search[label])
        pool = merge(arms)
        assert len(pool) == opened["certificates"]
        indexed = {row["text_sha256"]: row for row in pool}
        measurements = [agreement(row, truth) for row in pool] if not is_null else []
        picked = {}
        for method, result in opened["methods"].items():
            if "text_sha256" not in result:
                picked[method] = dict(result, outcome="abstain")
                continue
            witness = indexed[result["text_sha256"]]
            pb1507_select.cert(case, witness)
            count = agreement(witness, truth)
            picked[method] = dict(result, correct=count, reencrypted_messages=9,
                                  outcome="wrong" if is_null or count < MINIMUM else "qualifying")
            if not is_null:
                residuals = [
                    [m+1, i+1] for m, (left, right) in enumerate(zip(
                        witness["witness"]["plaintext"], answers[label]["plaintext"], strict=True))
                    for i, (x, y) in enumerate(zip(left, right, strict=True)) if x != y
                ]
                assert len(residuals) == 1027-count
                picked[method].update(equivalent=True, residual_positions=residuals)
        reads = opened["best_legacy_scores"]
        results[label] = dict(search_completed=search[label]["search_child"] is not None,
                              search_status=opened["search_status"], certificates=len(pool), methods=picked,
                              best_pool_correct=max(measurements, default=None),
                              qualifying_pool=sum(count >= MINIMUM for count in measurements),
                              best_legacy_scores=reads, null_legacy_readable=any(
                                  value is not None and value >= FLOOR for value in reads.values()) if is_null else None)
    primary = frozen["primary"]
    terminal = {"TEXT_LIMIT", "CAPPED", "EXHAUSTED", "UNSAT", "UNSAT_ROOT"}
    complete = all(
        label in results and results[label]["search_completed"] and (
            results[label]["search_status"] in terminal
            or search[label]["search_child"]["watchdog"] in {"memory", "time"})
        for label in CASE_ORDER
    )
    passed = sum(results[label]["methods"][primary]["outcome"] == "qualifying"
                 for label in PLANTS if label in results)
    wrong = sum(row["methods"][primary]["outcome"] == "wrong" for row in results.values())
    shuffle = results.get("shuffle", {})
    silent = bool(shuffle and shuffle["search_completed"] and not shuffle["null_legacy_readable"]
                  and shuffle["methods"][primary]["outcome"] == "abstain")
    status = ("PASS" if passed >= 3 and not wrong and silent else "FAIL") if complete else "INCOMPLETE"
    checkpoint("STAGE2", status=status, primary=primary, primary_passes=passed, primary_wrong=wrong,
               shuffle_silent=silent, exact_input_replay=True, cases=results, revealed_seed_hex=seed.hex(),
               offsets=offsets, input_seal=pin(INTAKE), decision_seal=pin(DECISIONS))


def far():
    headroom(120)
    if remaining() < 1800:
        checkpoint("STAGE3", status="SKIPPED", reason="Fewer than 1800 awake seconds remain")
        return
    checkpoint("STAGE3_START", status="RUNNING", radius=FAR_RADIUS)
    frozen = check_freeze()
    cases, truths, _, _ = answers_after_seal()
    sealed = read(INTAKE)
    results = {}
    binary = verify(frozen["roots"]["proof"])
    for label in PLANTS:
        headroom(ROOT_CAP + FAR_CAP + 180)
        case = cases[label]
        directory = EVALUATOR / "far" / label
        root, root_timing = root_export(case, directory, binary, supplied_layout=True)
        if not root:
            results[label] = dict(outcome="timeout", root_child=root_timing)
            continue
        reference = directory / "reference.json"
        write(reference, truths[label]["plaintext"])
        output = directory / "far.json"
        packet = verify(sealed["paths"][label])
        timing = child(directory / "query", FAR_CAP, lambda start: [
            PYTHON, "-B", SCRIPTS / "pf1474_engine.py", "--prove", packet, root, reference,
            FAR_RADIUS, output, start + FAR_CAP - .6])
        raw = read(output) if output.is_file() else {}
        status = "TIMEOUT" if timing["watchdog"] else raw.get("status")
        if not timing["watchdog"]:
            clean(timing)
        verdict = {"SAT": "found", "UNSAT": "none", "TIMEOUT": "timeout"}[status]
        row = dict(outcome=verdict, root_child=root_timing, query_child=timing,
                   packet=pin(packet), root=pin(root), reference=pin(reference),
                   output=pin(output) if output.is_file() else None, cnf=raw.get("cnf"))
        if verdict == "found":
            flat = physical(case, raw["far"])
            assert sha256(flat).hexdigest() == raw["far_sha256"]
            planted = physical(case, truths[label])
            delta = sum(a != b for a, b in zip(flat, planted, strict=True))
            assert delta == raw["distance"] > FAR_RADIUS
            row.update(distance=delta, reencrypted_messages=9, far_sha256=raw["far_sha256"])
        results[label] = row
        write(WORK / "far_progress.json", results)
        print(label, "far query", verdict, row.get("distance"), timing["awake_seconds"], flush=True)
    totals = Counter(row["outcome"] for row in results.values())
    checkpoint("STAGE3", status="COMPLETE", cases=results,
               totals={key:totals[key] for key in ("found", "none", "timeout")})
