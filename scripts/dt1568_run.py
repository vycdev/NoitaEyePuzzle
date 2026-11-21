"""Run and record the staged synthetic DECKTEXT83 experiment."""
from dataclasses import replace
from math import exp, log
from pathlib import Path
import sys

from dt1568_runtime import CAP, CEILING, CLOSEOUT, GIB, OUT, PYTHON, ROOT, SIZES, STAGE1_BUDGET, WORK
from dt1568_runtime import awake, checkpoint, child, initialize, install_signal_handler, remaining, require_success, setup

setup()
install_signal_handler()

from cl1466_engine import load_case
from ds1484_packets import replay
from dt1568_prepare import (GEOMETRY, LANGUAGES, MODES, WORKER, inputs_at, matched_null,
                            relpin, stage0, write_case)
from nm1399_run import physical
from sc1409_replay_io import pin, read, text_hash, verify, write

PRICE = Path("results/eplus38_1490_20261120/SIZE.json")
KEYED_CAP = 120


def count(label, paths, deadline=None):
    dest = WORK / "outputs" / f"{label}.count.json"
    cap = 110 if deadline is None else min(110, deadline - awake() - 1)
    if cap <= 0:
        raise TimeoutError(f"Stage 1 has no awake time left for {label}")
    timing = child(f"{label}-count", cap, [PYTHON, "-B", WORKER, "count",
                   paths["packet"], paths["root"], dest], stage_deadline=deadline)
    require_success(timing)
    row = read(dest)
    estimate = round(row["cnf"]["clauses"] * read(PRICE)["historical_peak_bytes_per_clause"])
    return dict(row, estimated_search_peak_bytes=estimate, fits=estimate <= CEILING, timing=timing)


def power_fit(sizes, values):
    x, y = list(map(log, sizes)), list(map(log, values))
    xm, ym = sum(x) / len(x), sum(y) / len(y)
    denom = sum((v - xm)**2 for v in x)
    exponent = sum((a - xm) * (b - ym) for a, b in zip(x, y, strict=True)) / denom
    intercept = ym - exponent * xm
    error = sum((actual - intercept - exponent * size)**2 for size, actual in zip(x, y, strict=True))
    return dict(coefficient=exp(intercept), exponent=exponent,
                log_scale_r2=1 - error / sum((v - ym)**2 for v in y))


def local_paths(spec):
    return {kind: ROOT / verify(item)["path"] for kind, item in spec["files"].items()}


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    end = awake() + STAGE1_BUDGET
    plants = read(OUT / "STAGE0.json")["plants"]
    rows, growth, stops = {}, {}, {}
    for size in SIZES:
        rows[str(size)] = by_mode = {}
        for mode in MODES:
            cells = {}
            for lang in LANGUAGES:
                label = f"{size}-{lang}-{mode}"
                spec = plants[f"{size}-{lang}"]["modes"][mode]
                cells[lang] = dict(known=spec["known"], **count(label, local_paths(spec), end))
            peak = max(row["estimated_search_peak_bytes"] for row in cells.values())
            by_mode[mode] = dict(cells=cells, estimated_search_peak_bytes=peak, fits=peak <= CEILING,
                                 status="FIT" if peak <= CEILING else f"MEMORY-{size}")
        print("COUNT", size, *(by_mode[mode]["estimated_search_peak_bytes"] for mode in MODES), flush=True)
    for mode in MODES:
        growth[mode] = {unit: power_fit(SIZES, [
            max(row["cnf"][unit] for row in rows[str(n)][mode]["cells"].values())
            for n in SIZES]) for unit in ("variables", "clauses", "literals")}
        stops[mode] = [int(size) for size, modes in rows.items() if not modes[mode]["fits"]]
    history = read(PRICE)
    checkpoint("STAGE1", status="COMPLETE", search_runs=0, fit_ceiling_bytes=int(CEILING),
               historical_price_source=pin(PRICE), historical_peak_bytes_per_clause=history["historical_peak_bytes_per_clause"],
               formula_rows=rows, memory_sizes=stops, growth_log_log_ols_on_language_maxima=growth)


