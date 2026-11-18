"""Freeze, run and grade the CLAUSE716 practice ladder."""
from hashlib import sha256
from importlib.metadata import version
from itertools import permutations
from pathlib import Path
import subprocess
import sys

from nm1399_run import decrypt, encrypt, legal_row
from sc1409_replay_io import Case, grade, native_input, parse, pin, read, write
from sc1409_run import (
    LANE1, OUT, PAST, PRACTICE, PYTHON, ROOT_CAP, ROOT_EXPORT, SAT, WORK,
    awake, checked, checkpoint, deadline, local_environment, root_export, stage_start, watchdog,
)

REPLAYS = Path("results/nodecost2_1393_20261117")
GUARD = Path("results/guard38_1404_20261118")
LANE2 = Path("/Users/vycdev/code/NoitaEyePuzzle-lane2")
MIN_CORRECT = 1007
TOY_TEXT = (
    (0, 0, 1), (0, 0, 1), (0, 0, 1, 0), (0, 0, 1, 0), (0, 0, 1, 0, 1),
    (1, 0, 0), (1, 0, 0, 1), (1, 0, 0, 1), (1, 0, 0, 1, 0),
)
TOY_KNOWN = (1, 1, 2, 2, 2, 1, 2, 2, 2)


def freeze():
    sizes = read(OUT / "DIRECT_SIZE.json")
    replay = read(OUT / "STAGE0.json")
    assert replay["status"] == "PASS" and sizes["status"] == "COMPLETE"
    variants = ["A", "B"] if sizes["passes"] else ["B"]
    selection = read(GUARD / "SELECTION.json")
    assert selection["status"] == "FROZEN" and selection["rule"] == "worst_message"
    thresholds = checked(GUARD / "GUARD_THRESHOLDS.json", selection["thresholds"])
    model_pins = read(GUARD / "GUARD_DESIGNS.json")["model_pins"]
    models = [checked(LANE2 / row["path"], row) for row in model_pins]
    sources = [
        "sc1409_replay_io.py", "sc1409_replay_sat.py", "sc1409_run.py", "sc1409_sat.py",
        "sc1409_stages.py", "sm1408_run.py", "nm1399_run.py", "fg1386_run.py",
        "gd1404_guard.py", "gd1404_clock.py", "mb1405_decode.cpp", "mb1405_moves.h",
        "mb1405_transport.h",
    ]
    checkpoint(
        "ENCODING_FREEZE", status="FROZEN", variants=variants, python=sys.version.split()[0],
        pysat=version("python-sat"), numpy=version("numpy"), seed=1409,
        files=[pin(Path("scripts") / name) for name in sources],
        inputs=replay["inputs"], root_binary=pin(ROOT_EXPORT), sizes=pin(OUT / "DIRECT_SIZE.json"),
        guard=dict(selection=pin(GUARD / "SELECTION.json"), thresholds=thresholds, tables=models),
        formulation=dict(
            A="Store the exact known-prefix deck constraints and all suffix deck transports up front.",
            B="Start with the same exact known-prefix core and one hidden emission per message. "
              "Check the physical continuation of each key. At each failed emission, add the missing exact "
              "constraints through that position plus one clause from the failed glyph path.",
            names="Unknown glyph permutation at reset, supplied readers, structural identity for letter zero.",
            integer_encoding="One-hot deck positions and bidirectional transport in the known prefix. "
                             "Suffix slot values use binary glyph codes. An unknown letter selects the "
                             "shared move, whose selected inverse arcs carry each glyph to its next slot.",
            completeness="Full deterministic replay, key blocking, no language scores in search.",
            diagnostics="Fixed values from CaDiCaL before first branching and at the last search checkpoint. "
                        "After certificate blocking, endpoint fixed values also reflect the blockers.",
            backend="CaDiCaL 3.0, one worker, 240-conflict slices, default internal restarts, "
                    "decision budget max(12000, 2 * variables), baseline move-arc phases.",
        ),
        toy=dict(texts=TOY_TEXT, supplied_counts=TOY_KNOWN, time_limit_seconds=120,
                 compare="Exhaustively enumerate keys, including unused entries, and exact plaintexts."),
        qualification=dict(en1_cap_seconds=600, minimum_first_certificate_correct=MIN_CORRECT,
                           select="Fastest passing engine at first certificate, then A in a tie."),
        pilot=dict(cases=["en0", "fi0"], cap_seconds=600, limit=1,
                   qualify="Any certificate or more permanently fixed unsupplied moves or letters "
                           "than initial CNF root propagation, in either case."),
        main=dict(en0=1800, fi0=1800, fi1=1800, null_en0=900, limit=20,
                  selection="Deduplicate by plaintext in discovery order, apply R0 and the frozen worst-message guard."),
        optional=dict(en0_1393=1800, fi1_1393=1800, limit=20, drop_first=True),
        success="A capped practice plant has a legal replayed certificate at 1007/1027 or better, "
                "and the completed null pool supplies no readable text.",
        scope="Exposed practice sets only, no fresh gate or Eye input.",
    )


