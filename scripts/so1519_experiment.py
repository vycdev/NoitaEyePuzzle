"""Qualify and compare deterministic hidden-letter orders on archived practice puzzles."""
from dataclasses import replace
from functools import cache
from importlib.metadata import version
from pathlib import Path
import shutil
import signal
import sys

from so1519_base import (CAP, GIB, LB, LIMIT, MINIMUM, OUT, PYTHON, ROOT, TEXT_CAP, WORK, awake,
                         checkpoint, child, elapsed, headroom, pin, read, root_export, setup,
                         verify, write)
from so1519_build import MODULE
from so1519_order import ORDERS, REPEATS, WINDOW, receipt

PAIRS = ROOT / "results/stallpair29_1515_20261120"
KNOWN = ROOT / "results/known25_1493_20261120"
FRESH = ROOT / "results/fresh25_1498_20261120"
WORKER = ROOT / "scripts/so1519_worker.py"
CLOSEOUT = 300
SLICE = 300
STALLED = ("German1", "English1", "Finnish1", "EnglishDev")
SOLVED = ("German2", "English2")
LABELS = dict(zip(STALLED + SOLVED, ("1510/p0", "1498/fresh_en0", "1493-dev/opened_fi1",
                                    "1493-pilot/dev_EN_a", "1510/p2", "1498/fresh_en1"), strict=True))
INVENTORY = {"German1": (LB / "STAGE2_POOLS.json", "p0"),
             "German2": (LB / "STAGE2_POOLS.json", "p2"),
             "Shuffle": (LB / "STAGE2_POOLS.json", "shuffle"),
             "English1": (FRESH / "FRESH_ROOTS.json", "fresh_en0"),
             "English2": (FRESH / "FRESH_ROOTS.json", "fresh_en1"),
             "Finnish1": (KNOWN / "CONTROL_INPUTS.json", "opened_fi1"),
             "EnglishDev": (KNOWN / "CONTROL_INPUTS.json", "dev_EN_a")}


@cache
def archived(label):
    from sp1515_experiment import locate

    manifest, tag = INVENTORY[label]
    row = read(manifest)["cases"][tag]
    return locate(row["packet"]), locate(row["root"]), pin(manifest)


@cache
def answer(label):
    from sp1515_experiment import digest, locate, parent, regenerated
    from cl1466_engine import load_case
    from lo1505_common import physical

    packet, _, _ = archived(label)
    case = load_case(packet)
    if label in ("German1", "German2", "English1", "Finnish1"):
        expected = parent(label)
        assert pin(expected.packet)["sha256"] == pin(packet)["sha256"]
        key = expected.answer
        if label == "Finnish1":
            declared = read(KNOWN / "CONTROL_INPUTS.json")["answers"]["opened_fi1"]["answer"]
            assert key == read(locate(declared))
    elif label == "English2":
        grade, plan = read(FRESH / "FRESH_GRADE.json"), read(KNOWN / "FRESH_PLAN.json")
        assert grade["exact_input_regeneration"] and digest(grade["revealed_seeds"]) == plan["seeds_sha256"]
        key = regenerated(case, grade["revealed_seeds"]["fresh_en1"]["key_seed"])
        assert digest(key) == grade["answer_sha256"]["fresh_en1"]
    else:
        assert label == "EnglishDev"
        declared = read(KNOWN / "CONTROL_INPUTS.json")["answers"]["dev_EN_a"]["answer"]
        key = read(locate(declared))
    assert len(physical(case, key)) == 1027
    return key


@cache
def assets(label):
    from lb1510_sources import table
    from sp1515_experiment import score_assets

    if label not in {"German1", "German2", "Shuffle"}:
        return score_assets("Finnish1" if label == "Finnish1" else "English1")
    parent = "German2" if label == "German2" else "German1"
    receipt_path = ROOT / "generated/sp1515/score" / parent / "tables.json"
    if receipt_path.is_file():
        prior = read(receipt_path)
        verify(prior["source"])
        return "en", verify(prior["lm"]), verify(prior["model"])
    choice = "p0" if parent == "German2" else "p2"
    prior = read(LB / "STAGE2_PLAN.json")["sources"][choice]
    source = verify(prior["body"])
    directory = WORK / "score" / parent
    directory.mkdir(parents=True, exist_ok=True)
    lm, model = directory / "lm_en.bin", directory / "S_en.bin"
    table([source.read_text()], model)
    with model.open("rb") as stream:
        lm.write_bytes(stream.read(8 * sum(27**order for order in range(1, 5))))
    return "en", lm, model