def grade(case, records, truth, known):
    if records and known < 1027:
        from lr1434_score import Model
        scorer = Model(case)
    else:
        scorer = None
    graded = []
    for cert in records:
        key = cert["witness"]
        text = key["plaintext"]
        assert len(replay(case.packet(), key)) == 1027
        physical(case.packet(), key, text, case.names, case.moves)
        assert cert["text_sha256"] == text_hash(text)
        correct = sum(a == b for row, target in zip(text, truth["plaintext"], strict=True)
                      for a, b in zip(row, target, strict=True))
        relabel = dict(zip(truth["q"], key["q"], strict=True))
        seen = {card for row in case.ciphertext for card in row}
        controls = dict(exact_moves=sum(a == b for a, b in zip(key["T"], truth["T"], strict=True)),
                        move_rows=case.a, exact_move_entries=sum(
                            a == b for row, target in zip(key["T"], truth["T"], strict=True)
                            for a, b in zip(row, target, strict=True)),
                        move_entries=case.n * case.a,
                        exact_reader_coordinates=case.a, reader_coordinates_supplied=True,
                        exact_reset_slots=sum(a == b for a, b in zip(key["q"], truth["q"], strict=True)),
                        reset_slots=case.n, exact_reset_slots_after_global_relabelling=case.n,
                        unchanged_seen_glyph_names=sum(relabel[glyph] == glyph for glyph in seen),
                        seen_glyph_names=len(seen))
        graded.append(dict(correct=correct, exact_reencrypted_messages=len(text),
                           exact_text=correct == 1027, text_sha256=cert["text_sha256"], key=controls,
                           hidden_correct=correct - known, hidden_total=1027 - known,
                           hidden_fourgram=scorer.score(text, 4) if scorer else None))
    return graded


def run(label, paths, answer, expected_cnf, null=False, *, watchdog_cap=CAP):
    dest = WORK / "outputs" / f"{label}.solver.json"
    print(f"SEARCH {label} (up to {watchdog_cap} awake s)", flush=True)
    timing = child(label, watchdog_cap, lambda t: [PYTHON, "-B", WORKER, "solve", paths["packet"],
                   paths["root"], dest, t + CAP - .8, t, 400 if null else 1])
    seal = relpin(dest) if dest.is_file() else None
    raw = read(dest) if seal is not None else {}
    if raw:
        assert raw["initial_cnf"] == expected_cnf
        assert "copy_ties" not in raw["initial_families"]
    case, truth = load_case(paths["packet"]), read(ROOT / verify(answer)["path"])
    known = sum(x is not None for line in case.crib for x in line)
    records = raw.get("certificates", [])
    eligible = [item for item in records if item["seconds"] + raw["solver_startup_seconds"] <= watchdog_cap
                and item["peak_rss_bytes"] < 4 * GIB]
    graded = grade(case, eligible, truth, known)
    status = raw.get("status")
    matched = any(row["exact_text"] for row in graded)
    capped = timing["watchdog"] == "time" or status == "CAPPED" and timing["returncode"] == 0
    if null:
        outcome = ("NULL-MATCH" if matched else "NULL-SILENT" if not graded and (
                   status in {"UNSAT", "UNSAT_ROOT"} or capped and raw) else
                   "NULL-OTHER" if graded else "NULL-INCONCLUSIVE")
    elif graded:
        outcome = "READ" if matched else "WRONG-TEXT"
    elif raw.get("replay_rejections", 0):
        outcome = "WRONG-CERTIFICATE"
    elif timing["watchdog"] == "memory":
        outcome = "RSS-WATCHDOG"
    elif capped:
        outcome = "HARD-LIMIT" if watchdog_cap < CAP else "WALL"
    elif status in {"UNSAT", "UNSAT_ROOT"}:
        outcome = "UNSAT"
    else:
        outcome = "ERROR"
    row = dict(outcome=outcome, timing=timing, sealed_output=seal, solver_status=status,
               complete_sat_models=raw.get("complete_sat_models"), conflicts=raw.get("sat", {}).get("conflicts"),
               first_certificate_awake_seconds=(raw["solver_startup_seconds"] + eligible[0]["seconds"]
                                                if graded else None),
               first_certificate_cpu_seconds=raw.get("first_certificate_cpu_seconds") if graded else None,
               certificates=len(graded), first_grade=graded[0] if graded else None,
               excluded_certificates=len(records) - len(eligible),
               exact_plant_certificates=sum(row["exact_text"] for row in graded),
               readable_hidden_score_count=sum(row["hidden_fourgram"] is not None and row["hidden_fourgram"] >= -2.46
                                               for row in graded),
               alternate_text_hashes=[row["text_sha256"] for row in graded if not row["exact_text"]],
               configured_search_cap_seconds=CAP, cap_reached=capped,
               cnf=raw.get("initial_cnf"), replay_rejections=raw.get("replay_rejections"),
               known_letters=known)
    checkpoint(f"RUN_{label}", **row)
    return row


