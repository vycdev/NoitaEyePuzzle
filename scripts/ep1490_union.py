"""Compare the report-only union of legal 1490, 1485 and 1426 puzzle texts."""
import json
from pathlib import Path

from ep1490_grade import pool_for
from ep1490_inputs import archive1485
from ep1490_run import DEV, OPENED, TEXTFIRST, historical
from ep1490_watch import OUT, WORK, checkpoint, remaining, setup
from ds1484_packets import replay
from lr1434_score import Model
from pf1474_select import Pool, choose_c1, ranked
from sc1409_replay_io import parse, pin, read, text_hash

TAIL = Path("results/tailenc_1444_20261119/FREEZE.json")
ARCHIVES = dict(dev_EN_a="EN_a", dev_EN_c="EN_c", dev_en1="cr_en1", dev_fi0="cr_fi0")


def archive1426(label, case, sources):
    if label not in ARCHIVES:
        return (), None
    source = sources[ARCHIVES[label]]
    other = parse(historical(source["solver_input"])["path"])
    assert (other.ciphertext, other.crib, other.readers) == (case.ciphertext, case.crib, case.readers)
    receipt = historical(source["pool"])
    return (row["witness"] for row in read(receipt["path"])["certificates"]), receipt


def first_text_archive(label):
    spec = archive1485(label, TEXTFIRST, historical)
    if spec is None:
        return (), None
    with Path(spec["path"]["path"]).open() as witnesses, Path(spec["metadata"]["path"]).open() as rows:
        keys = []
        for witness, row in zip(witnesses, rows, strict=True):
            item, info = json.loads(witness)["witness"], json.loads(row)
            assert text_hash(item["plaintext"]) == info["text_sha256"]
            if info["seconds"] <= 1200:
                keys.append(item)
    assert len(keys) == spec["available"]
    return keys, spec


def union():
    setup()
    checkpoint("UNION_START", status="RUNNING", minimum_remaining_seconds=240)
    if remaining() < 240:
        return checkpoint("UNION", status="TIME_LIMIT")
    old = read(TAIL)["cases"]
    cases = read(OUT / "PINS.json")["cases"]
    seals = read(OUT / "PANEL_SEAL.json")["cases"]
    results = {}
    unavailable = {}
    for label in (*DEV, *OPENED):
        if remaining() < 180:
            unavailable[label] = "time limit"
            continue
        pool = pool_for(cases[label], seals[label])
        try:
            arm_t, first_text_pin = first_text_archive(label)
            clauses, clause_pin = archive1426(label, pool.case, old)
        except FileNotFoundError as exc:
            unavailable[label] = str(exc)
            continue
        known = {row["flat"]: row for row in pool.entries}
        model = Model(pool.case)
        seen = {}
        candidates = (("1490", (row["witness"] for row in pool.entries)),
                      ("1485", iter(arm_t)), ("1426", clauses))
        for step, keys in candidates:
            seen[step] = 0
            for key in keys:
                flat = replay(pool.case.packet(), key)
                seen[step] += 1
                if flat not in known:
                    text = key["plaintext"]
                    known[flat] = dict(rank=len(known) + 1, flat=flat, text_sha256=text_hash(text),
                                       old4=model.score(text, 4), S=model.score(text), witness=key)
        combined = Pool(pool.packet, pool.case, list(known.values()), {})
        pick, rule = choose_c1(combined, ranked(combined))
        truth = replay(pool.case.packet(), read(WORK / "answers" / f"{label}.json"))
        distances = {flat: sum(x != y for x, y in zip(flat, truth, strict=True)) for flat in known}
        results[label] = dict(certificates=seen, distinct=len(combined.entries), C1_rule=rule,
                              best_correct=1027 - min(distances.values()) if distances else None,
                              C1_correct=1027 - distances[pick["flat"]] if pick else None,
                              C1_sha256=pick["text_sha256"] if pick else None,
                              selected_exact_messages=9 if pick else None,
                              archive_1485=first_text_pin, archive_1426=clause_pin)
    return checkpoint("UNION", status="REPORT_ONLY", cases=results, unavailable=unavailable, archive=pin(TAIL))


if __name__ == "__main__":
    union()
