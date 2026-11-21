"""Prepare and supervise the NAMEVOTE83 practice trials."""
from dataclasses import replace
from pathlib import Path
import shutil
import sys

from nv1574_runtime import CAP, CEILING, OUT, PYTHON, ROOT, WORK
from nv1574_runtime import CLOSEOUT, child, remaining, stamp
from cl1466_engine import load_case
from ds1484_packets import replay
from dt1568_prepare import GEOMETRY, matched_null, write_case
from nm1399_run import physical
from nv1574_votes import MAX_CORE_ROUNDS, first_emission_votes
from sc1409_replay_io import pin, read, text_hash, verify, write

LANE = ROOT.with_name("NoitaEyePuzzle-lane3")
COMPACT = ROOT / "results/compact83_1571_20261121"
DECKTEXT = ROOT / "results/decktext83_1568_20261121"
WORKER = ROOT / "scripts/nv1574_worker.py"


def relative(path):
    return str(path.relative_to(ROOT))


def inputs(label):
    return WORK / "inputs" / f"{label}.json", WORK / "inputs" / f"{label}.root.json"


def answer(label):
    return WORK / "answers" / f"{label}.json"


def copy(spec, source, target):
    shutil.copyfile(source, target)
    return verify(dict(spec, path=relative(target)))


def precheck(label, cap, action, *args):
    target = WORK / "outputs" / f"{label}.json"
    timing = child(label, cap, [PYTHON, "-B", WORKER, action, *args, target])
    if timing["returncode"] or timing["watchdog"] or not target.is_file():
        log = ROOT / timing["log"]["path"]
        raise RuntimeError(f"{label}: {timing}\n{log.read_text()[-3000:]}")
    return dict(read(target), timing=timing)


def stage0():
    stamp("STAGE0_START", status="RUNNING")
    assert shutil.disk_usage(WORK).free >= CEILING
    for path in ("notes/IDEAS.md", "data/research-map.json"):
        contents = (ROOT / path).read_text().lower()
        assert "namevote83" not in contents and "1574-namevote" not in contents
    frozen = [
        verify(dict(spec, path=relative(WORK / "frozen" / Path(spec["path"]).name)))
        for spec in read(COMPACT / "FREEZE.json")["code"]
    ]
    packets = {}
    for label, plant in read(DECKTEXT / "STAGE0.json")["plants"].items():
        spec = plant["answer"]
        packets[label] = dict(answer=copy(spec, LANE / spec["path"], answer(label)), modes={})
        for mode, entry in plant["modes"].items():
            packets[label]["modes"][mode] = {
                kind: copy(spec, LANE / spec["path"], WORK / "inputs" / Path(spec["path"]).name)
                for kind, spec in entry["files"].items()
            }
    baseline = read(COMPACT / "STAGE2.json")["rows"]["29"]["full"]["cells"]["en"]["compact"]
    counts = precheck("29-en-compact-count", 180, "count", *inputs("29-en-full"))
    assert all(counts[field] == baseline[field] for field in ("cnf", "families", "topology"))
    keyed = {}
    for n in (29, 43, 83):
        for lang in ("en", "fi"):
            label = f"{n}-{lang}"
            keyed[label] = precheck(f"{label}-keyed", 240, "keyed",
                                    *inputs(f"{label}-full"), answer(label))
            print("KEYED", label, flush=True)
    stamp("STAGE0", status="PASS", compact_code=frozen, packets=packets,
          baseline=relative(COMPACT / "STAGE2.json"), counts=counts, planted=keyed)