def assert_freeze():
    path = OUT / "ENCODING_FREEZE.json"
    frozen = read(path)
    committed = subprocess.check_output(["git", "show", f"HEAD:{path}"], timeout=15)
    assert sha256(committed).hexdigest() == pin(path)["sha256"]
    for item in [*frozen["files"], frozen["sizes"], frozen["root_binary"]]:
        checked(item["path"], item)
    assert all(version(package) == frozen[key] for package, key in
               (("python-sat", "pysat"), ("numpy", "numpy")))
    return frozen


def toy():
    en1 = parse(PRACTICE / "inputs/en1.txt")
    q = [2, 5, 1, 6, 0, 4, 3]
    moves = [list(range(7)), [1, 2, 0, 3, 4, 5, 6]]
    crib = [list(line[:keep]) + [None] * (len(line) - keep)
            for line, keep in zip(TOY_TEXT, TOY_KNOWN, strict=True)]
    case = Case(7, 2, {}, {0: moves[0]}, [], crib, en1.lm, en1.source_model)
    assert all(legal_row(row, case.n, case.readers, x) for x, row in enumerate(moves))
    case.ciphertext = encrypt(case.packet(), q, moves, TOY_TEXT)
    path = WORK / "runs/toy.txt"
    native_input(case, path, ROOT_CAP)
    root, prep = root_export("toy", case)
    return path, root, prep, case


def key_tuple(key):
    return (tuple(key["q"]), tuple(map(tuple, key["T"])), tuple(map(tuple, key["plaintext"])))


def brute_force(case):
    cards = tuple(range(case.n))
    legal = [row for row in permutations(cards) if legal_row(row, case.n, case.readers, 1)]
    first = {case.readers[crib[0]]: cipher[0] for crib, cipher in zip(case.crib, case.ciphertext, strict=True)}
    expected, initial_decks = set(), 0
    for q in permutations(cards):
        if any(q[slot] != glyph for slot, glyph in first.items()):
            continue
        initial_decks += 1
        for row in legal:
            moves = (cards, row)
            try:
                text = decrypt(case.packet(), q, moves)
            except KeyError:
                continue
            if any(x is not None and x != y for crib, body in zip(case.crib, text, strict=True)
                   for x, y in zip(crib, body, strict=True)):
                continue
            witness = dict(q=list(q), T=[list(t) for t in moves], plaintext=text)
            grade(case, witness)
            expected.add(key_tuple(witness))
    assert expected
    return expected, dict(all_decks=5040, possible_first_reads=initial_decks,
                          legal_unsupplied_rows=len(legal), exact_certificates=len(expected))


def cpp_reference(source, witnesses):
    import fg1386_run as independent
    local_environment()
    case = parse(source)
    parsed = independent.parse(source)
    assert not parsed["blocked"]
    for row in witnesses:
        witness = row["witness"]
        independent.verify(witness, parsed)
        assert grade(case, witness)["text_sha256"] == row["text_sha256"]