def keyed(label, paths, answer):
    out = WORK / "outputs" / f"{label}.keyed.json"
    cap = min(KEYED_CAP, remaining() - CLOSEOUT - 1)
    if cap <= 1:
        return dict(status="NOT_RUN_HARD_LIMIT")
    timing = child(f"{label}-keyed", cap, [PYTHON, "-B", WORKER, "keyed",
                   paths["packet"], paths["root"], ROOT / answer["path"], out])
    value = read(out) if out.is_file() else dict(status="CAPPED" if timing["watchdog"] == "time" else "ERROR")
    return dict(value, answer_side_only=True, timing=timing)


def null_at(size, lang, plant, preflight):
    label = f"{size}-{lang}-null"
    base = plant["modes"]["7_8"]
    paths = local_paths(base)
    case = load_case(paths["packet"])
    geometry = read(GEOMETRY)
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    masked = [[-1 if x is None else x for x in row] for row in case.crib]
    shuffled, checks = matched_null(case.ciphertext, masked, protected, plant["seeds"]["shuffle"])
    assert shuffled != case.ciphertext
    target = inputs_at(label)
    write_case(replace(case, ciphertext=shuffled), target["packet"])
    target["root"] = paths["root"]
    precheck = count(label, target)
    checkpoint("NULL_INPUT", status="READY" if precheck["fits"] else "MEMORY",
               label=label, packet=relpin(target["packet"]), root=relpin(target["root"]),
               changed_by_message=checks, unchanged_prefix_letters=base["known"],
               shuffle_seed=plant["seeds"]["shuffle"], geometry_protected_cells=len(protected),
               cnf=precheck, matching_plant_preflight=preflight["7_8"]["cells"][lang]["cnf"])
    if not precheck["fits"]:
        return dict(outcome=f"MEMORY-{size}", cnf=precheck["cnf"])
    return run(label, target, plant["answer"], precheck["cnf"], null=True)