def stage1():
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    stamp("STAGE1_START", status="RUNNING")
    toys = precheck("toys", 240, "toy")
    assert toys["status"] == "PASS"
    grades = {}
    for n in (29, 43, 83):
        for lang in ("en", "fi"):
            label = f"{n}-{lang}"
            packet, root_path = inputs(label + "-full")
            case = load_case(packet)
            masks = read(root_path)["root_domains"]
            root_masks = masks[case.a * n:(case.a + 1) * n]
            votes, evidence = first_emission_votes(case.n, case.ciphertext, case.crib, case.readers)
            truth = read(answer(label))
            right = sum(truth["q"][slot] == glyph for glyph, slot in votes.items())
            assert all(x is not None for row in case.crib for x in row)
            grades[label] = dict(cards=n, voted=len(votes), correct=right, coverage=len(votes) / n,
                                 accuracy=right / len(votes) if votes else None,
                                 root_fixed=sum(root_masks[slot] == 1 << glyph
                                                for glyph, slot in votes.items()),
                                 root_excluded=sum(not root_masks[slot] & (1 << glyph)
                                                   for glyph, slot in votes.items()),
                                 votes=votes, **evidence)
    stamp("STAGE1", status="PASS", toys=toys, grades=grades)
    sources = sorted((ROOT / "scripts").glob("nv1574_*.py"))
    frozen_inputs = [OUT / "PLAN.md", OUT / "STAGE0.json", OUT / "STAGE1.json"]
    evidence = [COMPACT / name for name in ("CERT_29-en-full-compact_1.json",
                                           "RUN_29-en-full-compact.json", "RUN_29-en-full-stock.json",
                                           "RUN_43-en-full.json")]
    evidence += [DECKTEXT / "STAGE0.json", DECKTEXT / "RUN_43-fi-full.json"]
    stamp("FREEZE", status="FROZEN", code=[pin(relative(p)) for p in sources],
          inputs=[pin(relative(p)) for p in [*frozen_inputs, *evidence, ROOT / GEOMETRY]],
          compact_code=stage["compact_code"], cap_awake_seconds=CAP, max_core_rounds=MAX_CORE_ROUNDS,
          rss_ceiling_bytes=CEILING, disk_floor_bytes=CEILING, child_threads=1)


def check_freeze():
    frozen = read(OUT / "FREEZE.json")
    for field in ("code", "inputs", "compact_code"):
        for spec in frozen[field]:
            verify(spec)
    assert frozen["cap_awake_seconds"] == CAP and frozen["max_core_rounds"] == MAX_CORE_ROUNDS


def verify_trial(plant, mode):
    stage = read(OUT / "STAGE0.json")["packets"][plant]
    for kind in ("packet", "root"):
        verify(stage["modes"][mode][kind])
    verify(stage["answer"])


def grade(case, cert, truth):
    witness = cert["witness"]
    text = witness["plaintext"]
    assert len(replay(case.packet(), witness)) == 1027
    physical(case.packet(), witness, text, case.names, case.moves)
    assert cert["text_sha256"] == text_hash(text)
    marks = [(x == y, given is None)
             for body, planted, crib in zip(text, truth["plaintext"], case.crib, strict=True)
             for x, y, given in zip(body, planted, crib, strict=True)]
    return dict(correct=sum(right for right, _ in marks),
                hidden_correct=sum(right and hidden for right, hidden in marks),
                hidden_total=sum(hidden for _, hidden in marks),
                replayed_messages=len(text), reset_correct=sum(x == y for x, y in
                    zip(witness["q"], truth["q"], strict=True)),
                move_rows_correct=sum(x == y for x, y in zip(witness["T"], truth["T"], strict=True)),
                text_sha256=cert["text_sha256"])