def run(tag, variant, source, root, cap, limit):
    case = parse(source)
    out = WORK / "runs" / f"{tag}.sat"
    invoked = awake()
    try:
        timing = watchdog.run(tag, [PYTHON, "-B", SAT, "solve", variant, source, root,
                                   out, f"{invoked + cap - 0.8:.9f}", str(limit), f"{invoked:.9f}"],
                              cap, deadline(), grace=0)
    except (RuntimeError, TimeoutError) as error:
        return checkpoint(f"RUN_{tag}", status="ERROR", case=tag, variant=variant,
                          cap_seconds=cap, error=str(error), input=pin(source), root=pin(root)), []
    record = read(out) if out.exists() else {}
    keys = record.pop("certificates", [])
    cpp_reference(source, keys)
    timing_status = timing["watchdog"]
    status = f"WATCHDOG_{timing_status.upper()}" if timing_status else record.get("status", "NO_ENDPOINT")
    if status == "WATCHDOG_TIME" and record.get("status") in ("KEY_LIMIT", "EXHAUSTED", "UNSAT"):
        status = record["status"]
    receipt = checkpoint(
        f"RUN_{tag}", status=status, case=tag, variant=variant, input=pin(source), root=pin(root),
        cap_seconds=cap, timing=timing, certificates=len(keys), verified_all_nine=len(keys),
        distinct_plaintexts=len({item["text_sha256"] for item in keys}),
        first_certificate_seconds=(keys[0]["seconds"] + record["solver_startup_seconds"] if keys else None),
        exact_checks=[dict(text_sha256=item["text_sha256"], seconds=item["seconds"]) for item in keys],
        sealed_solver_output=pin(out) if out.exists() else None, metrics=record,
        supplied_characters=sum(x is not None for row in case.crib for x in row),
    )
    return receipt, keys


def prior_input(tag):
    size = read(OUT / f"COUNT_{tag}.json")
    source, masks = size["input"], size["prep"]["masks"]
    checked(source["path"], source)
    checked(masks["path"], masks)
    return Path(source["path"]), Path(masks["path"])


def answer(tag, cohort="1398"):
    base = PAST if cohort == "1398" else Path("results/freshgate716_1389_20261117")
    folder = PRACTICE if cohort == "1398" else LANE1 / "generated/fg1389"
    spec = next(row["answer"] for row in read(base / "SEALED_INPUTS.json")["rows"] if row["case"] == tag)
    path = folder / "answers" / f"{tag}.json"
    return read(checked(path, spec)["path"]), pin(path)


def accuracy(source, witnesses, tag, cohort="1398"):
    if not witnesses:
        return dict(answer=None, correct=[])
    truth, answer_pin = answer(tag, cohort)
    case = parse(source)
    grade(case, truth, truth["plaintext"])
    grades = [grade(case, key["witness"], truth["plaintext"]) for key in witnesses]
    return dict(answer=answer_pin, planted_all_nine=True, correct=[row["correct"] for row in grades],
                total=grades[0]["total"], equivalent_certificates=len(grades),
                best_correct=max(row["correct"] for row in grades),
                first_correct=grades[0]["correct"])


def qualify():
    frozen = assert_freeze()
    path, root, prep, case = toy()
    expected, counts = brute_force(case)
    checkpoint("TOY_ORACLE", status="COMPLETE", inputs=prep, **counts)
    results = {}
    source, main_root = prior_input("en1")
    for variant in frozen["variants"]:
        control, witnesses = run("toy_" + variant, variant, path, root, 120, 0)
        observed = {key_tuple(row["witness"]) for row in witnesses}
        toy_ok = control["status"] == "EXHAUSTED" and observed == expected and len(observed) == len(witnesses)
        check = dict(oracle=counts["exact_certificates"], observed=len(observed),
                     missing=len(expected - observed), extra=len(observed - expected), passes=toy_ok)
        entry = dict(toy=check, passes=False)
        if toy_ok:
            receipt, witnesses = run("en1_" + variant, variant, source, main_root, 600, 1)
            results[variant] = entry
            entry.update(grade=accuracy(source, witnesses, "en1"), status=receipt["status"],
                         first_certificate_seconds=receipt.get("first_certificate_seconds"))
            entry["passes"] = bool(entry["grade"]["correct"] and
                                   entry["grade"]["first_correct"] >= MIN_CORRECT)
        results[variant] = entry
        checkpoint("EXACTNESS_" + variant, status="QUALIFIED" if entry["passes"] else "FAILED", **{
            "toy": entry["toy"], "en1": {k: v for k, v in entry.items() if k != "toy"}})
    eligible = [v for v in frozen["variants"] if results[v]["passes"]]
    selected = min(eligible, key=lambda v: (results[v]["first_certificate_seconds"], v), default=None)
    checkpoint("STAGE1", status="PASS" if selected else "STOP_NO_QUALIFIED_ENGINE",
               variants=results, selected=selected)


