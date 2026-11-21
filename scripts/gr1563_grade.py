"""Verify the COREGATE360 seal and independently replay and grade every witness."""
from collections import Counter
from hashlib import sha256
from itertools import chain
import json
import mmap
from pathlib import Path
import sys

from gr1563_runtime import GIB, GRADE, ROOT, START, check, checkpoint, load, pin, write

JOB = ROOT.with_name("NoitaEyePuzzle-longjob-coregate360_1551_20261121")
CASE = Path("results/coregate360_1551_20261121")
BULK = CASE / "generated"
SOLVER = Path("generated/cg1551/solver")
ANSWERS = Path("generated/cg1551/evaluator")
GUARDS = Path("results/guard38_1404_20261118/GUARD_THRESHOLDS.json")
TERMINAL = {"CAPPED", "TEXT_LIMIT", "EXHAUSTED", "UNSAT", "UNSAT_ROOT"}


def verified(record, base, expected=None):
    rel = Path(record["path"])
    path = base / rel
    assert not rel.is_absolute() and path.resolve().is_relative_to(base), rel
    assert expected is None or rel == expected, (rel, expected)
    assert pin(path, base) == record, rel
    return path


def verify_seal():
    seal_path = JOB / BULK / "OUTPUT_SEAL.json"
    seal = load(seal_path)
    for field, basename in (("plan", "PLAN.md"), ("panel", "COHORT.json"),
                            ("protocol", "PROTOCOL.json")):
        rel = CASE / basename
        source = verified(seal[field], JOB, rel)
        local = verified(seal[field], ROOT, rel)
        assert source.read_bytes() == local.read_bytes(), rel
    protocol = load(ROOT / CASE / "PROTOCOL.json")
    panel = load(ROOT / CASE / "COHORT.json")
    order = protocol["order"]
    assert order == panel["order"] == seal["order"] and len(order) == 8
    assert set(order) == set(seal["completed"]) == set(panel["cells"])
    frozen = load(ROOT / CASE / "PINS.json")["frozen"]
    ties_digest = "afa01e4f3af074ee0c3c3387a02aed507ff25538c57332a7aa4a6d22cd286342"
    assert pin(JOB / SOLVER / "CORE_TIES.json", JOB)["sha256"] == ties_digest

    rows = {}
    for label in order:
        folder = BULK / "cells" / label
        row = load(verified(seal["completed"][label], JOB, folder / "COMPLETE.json"))
        cell = panel["cells"][label]
        assert row["label"] == label and row["cell"] == cell
        assert row["status"] in {"DONE", "ERROR"} and row["timing"]["reaped"]
        attempt = folder / row["attempt"]
        assert attempt.parent == folder and attempt.name.startswith("attempt-")
        for field, suffix in (("raw", "outputs/pool.json"),
                              ("admitted_pool", "certificates/pool.jsonl")):
            if row.get(field):
                verified(row[field], JOB, attempt / suffix)
        if row["C1"]:
            verified(row["C1"]["witness"], JOB, attempt / "C1.json")
        if row["timing"].get("log"):
            verified(row["timing"]["log"], JOB, attempt / "worker.log")
        for field in ("packet", "root", "prefix"):
            verified(cell[field], JOB)
        rows[label] = row
    # Bind the two table pairs and selector inputs to their original pins.
    paths = [GUARDS, *(SOLVER / "assets" / f"{table}_{lang}.bin"
                     for lang in ("en", "fi") for table in ("lm", "S"))]
    asset_records = load(ROOT / CASE / "PINS.json")["solver_export"]
    for path in paths:
        records = frozen if path == GUARDS else asset_records
        matches = [r for r in records if Path(r["path"]) == path]
        assert len(matches) == 1, path
        verified(matches[0], ROOT if path == GUARDS else JOB)

    return seal_path, seal, protocol, panel, rows


def verify_key(case, key, groups, framing):
    n, a, readers = case.n, case.a, case.readers
    assert (n, a, readers) == (framing["n"], framing["a"], framing["readers"])
    q, moves, text = (key[k] for k in ("q", "T", "plaintext"))
    sites = list(range(n))
    assert sorted(q) == sites and len(moves) == a and moves[0] == sites
    for letter, row in enumerate(moves):
        assert sorted(row) == sites
        changed = [j for j in sites if row[j] != j]
        assert len(changed) in (0, 3, 4)
        assert len(changed) != 4 or all(row[row[j]] == j for j in changed)
        assert all((row[j] + 1) % n != readers[letter] for j in readers)
    assert all(q[j] == x for j, x in case.names.items())
    assert all(moves[j] == row for j, row in case.moves.items())
    assert list(map(len, text)) == framing["lengths"]
    assert all(len({text[b][i] for b, i in group}) == 1 for group in groups)

    for plain, cipher, crib in zip(text, case.ciphertext, case.crib, strict=True):
        deck = q[:]
        for letter, glyph, known in zip(plain, cipher, crib, strict=True):
            assert 0 <= letter < a and (known is None or known == letter)
            assert deck[readers[letter]] == glyph
            # Rotate explicitly, then apply the published destination-to-source move.
            rotated = deck[1:] + deck[:1]
            deck = [rotated[j] for j in moves[letter]]
    return bytes(chain.from_iterable(text))