def search(label, packet, root, truth_path, *, match_baseline=False, null=False):
    check_freeze()
    if remaining() < CAP + CLOSEOUT:
        return stamp(f"RUN_{label}", status="NOT_RUN_TIME_LIMIT", cap_awake_seconds=CAP,
                     needed_awake_seconds=CAP + CLOSEOUT)
    if shutil.disk_usage(WORK).free < CEILING:
        return stamp(f"RUN_{label}", status="NOT_RUN_DISK_FLOOR", cap_awake_seconds=CAP)
    target = WORK / "outputs" / f"{label}.solver.json"
    print(f"SEARCH {label} ({CAP} awake s)", flush=True)
    timing = child(label, CAP, lambda t: [PYTHON, "-B", WORKER, "solve", packet, root,
                                          target, t + CAP - .8, t])
    raw = read(target) if target.is_file() else {}
    case = load_case(packet)
    votes, _ = first_emission_votes(case.n, case.ciphertext, case.crib, case.readers)
    truth = read(truth_path)
    correct = sum(truth["q"][slot] == glyph for glyph, slot in votes.items())
    if raw:
        assert {int(glyph): slot for glyph, slot in raw["voting"]["votes"].items()} == votes
    certificates = [cert for cert in raw.get("certificates", [])
                    if cert["seconds"] + raw["solver_startup_seconds"] <= CAP
                    and cert["peak_rss_bytes"] < CEILING]
    assert len(certificates) <= 1
    rated, comparison = None, None
    if certificates:
        cert = certificates[0]
        rated = grade(case, cert, truth)
        write(OUT / f"CERT_{label}.json", cert)
        if match_baseline:
            earlier = read(COMPACT / "CERT_29-en-full-compact_1.json")
            other = earlier["witness"]
            physical(case.packet(), other, other["plaintext"], case.names, case.moves)
            comparison = dict(witness_equal=cert["witness"] == other,
                              plaintext_equal=cert["witness"]["plaintext"] == other["plaintext"],
                              reset_equal=cert["witness"]["q"] == other["q"],
                              rows_equal=cert["witness"]["T"] == other["T"],
                              earlier_certificate=pin(relative(COMPACT / "CERT_29-en-full-compact_1.json")))
    solver_status = raw.get("status")
    if certificates:
        status = "NULL_CERTIFICATE" if null else "READ" if rated["correct"] == 1027 else "LEGAL_ALTERNATIVE"
    elif timing["watchdog"] == "memory":
        status = "RSS_WATCHDOG"
    elif solver_status in ("UNSAT", "UNSAT_ROOT") and not timing["returncode"]:
        status = solver_status
    elif timing["watchdog"] == "time" or (solver_status == "CAPPED" and not timing["returncode"]):
        status = "WALL"
    else:
        status = "ERROR"
    error = (ROOT / timing["log"]["path"]).read_text()[-2500:] if status == "ERROR" else None
    return stamp(f"RUN_{label}", status=status, solver_status=solver_status, timing=timing, error=error,
                 solver_hash=pin(relative(target)) if raw else None, initial_cnf=raw.get("initial_cnf"),
                 final_cnf=raw.get("current_cnf"), topology=raw.get("topology"), sat=raw.get("sat"),
                 replay_rejections=raw.get("replay_rejections"), vote_trace=raw.get("voting"),
                 vote_grade=dict(cards=case.n, voted=len(votes), correct=correct),
                 first_certificate_awake_seconds=(certificates[0]["seconds"] + raw["solver_startup_seconds"]
                                                  if certificates else None),
                 first_certificate_cpu_seconds=raw.get("first_certificate_cpu_seconds"),
                 certificates=len(certificates), first=rated, baseline_certificate=comparison)


def trial(plant, mode="full", *, match_baseline=False):
    verify_trial(plant, mode)
    label = f"{plant}-{mode}"
    if (OUT / f"RUN_{label}.json").is_file():
        return read(OUT / f"RUN_{label}.json")
    return search(label, *inputs(label), answer(plant), match_baseline=match_baseline)