def pilot():
    assert_freeze()
    stage_start(2)
    variant = read(OUT / "STAGE1.json")["selected"]
    assert variant
    results = {}
    for tag in ("en0", "fi0"):
        source, root = prior_input(tag)
        receipt, _ = run("pilot_" + tag, variant, source, root, 600, 1)
        metrics = receipt.get("metrics", {})
        before, after = (metrics.get(k, {}) for k in ("root_fixed", "fixed"))
        counts = {where: dict(unsupplied_moves=len(values.get("unsupplied_moves", [])),
                              unknown_letters=values.get("unknown_letters", 0))
                  for where, values in (("root", before), ("learned", after)) if values}
        learned = bool(len(counts) == 2 and any(counts["learned"][k] > counts["root"][k]
                                               for k in counts["root"]))
        results[tag] = dict(status=receipt["status"], certificates=receipt.get("certificates", 0),
                            permanent_counts=counts, passes=bool(receipt.get("certificates") or learned))
    passed = any(result["passes"] for result in results.values())
    checkpoint("STAGE2", status="PASS" if passed else "STOP_NO_PILOT_POWER", variant=variant, cases=results)


def score(source, keys, frozen):
    if not keys:
        return dict(r0="abstain", guarded="abstain", at_floor=0, reason="empty pool")
    import fg1386_run as selector
    import gd1404_guard as guard
    local_environment()
    guard.ROOT = LANE2
    selector.table = guard.table
    assert (selector.MARGIN, selector.FLOOR) == (.00533242767891994, -2.46)
    for spec in [frozen["guard"]["thresholds"], *frozen["guard"]["tables"]]:
        checked(spec["path"], spec)
    rules = read(frozen["guard"]["thresholds"]["path"])
    packet = selector.parse(source)
    known = [[x >= 0 for x in row] for row in packet["crib"]]
    unique = {}
    for i, entry in enumerate(keys):
        unique.setdefault(entry["text_sha256"], i)
    ranks = list(unique.values())
    matrix = guard.np.array([list(selector.flat(keys[i]["witness"]["plaintext"])) for i in ranks],
                            dtype=guard.np.uint8)
    four = selector.batchscore(matrix, packet, 4)
    five = selector.batchscore(matrix, packet, 5)
    choice = selector.applyrule("R0", matrix, five, four)
    result = dict(r0="abstain", guarded="abstain", at_floor=int((four >= selector.FLOOR).sum()),
                  score4_best=float(four.max()))
    if choice is not None:
        language = packet["language"]
        quality = guard.features(matrix[choice], known, language, ("worst_message",))
        assert abs(quality["four_gram"] - four[choice]) < 1e-12
        cutoffs = rules["cutoffs"]["worst_message"]
        result.update(r0="return", worst_message=quality["worst_message"], cutoff=cutoffs[language],
                      r0_index=ranks[choice], r0_text_sha256=keys[ranks[choice]]["text_sha256"])
        if guard.allows("worst_message", cutoffs, quality, language, known):
            result.update(guarded="return", guarded_index=ranks[choice])
    return result