def stage2():
    assert read(OUT / "STAGE1.json")["status"] == "COMPLETE"
    checkpoint("STAGE2_START", status="RUNNING")
    plants = read(OUT / "STAGE0.json")["plants"]
    formulas = read(OUT / "STAGE1.json")["formula_rows"]
    ladder, reached, both, stop, wall = {}, None, None, None, None
    for size in SIZES:
        formula = formulas[str(size)]["full"]
        if not formula["fits"]:
            stop = f"MEMORY-{size}"
            break
        # Launch a size pair only if both children and any required suffix
        # control can receive the requested caps. The main ladder comes first.
        reserve = CAP + 30 if reached else 0
        if remaining() < 2 * CAP + CLOSEOUT + reserve:
            stop = f"TIME-BEFORE-{size}"
            break
        pair = {}
        misses = []
        for lang in LANGUAGES:
            label = f"{size}-{lang}"
            plant = plants[label]
            paths = local_paths(plant["modes"]["full"])
            row = run(f"{label}-full", paths, plant["answer"], formula["cells"][lang]["cnf"])
            pair[lang] = row
            if row["outcome"] != "READ":
                misses.append((lang, label, paths, plant["answer"]))
        for lang, label, paths, answer in misses:
            pair[lang]["planted_key_check"] = keyed(f"{label}-full", paths, answer)
        ladder[str(size)] = pair
        if len(misses) < len(LANGUAGES):
            reached = size
            if not misses:
                both = size
        else:
            wall = size if all(row["outcome"] == "WALL" for row in pair.values()) else None
            stop = f"WALL-{size}" if wall else f"BOTH-FAILED-{size}"
        checkpoint(f"LADDER_{size}", status=stop or "READ", rows=pair)
        if stop:
            break
    checkpoint("LADDER", status=stop or "COMPLETE", reached=reached, both=both, wall=wall, ladder=ladder)
    null = None
    if reached is not None:
        first = next(lang for lang in LANGUAGES if ladder[str(reached)][lang]["outcome"] == "READ")
        if remaining() >= CAP + CLOSEOUT + 15:
            null = null_at(reached, first, plants[f"{reached}-{first}"], formulas[str(reached)])
        else:
            null = dict(outcome="NOT_RUN_HARD_LIMIT")
    checkpoint("STAGE2", status=stop or "COMPLETE", reached=reached, both=both, wall=wall, null=null,
               reached_languages=[lang for lang in LANGUAGES if ladder[str(reached)][lang]["outcome"] == "READ"]
               if reached is not None else [], ladder=ladder)


def stage3(*, resume=False):
    ladder = read(OUT / "STAGE2.json")
    checkpoint("STAGE3_RESUME" if resume else "STAGE3_START", status="RUNNING")
    size = ladder["both"]
    if size is None:
        checkpoint("STAGE3", status="NO_BILINGUAL_FULL_TEXT_READ")
        return
    formula = read(OUT / "STAGE1.json")["formula_rows"][str(size)]["7_8"]
    if not formula["fits"]:
        checkpoint("STAGE3", status=f"MEMORY-{size}", size=size)
        return
    plants, rows = read(OUT / "STAGE0.json")["plants"], {}
    if resume:
        prior = read(OUT / "STAGE3.json")
        assert prior["status"] == "HARD_LIMIT" and prior["size"] == size
        rows = prior["rows"]
    for lang in LANGUAGES:
        if lang in rows:
            continue
        if not resume and remaining() < CAP + CLOSEOUT:
            checkpoint("STAGE3", status="HARD_LIMIT", size=size, rows=rows)
            return
        label = f"{size}-{lang}"
        plant = plants[label]
        paths = local_paths(plant["modes"]["7_8"])
        cap = min(CAP, int(remaining() - CLOSEOUT - 2)) if resume else CAP
        if cap <= 0:
            checkpoint("STAGE3", status="HARD_LIMIT", size=size, rows=rows)
            return
        rows[lang] = run(f"{label}-7_8", paths, plant["answer"], formula["cells"][lang]["cnf"],
                         watchdog_cap=cap)
    status = "HARD_LIMIT" if any(row["outcome"] == "HARD-LIMIT" for row in rows.values()) else "COMPLETE"
    checkpoint("STAGE3", status=status, size=size, rows=rows)


if __name__ == "__main__":
    for action in sys.argv[1:]:
        if action == "init":
            initialize()
            continue
        try:
            if action == "stage3-resume":
                stage3(resume=True)
            else:
                {"stage0": stage0, "stage1": stage1, "stage2": stage2, "stage3": stage3}[action]()
        except Exception as exc:
            checkpoint(f"{action.upper()}_ERROR", status=type(exc).__name__, detail=str(exc))
            raise