def stage2():
    check_freeze()
    stamp("STAGE2_START", status="RUNNING")
    pilot = trial("29-en", match_baseline=True)
    if pilot["status"] == "ERROR":
        raise RuntimeError(f"Pilot solver error: {pilot['error']}")
    wide = trial("43-en")
    if wide["status"] == "ERROR":
        raise RuntimeError(f"43 English solver error: {wide['error']}")
    votes = read(OUT / "STAGE1.json")["grades"]["43-en"]
    powered = votes["coverage"] >= .40 and (votes["accuracy"] or 0) >= .95
    expected = read(COMPACT / "RUN_43-en-full.json")
    baseline = {field: expected[field] for field in ("status", "certificates",
                                                      "first_certificate_awake_seconds")}
    baseline["cap_awake_seconds"] = expected["timing"]["budget_seconds"]
    baseline["peak_rss_bytes"] = expected["timing"]["peak_rss_bytes"]
    prior_pilot = read(COMPACT / "RUN_29-en-full-compact.json")
    best_pilot = read(COMPACT / "RUN_29-en-full-stock.json")
    first = pilot["first_certificate_awake_seconds"]
    stamp("STAGE2", status="POWER_PASS" if powered else "NAMEVOTE-WEAK", power_pass=powered,
          threshold=dict(coverage=.40, accuracy=.95), pilot=pilot["status"],
          pilot_match=pilot.get("baseline_certificate"), english_43=wide["status"],
          english_43_baseline=baseline,
          pilot_speedup=prior_pilot["first_certificate_awake_seconds"] / first if first else None,
          pilot_speedup_best=best_pilot["first_certificate_awake_seconds"] / first if first else None)


def null_trial(plant):
    verify_trial(plant, "7_8")
    label = f"{plant}-null"
    packet, root = inputs(f"{plant}-7_8")
    case = load_case(packet)
    geometry = read(GEOMETRY)
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    seed = read(DECKTEXT / "STAGE0.json")["plants"][plant]["seeds"]["shuffle"]
    masked = [[-1 if letter is None else letter for letter in row] for row in case.crib]
    ciphertext, changes = matched_null(case.ciphertext, masked, protected, seed)
    assert ciphertext != case.ciphertext
    target, _ = inputs(label)
    write_case(replace(case, ciphertext=ciphertext), target)
    stamp("NULL_INPUT", status="READY", packet=pin(relative(target)), root=pin(relative(root)),
          seed=seed, changes=changes, protected_cells=len(protected))
    return search(label, target, root, answer(plant), null=True)


def stage3():
    pilot = read(OUT / "STAGE2.json")
    check_freeze()
    stamp("STAGE3_START", status="RUNNING", power_pass=pilot["power_pass"])
    results = {"29-en": pilot["pilot"], "43-en": pilot["english_43"]}
    if pilot["power_pass"]:
        for language in ("en", "fi"):
            label = f"83-{language}"
            results[label] = trial(label)["status"]
        if (all(results[f"83-{lang}"] in ("WALL", "RSS_WATCHDOG") for lang in ("en", "fi"))
                and results["43-en"] == "READ"):
            needed = 3 * CAP + CLOSEOUT
            results["57-en"] = (trial("57-en")["status"] if remaining() >= needed
                                else "NOT_RUN_TIME_LIMIT_WITH_TWO_CONTROLS_RESERVED")
    else:
        results["43-fi"] = trial("43-fi")["status"]

    eligible = [label for label, status in results.items() if status == "READ"]
    selected = max(eligible, key=lambda label: (int(label.split("-")[0]), label.endswith("-en")),
                   default=None)
    null = null_trial(selected)["status"] if selected else "NO_CERTIFIED_SIZE"
    stamp("STAGE3", status="COMPLETE", full_text=results, selected=selected, null=null,
          wide_search_rule="power passed" if pilot["power_pass"] else "power failed, 43 only")


def stage4():
    prior = read(OUT / "STAGE3.json")
    check_freeze()
    selected = prior["selected"]
    stamp("STAGE4_START", status="RUNNING", selected=selected)
    if selected:
        row = trial(selected, "7_8")
        stamp("STAGE4", status=row["status"], selected=selected, first=row.get("first"),
              full_text=prior["full_text"], null=prior["null"])
    else:
        stamp("STAGE4", status="NO_CERTIFIED_SIZE")


def main():
    for action in sys.argv[1:]:
        try:
            globals()[action]()
        except Exception as exc:
            stamp(action.upper() + "_ERROR", status=type(exc).__name__, detail=str(exc))
            raise


if __name__ == "__main__":
    main()