def choose_c1(entries, case, floor):
    from lb1394_common import select_r2
    from rv1454_grade import R0_MARGIN, gram_score

    ordered = sorted(entries, key=lambda e: (-e["S"], e["rank"]))[:20]
    if not ordered:
        return None, "abstain"
    r2 = select_r2([(entry, entry["flat"]) for entry in ordered])
    if r2:
        return r2, "R2"
    top = ordered[0]
    language = Path(case.lm).stem.removeprefix("lm_")
    guard = load(ROOT / GUARDS)["cutoffs"]["worst_message"][language]
    crib = dict(crib=[[-1 if x is None else x for x in row] for row in case.crib])
    with Path(case.lm).open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as table:
        mean, worst = gram_score(top["key"]["plaintext"], crib, table, 4)
    assert abs(mean - top["old4"]) < 1e-10
    if (len(ordered) == 1 or top["S"] - ordered[1]["S"] > R0_MARGIN) and mean >= floor and worst >= guard:
        return top, "guarded R0"
    return None, "abstain"


def compare(left, right, path=""):
    if isinstance(left, dict) and isinstance(right, dict):
        return [diff for k in sorted(left.keys() | right.keys())
                for diff in compare(left.get(k), right.get(k), f"{path}/{k}")]
    if left != right:
        return [dict(field=path, independent=left, archived=right)]
    return []