@cache
def prepare(label):
    from cl1466_engine import load_case

    source, archived_root, provenance = archived(label)
    case = load_case(source)
    assert (case.n, case.a, case.readers) == (29, 27, [29 * x // 27 for x in range(27)])
    assert case.moves == {0: list(range(29))} and not case.names
    assert len(case.ciphertext) == 9 and sum(map(len, case.ciphertext)) == 1027
    directory = WORK / "inputs" / label
    directory.mkdir(parents=True, exist_ok=True)
    packet = directory / ("packet" + source.suffix)
    if not packet.exists():
        shutil.copyfile(source, packet)
    verify(pin(source), packet)
    existing = directory / "intake.json"
    if existing.is_file():
        record = read(existing)
        verify(record["packet"], packet)
        verify(record["root"])
        return record
    root, timing = root_export(case, directory)
    assert read(root)["root_domains"] == read(archived_root)["root_domains"], label
    if label == "English1":
        rebuilt = read(PAIRS / "BASELINE_SEALS.json")["English1-original"]["run"]
        assert read(root)["root_domains"] == read(verify(rebuilt["root"]))["root_domains"]
    _, lm, model = assets(label)
    record = dict(packet=pin(packet), original=pin(source), root=pin(root),
                  archived_root=pin(archived_root), root_child=timing, provenance=provenance,
                  scorer_assets=[pin(lm), pin(model)],
                  ranks={order: receipt(case, order) for order in ORDERS})
    write(existing, record)
    return record


def checked_child(directory, cap, backend, args):
    report = child(directory, cap, lambda _: [PYTHON, "-B", WORKER, backend, *args])
    if report["returncode"] or report["watchdog"]:
        raise RuntimeError(f"{directory.name} failed: {(directory / 'log').read_text()[-4000:]}")
    return report


def stage0():
    import pysolvers
    from rv1454_grade import GUARDS
    from sp1515_experiment import physical
    from cl1466_engine import load_case

    checkpoint("STAGE0_START", status="RUNNING")
    headroom(900)
    freeze = read(LB / "FREEZE.json")
    engine, exporter = verify(freeze["engine"]), verify(freeze["roots"]["search"])
    versions = dict(python=sys.version.split()[0], pysat=version("python-sat"), numpy=version("numpy"))
    assert versions == freeze["versions"]
    for spec in freeze["solver_dependencies"]:
        source = verify(spec)
        target = WORK / "solver/scripts" / source.name
        if not target.exists():
            shutil.copyfile(source, target)
        verify(spec, target)
    scorer = read(PAIRS / "STAGE1.json")["scorer_pins"]
    assert {row["path"] for row in scorer} == {"scripts/pf1474_select.py", "scripts/lf1458_grade.py",
                                               "scripts/lr1434_score.py", "scripts/rv1454_grade.py",
                                               "scripts/lb1394_common.py"}
    for spec in scorer:
        verify(spec)
    prior_guard = read(WORK.parent / "sp1515/runs/German1-original/decision.json")["guard"]
    verify(prior_guard, ROOT / GUARDS)
    inventory = {row["case"]: row["stall"] for row in read(PAIRS / "STAGE3.json")["observations"]
                 if row["group"] == "archive"}
    assert all(inventory[LABELS[name]] for name in STALLED)
    assert all(not inventory[LABELS[name]] for name in SOLVED)
    build = read(WORK / "native/build.json")
    verify(build["module"], MODULE)
    intake = prepare("German1")
    freeze_pins = [pin(ROOT / "scripts" / filename) for filename in
                   ("so1519_base.py", "so1519_order.py", "so1519_native.cpp", "so1519_native.hpp",
                    "so1519_build.py", "so1519_worker.py", "so1519_experiment.py")]
    checkpoint("FREEZE", status="FROZEN", prior_freeze=pin(LB / "FREEZE.json"),
               engine=pin(engine), exporter=pin(exporter), scorer=scorer, guard=prior_guard,
               installed_backend=pin(Path(pysolvers.__file__)), versions=versions,
               backend=build, task_code=freeze_pins, german1=intake, orders=list(ORDERS),
               copy_window=dict(length=WINDOW, repeats=REPEATS),
               single=dict(seconds=CAP, max_texts=TEXT_CAP), portfolio=dict(each=SLICE, max_unique=TEXT_CAP),
               cutoff=MINIMUM, archive_cases=LABELS,
               before_qualification=True)
    base = WORK / "qualification"
    result = {}
    for backend in ("stock", "patched"):
        output = base / (backend + "_toys.json")
        timing = checked_child(base / (backend + "_toys"), 150, backend, ["toys", output])
        result[backend] = dict(timing=timing, output=pin(output), toys=read(output)["toys"])
    stock, patched = (result[name]["toys"] for name in ("stock", "patched"))
    for plain, local in zip(stock, patched, strict=True):
        fields = ("hashes", "cnf", "sat", "key_sat")
        assert all(plain["orders"]["stock"][key] == local["orders"]["stock"][key] for key in fields)
        assert all(local["orders"][order]["cnf"] == plain["orders"]["stock"]["cnf"] for order in ORDERS)
    counts = {order: sum(row["orders"][order]["decision"]["changed"] for row in patched) for order in ORDERS}
    assert all(counts.values()), counts

    packet = verify(intake["packet"])
    truth = answer("German1")
    assert len(physical(load_case(packet), truth)) == 1027
    answer_file = base / "SUPPLIED.json"
    write(answer_file, truth)
    known = {}
    for order in ("stock", *ORDERS):
        output = base / ("supplied_" + order + ".json")
        backend = "stock" if order == "stock" else "patched"
        timing = checked_child(base / ("supplied_" + order), 120, backend,
                               ["supplied", packet, verify(intake["root"]), answer_file, output, order])
        record = read(output)
        assert record["exact_letters"] == 1027 and record["exact_messages"] == 9
        if known:
            assert all(record[k] == known["stock"]["check"][k] for k in ("cnf", "families", "topology"))
        known[order] = dict(timing=timing, check=record, output=pin(output))
    checkpoint("STAGE0", status="PASS", toys=len(patched), order_set_checks=len(patched) * len(ORDERS),
               brute_keys=sum(row["keys"] for row in patched), brute_texts=sum(row["texts"] for row in patched),
               decision_changes=counts, unchanged_backend_traces=len(patched), toy_details=result,
               supplied=known, exact_roundtrip=1027)


def search(label, slot, order, cap):
    intake = prepare(label)
    destination = WORK / "runs" / label / slot
    saved = destination / "run.json"
    if saved.is_file():
        return read(saved)
    packet, root = (verify(intake[field]) for field in ("packet", "root"))
    output = destination / "pool.json"
    if (destination / "child").exists():
        # A failed controller may leave a fully reaped child with a sealed pool.
        timing = read(destination / "child/child.json")
    else:
        verify(read(OUT / "FREEZE.json")["backend"]["module"], MODULE)
        timing = child(destination / "child", cap, lambda start: [
            PYTHON, "-B", WORKER, "patched", "search", packet, root, output, start + cap - 1,
            TEXT_CAP, start, order])
    raw = read(output) if output.is_file() else {}
    valid = (timing["watchdog"] in (None, "time") and
             (timing["returncode"] == 0 or timing["watchdog"] == "time") and
             raw.get("status") in {"CAPPED", "EXHAUSTED", "TEXT_LIMIT", "UNSAT", "UNSAT_ROOT"} and
             not raw.get("replay_rejections") and timing["reaped"])
    record = dict(order=order, cap=cap, evaluable=bool(valid), child=timing,
                  output=pin(output) if output.is_file() else None, status=raw.get("status"),
                  sat=raw.get("sat"), cnf=raw.get("initial_cnf"), hook=raw.get("decision_order"),
                  build_seconds=raw.get("build_and_root_seconds"),
                  first_model_seconds=raw.get("first_model_seconds"))
    write(saved, record)
    print(label, slot, record["status"], timing["awake_seconds"],
          "certs", len(raw.get("certificates", ())), flush=True)
    if not valid:
        print((destination / "child/log").read_text()[-2000:], flush=True)
    return record


def evaluate(label, arm, runs, *, offsets=None):
    from cl1466_engine import load_case
    from lo1505_common import agreement, decoded, eligible, physical
    from lr1434_score import Model
    from rv1454_grade import GUARDS
    import pf1474_select as c1

    offsets = offsets or [0] * len(runs)
    intake = prepare(label)
    case = load_case(verify(intake["packet"]))
    lang, lm, model = assets(label)
    score_case = replace(case, lm=str(lm), source_model=str(model))
    verified = []
    for run, offset in zip(runs, offsets, strict=True):
        raw = read(verify(run["output"])) if run["evaluable"] else {}
        certs = eligible(raw, run["cap"]) if raw else []
        entries = decoded(case, certs)
        verified.append([(entry, cert["seconds"] + raw["solver_startup_seconds"], offset)
                         for entry, cert in zip(entries, certs, strict=True)])

    pooled, emitted, pooled_times = [], set(), []
    scorer = Model(score_case)
    for stream in verified:
        for entry, seconds, offset in stream:
            if entry["flat"] in emitted or len(pooled) == TEXT_CAP:
                continue
            emitted.add(entry["flat"])
            text = entry["witness"]["plaintext"]
            pooled.append(dict(entry, rank=len(pooled) + 1, S=scorer.score(text, 5),
                               old4=scorer.score(text, 4)))
            pooled_times.append(seconds + offset)
    c1.ASSETS = lm.parent
    assert c1.language(score_case) == lang
    selection = c1.Pool(None, score_case, pooled, {})
    picked, rule = c1.choose_c1(selection, c1.ranked(selection))
    decision_path = WORK / "runs" / label / (arm + "_decision.json")
    decision = dict(selected_sha256=picked["text_sha256"] if picked else None, rule=rule,
                    assets=[pin(lm), pin(model)], guard=pin(ROOT / GUARDS), guard_language=lang,
                    pooled_text_sha256=[entry["text_sha256"] for entry in pooled],
                    output_seals=[run["output"] for run in runs])
    write(decision_path, decision)

    truth = None if label == "Shuffle" else physical(case, answer(label))
    agreement_times = [(agreement(entry, truth), seconds) for entry, seconds in zip(pooled, pooled_times, strict=True)]
    best = max((score for score, _ in agreement_times if score is not None), default=None)
    first = min((t for score, t in agreement_times if score is not None and score >= MINIMUM), default=None)
    picked_score = agreement(picked, truth)
    picked_t = next((t for item, t in zip(pooled, pooled_times, strict=True) if item is picked), None)
    if picked is not None and picked_t is None:
        picked_t = next(t for item, t in zip(pooled, pooled_times, strict=True)
                        if item["text_sha256"] == picked["text_sha256"])
    evaluable = all(run["evaluable"] for run in runs)
    each = []
    for run, stream in zip(runs, verified, strict=True):
        counts = [(agreement(entry, truth), t) for entry, t, _ in stream]
        each.append(dict(order=run["order"], seconds=run["child"]["awake_seconds"], certificates=len(counts),
                         best=max((score for score, _ in counts if score is not None), default=None),
                         first_qualifying=min((t for score, t in counts if score is not None and score >= MINIMUM),
                                              default=None)))
    result = dict(evaluable=evaluable, certificates=len(pooled), best_correct=best, first_qualifying_s=first,
                  c1=dict(rule=rule, correct=picked_score, certificate_s=picked_t, sha256=decision["selected_sha256"]),
                  rescue=evaluable and picked_score is not None and picked_score >= MINIMUM,
                  wrong_pick=picked is not None and (picked_score is None or picked_score < MINIMUM),
                  per_order=each, decisions=pin(decision_path), runs=runs)
    print(label, arm, best, first, rule, picked_score, flush=True)
    return result


def stage1():
    frozen = read(OUT / "FREEZE.json")
    for spec in frozen["task_code"]:
        verify(spec)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    headroom(3 * CAP + 60 + CLOSEOUT)
    checkpoint("STAGE1_START", status="RUNNING", freeze=pin(OUT / "FREEZE.json"))
    cases = {}
    for label in ("German1", "English1"):
        headroom(3 * CAP + 60 + CLOSEOUT)
        cases[label] = {}
        for order in ORDERS:
            run = search(label, order, order, CAP)
            cases[label][order] = evaluate(label, order, [run])
            checkpoint("STAGE1_PROGRESS", status="RUNNING", cases=cases)
        winners = [order for order in ORDERS if cases[label][order]["rescue"]]
        if winners:
            best = min(winners, key=lambda order: (cases[label][order]["c1"]["certificate_s"],
                                                   cases[label][order]["first_qualifying_s"],
                                                   ORDERS.index(order)))
            return checkpoint("STAGE1", status="PASS", cases=cases, pilot=label, chosen=best)
    status = "NEGATIVE" if all(row["evaluable"] for orders in cases.values() for row in orders.values()) else "INCOMPLETE"
    return checkpoint("STAGE1", status=status, cases=cases, pilot=None, chosen=None)


def portfolio(label):
    rows = [search(label, "P_" + order, order, SLICE) for order in ORDERS]
    return evaluate(label, "P", rows, offsets=[i * SLICE for i in range(len(ORDERS))])


def stage2(pilot):
    assert pilot["status"] == "PASS"
    winner, selected_case = pilot["chosen"], pilot["pilot"]
    grades = {label: {"W": orders[winner]} for label, orders in pilot["cases"].items()}
    omitted, deferred = [], []
    headroom(CAP + CLOSEOUT)
    checkpoint("STAGE2_START", status="FROZEN", winner=winner, pilot=selected_case, slice=SLICE,
               order=ORDERS, primary_stalls=list(STALLED[:3]), last_stall=STALLED[-1],
               controls=["German2", "Shuffle", "English2"], max_unique=TEXT_CAP,
               c1=read(OUT / "FREEZE.json")["scorer"], pilot_receipt=pin(OUT / "STAGE1.json"))

    def save():
        checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=grades, omitted=omitted, deferred=deferred)

    def room(seconds):
        return LIMIT - elapsed() >= seconds + CLOSEOUT and shutil.disk_usage(WORK).free >= 6 * GIB

    def trial(label, protected=0):
        group = grades.setdefault(label, {})
        reserve = 0 if (WORK / "inputs" / label / "intake.json").is_file() else 60
        if "W" not in group:
            if not room(CAP + reserve + protected):
                omitted.append([label, "W", "awake time or disk floor"])
                return
            group["W"] = evaluate(label, "W", [search(label, winner, winner, CAP)])
            save()
        if label in STALLED and group["W"]["rescue"]:
            deferred.append(label)
        elif room(CAP + protected):
            group["P"] = portfolio(label)
            save()
        else:
            omitted.append([label, "P", "awake time or disk floor"])

    # Reserve the first no-harm and shuffle before the optional controls.
    # The early stall arms are evaluated before the final archived stall.
    for label in STALLED[:3]:
        trial(label, protected=4 * CAP + 120)
    trial("German2", protected=2 * CAP + 60)
    for label in ("Shuffle", "EnglishDev", "English2"):
        trial(label)
    for label in deferred:
        if room(CAP):
            grades[label]["P"] = portfolio(label)
            save()
        else:
            omitted.append([label, "P", "deferred rescued case, remaining awake time or disk floor"])

    summary = {}
    for arm in ("W", "P"):
        present = {name: trials[arm] for name, trials in grades.items() if arm in trials}
        rescues = [name for name in STALLED if name in present and present[name]["rescue"]]
        no_harm = {name: present[name]["rescue"] if present[name]["evaluable"] else None
                   for name in SOLVED if name in present}
        null = present.get("Shuffle")
        silent = not null["wrong_pick"] if null and null["evaluable"] else None
        wrong = [name for name, grade in present.items() if grade["wrong_pick"]]
        passed = (len(rescues) >= 2 and no_harm.get("German2") is True and all(no_harm.values())
                  and silent is True and not wrong)
        summary[arm] = dict(rescues=rescues, no_harm=no_harm, shuffle_silent=silent,
                            wrong_picks=wrong, passed=passed)
    return checkpoint("STAGE2", status="PASS" if any(row["passed"] for row in summary.values()) else "FAIL",
                      cases=grades, omitted=omitted, summary=summary, winner=winner)


def main():
    setup()
    for name in ("SIGTERM", "SIGHUP", "SIGINT"):
        signal.signal(getattr(signal, name), lambda signum, _: prior_interrupt(signum))
    action, = sys.argv[1:]
    try:
        if action == "stage0":
            stage0()
        else:
            assert action == "run"
            pilot = stage1()
            if pilot["status"] == "PASS":
                stage2(pilot)
            else:
                checkpoint("STAGE2", status="CLOSED_BY_PILOT", reason=pilot["status"])
            checkpoint("STAGE3", status="READY_FOR_CLOSEOUT", recovered_from_blind_gate=False)
    except (Exception, KeyboardInterrupt) as error:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(error))
        raise


def prior_interrupt(signum):
    raise KeyboardInterrupt(f"signal {signum}")


if __name__ == "__main__":
    main()