def main_runs():
    frozen = assert_freeze()
    stage_start(3)
    pilot_receipt = read(OUT / "STAGE2.json")
    variant = pilot_receipt["variant"]
    assert pilot_receipt["status"] == "PASS"
    pooled = {}
    for tag in ("en0", "fi0", "fi1", "null_en0"):
        source, root = prior_input(tag)
        receipt, keys = run("main_" + tag, variant, source, root, frozen["main"][tag], 20)
        decision = score(source, keys, frozen)
        checkpoint("SCORE_main_" + tag, status="COMPLETE", selection=decision,
                   sealed_run=pin(OUT / f"RUN_main_{tag}.json"))
        pooled[tag] = (source, receipt, keys, decision)
    results = {}
    for tag, (source, receipt, keys, decision) in pooled.items():
        summary = accuracy(source, keys, tag) if tag != "null_en0" else dict(
            clean=receipt["status"] in ("KEY_LIMIT", "CAPPED", "WATCHDOG_TIME", "EXHAUSTED", "UNSAT", "UNSAT_ROOT")
            and decision["at_floor"] == 0 and decision["guarded"] == "abstain")
        if index := decision.get("guarded_index", -1) + 1:
            if tag != "null_en0":
                summary["guarded_correct"] = summary["correct"][index - 1]
        results[tag] = dict(status=receipt["status"], certificates=receipt.get("certificates", 0),
                            distinct_plaintexts=receipt.get("distinct_plaintexts", 0),
                            first_certificate_seconds=receipt.get("first_certificate_seconds"),
                            grade=summary, selection=decision)
    reached = [tag for tag in ("en0", "fi0", "fi1")
               if results[tag]["grade"].get("best_correct", 0) >= MIN_CORRECT]
    clean = results["null_en0"]["grade"]["clean"]
    checkpoint("STAGE3", status="SUCCESS" if reached and clean else "NO_SUCCESS",
               variant=variant, reached_98_percent=reached, null_clean=clean, cases=results)


def optional():
    frozen = assert_freeze()
    stage_start(4)
    previous = read(OUT / "STAGE3.json")
    variant = previous["variant"]
    if deadline() - awake() < 3750:
        checkpoint("STAGE4", status="DROPPED_TIME", selected=variant)
        return
    history = read(REPLAYS / "STAGE3.json")["rows"]
    results = {}
    for tag, run_name in (("en0", "decode_en0_3600"), ("fi1", "decode_fi1_1200")):
        spec = history[run_name]["run"]["input"]
        pinned = checked(LANE1 / spec["path"], spec)
        source = Path(pinned["path"])
        case = parse(source)
        root, prep = root_export(f"step1393_{tag}", case)
        if variant == "A":
            counts = WORK / "runs" / f"step1393_{tag}.size"
            measurement = watchdog.run(f"step1393_{tag}_size", [PYTHON, "-B", SAT, "size", "A", source,
                                                              root, counts], 300, deadline(), grace=0)
            if measurement["watchdog"] or not read(counts)["passes"]:
                results[tag] = dict(status="DROPPED_SIZE", root=prep)
                continue
        receipt, keys = run(f"step1393_{tag}", variant, source, root, 1800, 20)
        results[tag] = dict(status=receipt["status"], root=prep,
                            grade=accuracy(source, keys, tag, "1389"),
                            selection=score(source, keys, frozen))
    checkpoint("STAGE4", status="COMPLETE", results=results)


def stopped_stages():
    decisions = {1: ("STOP_NO_QUALIFIED_ENGINE", (2, 3, 4)),
                 2: ("STOP_NO_PILOT_POWER", (3, 4))}
    for source, (status, skipped) in decisions.items():
        path = OUT / f"STAGE{source}.json"
        if path.exists() and read(path)["status"] == status:
            for number in skipped:
                checkpoint(f"STAGE{number}", status="NOT_RUN", stopped_by=f"Stage {source}: {status}")
            return


if __name__ == "__main__":
    local_environment()
    command = sys.argv[1]
    if command == "freeze":
        freeze()
    elif command == "run":
        qualify()
        if read(OUT / "STAGE1.json")["status"] == "PASS":
            pilot()
            if read(OUT / "STAGE2.json")["status"] == "PASS":
                main_runs()
                optional()
        stopped_stages()