def grade(seal_path, protocol, panel, complete):
    from lr1434_score import Model
    from sc1409_replay_io import parse, text_hash

    rules, framing = protocol["rule"], protocol["framing"]
    floor = rules["readability_fourgram_floor"]
    groups = load(JOB / SOLVER / "CORE_TIES.json")["nonsingleton_classes"]
    opened = check()["utc"]
    grades, audit, differences = {}, {}, []
    counts = Counter()
    for label, row in complete.items():
        check()
        root = label.removesuffix("-shuffle")
        kind = panel["cells"][label]["kind"]
        case = parse(JOB / row["cell"]["packet"]["path"])
        case.lm, case.source_model = (str(JOB / SOLVER / "assets" / Path(p).name)
                                      for p in (case.lm, case.source_model))
        expected_ct = "ciphertext_sha256" if kind == "root" else "shuffle_ciphertext_sha256"
        assert text_hash(case.ciphertext) == panel["roots"][root][expected_ct]
        assert list(map(len, case.ciphertext)) == framing["lengths"]
        assert [sum(x is not None for x in body) for body in case.crib] == protocol["prefixes"]
        reference = None
        if kind == "root":
            answer = ROOT / ANSWERS / f"{label}.json"
            assert pin(answer)["sha256"] == panel["answers_sha256"][label]
            reference = verify_key(case, load(answer), groups, framing)

        timing = row["timing"]
        raw = load(JOB / row["raw"]["path"]) if row["raw"] else {}
        assert not raw.get("replay_rejections", 0)
        startup = raw.get("solver_startup_seconds", 0)
        raw_pool = raw.get("certificates", [])
        accepted = [r for r in raw_pool if r["seconds"] + startup <= timing["budget_seconds"]
                    and r["peak_rss_bytes"] < 4 * GIB]
        assert len(accepted) <= protocol["arm"]["max_texts"]
        sealed_pool = ([json.loads(line) for line in
                        (JOB / row["admitted_pool"]["path"]).read_text().splitlines()]
                       if row.get("admitted_pool") else [])
        if accepted != sealed_pool:
            differences.append(dict(field=f"/{label}/sealed_pool",
                                    independent=len(accepted), archived=len(sealed_pool),
                                    same_order_and_contents=False))
        model = Model(case) if accepted else None
        entries, seen = [], set()
        admitted_ids = {id(cert) for cert in accepted}
        replay_pool = raw_pool if accepted == sealed_pool else raw_pool + sealed_pool
        for cert in replay_pool:
            check()
            key = cert["witness"]
            flat = verify_key(case, key, groups, framing)
            assert sha256(flat).hexdigest() == cert["text_sha256"]
            if id(cert) not in admitted_ids:
                continue
            assert flat not in seen
            seen.add(flat)
            entries.append(dict(rank=len(entries) + 1, text_sha256=cert["text_sha256"], flat=flat,
                                key=key, old4=model.score(key["plaintext"], 4), S=model.score(key["plaintext"], 5)))
        first_cert = accepted[0] if accepted else {}
        first_attempt = startup + first_cert["seconds"] if accepted else None
        first = row["charged_prior_seconds"] + first_attempt if accepted else None
        readable = sum(entry["old4"] >= floor for entry in entries)
        picked, rule = choose_c1(entries, case, floor)
        if row["C1"] is not None:
            sealed_pick = load(JOB / row["C1"]["witness"]["path"])
            sealed_flat = verify_key(case, sealed_pick, groups, framing)
            assert sha256(sealed_flat).hexdigest() == row["C1"]["text_sha256"]
            if picked is None or picked["flat"] != sealed_flat or picked["rank"] != row["C1"]["rank"]:
                differences.append(dict(field=f"/{label}/completion_C1",
                                        independent=picked["rank"] if picked else None,
                                        archived=row["C1"]["rank"]))
        elif picked is not None:
            differences.append(dict(field=f"/{label}/completion_C1",
                                    independent=picked["rank"], archived=None))

        solver_status = raw.get("status")
        terminal = timing["watchdog"] == "time" or (
            timing["watchdog"] is None and timing["returncode"] == 0 and solver_status in TERMINAL)
        status = "DONE" if terminal and (not raw or raw["arm"] == protocol["arm"]["name"]) else "ERROR"
        report = dict(kind=kind, status=status, C1=None, first_certificate_seconds=first,
                      attempt_first_certificate_seconds=first_attempt,
                      first_under_1500=None if first is None else first < 1500,
                      first_under_4200=None if first is None else first < 4200,
                      admitted=len(entries), readable=readable, attempt=row["attempt"],
                      C1_rule=rule if raw else None, solver_status=solver_status)
        if picked:
            report["C1"] = {k: picked[k] for k in ("text_sha256", "rank")}
            report["C1"]["exact_messages"] = len(case.ciphertext)
            if reference is not None:
                residual = [i for i, (a, b) in enumerate(zip(reference, picked["flat"], strict=True)) if a != b]
                correct = len(reference) - len(residual)
                report["C1"].update(correct=correct, total=len(reference), ciphertext_equivalent=True,
                                    certified_residual_positions=residual)
                counts["hits" if correct >= rules["min_correct"] else "wrong"] += 1
            else:
                counts["wrong"] += 1
        if kind == "shuffle":
            report["silent"] = status == "DONE" and bool(raw) and picked is None and readable == 0
            counts["silent"] += report["silent"]
        grades[label] = report
        audit[label] = dict(raw_certificates=len(raw_pool), sealed_pool_certificates=len(sealed_pool),
                            admitted_messages_replayed=9 * len(entries),
                            planted_key_messages_replayed=9 if reference is not None else None,
                            first_certificate_cpu_seconds=first_cert.get("cpu_seconds"),
                            certificate_fields=sorted(first_cert), cell_cpu_seconds=timing.get("cpu_seconds"),
                            cell_awake_seconds=timing["awake_seconds"], exit_receipt=timing)
        for field in ("admitted", "readable", "solver_status", "status", "C1_rule"):
            differences.extend(compare(report[field], row.get(field), f"/{label}/completion/{field}"))
        differences.extend(compare(first, row.get("first_certificate_including_prior_seconds"),
                                   f"/{label}/completion/first_certificate_seconds"))

    passed = counts["hits"] >= rules["required_hits"] and not counts["wrong"] and counts["silent"] == 4
    status = ("INCOMPLETE" if any(g["status"] != "DONE" for g in grades.values())
              else "PASS" if passed else "FAIL")
    result = dict(status=status, mode="gate", hits=counts["hits"], required_hits=rules["required_hits"],
                  roots=4, wrong_picks=counts["wrong"], silent_shuffles=counts["silent"], shuffles=4,
                  cells=grades, output_seal=pin(seal_path, JOB))
    original = load(JOB / BULK / "RESULT.json")
    original_comparable = {k: v for k, v in original.items() if k not in ("answers_opened_utc", "graded_utc")}
    differences.extend(compare(result, original_comparable))
    receipt = dict(grade=result, independently_opened_answers_utc=opened, replay_audit=audit,
                   in_job_result=pin(JOB / BULK / "RESULT.json", JOB),
                   in_job_execution_metadata={k: original[k] for k in ("answers_opened_utc", "graded_utc")},
                   disagreements=differences)
    checkpoint(GRADE, "INDEPENDENT", status=f"CORE360-{status}", **receipt)
    for label, r in grades.items():
        c1 = r["C1"] or {}
        print(label, r["admitted"], c1.get("correct"), r["first_certificate_seconds"],
              audit[label]["first_certificate_cpu_seconds"], r["solver_status"])
    print("Disagreements", differences)


def main(action):
    check()
    try:
        seal_path, seal, protocol, panel, complete = verify_seal()
    except (AssertionError, KeyError, OSError, ValueError) as error:
        checkpoint(GRADE, "A1_SEAL", status="SEAL-BROKEN", error=repr(error), start=load(START))
        raise
    if action == "seal":
        checkpoint(GRADE, "A1_SEAL", status="VERIFIED", start=load(START),
                   plan_byte_identical=True, sealed_cells=len(complete), output_seal=pin(seal_path, JOB))
        write(GRADE / "OUTPUT_SEAL.json", seal)
        write(GRADE / "JOB_RESULT.json", load(JOB / BULK / "RESULT.json"))
    else:
        assert load(GRADE / "A1_SEAL.json")["output_seal"] == pin(seal_path, JOB)
        grade(seal_path, protocol, panel, complete)


if __name__ == "__main__":
    main(sys.argv[1])
