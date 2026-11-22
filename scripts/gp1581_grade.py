"""Grade W4 certificates after the output seal, using exact puzzle replay."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import sys

from fm1577_common import decrypt, encrypt, legal
from gp1581_pack import DEVELOPMENT, ROSTER, candidate_layouts, masks, materialize
from gp1581_runtime import OUT, ROOT, WORK, begin, checkpoint, pin, read, require_time, setup, write

TOTAL, THRESHOLD = 1027, 1007


def valid_text(text, ciphertext, alphabet):
    return (isinstance(text, list) and all(isinstance(row, list) for row in text)
            and list(map(len, text)) == list(map(len, ciphertext))
            and all(type(x) is int and 0 <= x < alphabet for row in text for x in row))


def key_replay(packet, text, key):
    if not isinstance(key, dict) or not valid_text(text, packet["ciphertext"], packet["a"]):
        return dict(legal=False, exact_messages=0, exact=False, reason="missing or malformed key/text")
    n, a = packet["n"], packet["a"]
    layouts = candidate_layouts(n, a, packet["reader_condition"])
    readers = key.get("sites", layouts[0] if packet["reader_condition"] == "floor" else None)
    q, rows = key.get("q"), key.get("T")
    if (readers not in layouts or not isinstance(q, list) or any(type(x) is not int for x in q)
            or sorted(q) != list(range(n)) or not isinstance(rows, list) or len(rows) != a
            or any(not isinstance(row, list) or any(type(x) is not int for x in row)
                   or not legal(row, x, readers, "W4", n) for x, row in enumerate(rows))):
        return dict(legal=False, exact_messages=0, exact=False, reason="illegal W4 key or readers")
    ciphertext = packet["ciphertext"]
    exact = sum(left == right for left, right in zip(encrypt(text, q, rows, readers), ciphertext, strict=True))
    checked = exact == len(ciphertext) and decrypt(ciphertext, q, rows, readers) == text
    return dict(legal=True, exact_messages=exact, exact=checked)


def second_key_query(packet, text, key, search=None):
    """Ask for a legal key for the candidate's complete alternative text."""
    proof = key_replay(packet, text, key)
    if proof["exact"]:
        return dict(status="SAT", proof="supplied alternate key, independent encrypt and decrypt",
                    exact_messages=proof["exact_messages"])
    if not valid_text(text, packet["ciphertext"], packet["a"]):
        return dict(status="UNSAT", proof="text violates packet length or alphabet")
    if search is None:
        return dict(status="CAP", proof="no completed second-key search")
    status, witness = search(packet, text)
    if status == "SAT":
        proof = key_replay(packet, text, witness)
        assert proof["exact"]
        return dict(status="SAT", proof="second-key search and independent encrypt and decrypt",
                    exact_messages=proof["exact_messages"])
    assert status in {"UNSAT", "CAP"}
    return dict(status=status, proof="exhausted every allowed layout" if status == "UNSAT"
                else "one or more layouts remain open")


def grade_plant(packet, answer, key, text, known, search=None):
    assert packet["kind"] == "plant"
    truth = answer["plaintext"]
    assert key_replay(packet, truth, answer)["exact"]
    ciphertext = packet["ciphertext"]
    total = sum(map(len, ciphertext))
    threshold = (98 * total + 99) // 100
    assert total != TOTAL or threshold == THRESHOLD
    if not valid_text(text, ciphertext, packet["a"]):
        return dict(correct=0, characters=total, threshold=threshold, legal_key=False,
                    exact_messages=0, residuals=None, passed=False, crib_match=False,
                    equivalence=dict(status="MISSING_OR_MALFORMED_TEXT"))
    residuals = [[i, t] for i, (left, right) in enumerate(zip(text, truth, strict=True))
                 for t, (x, y) in enumerate(zip(left, right, strict=True)) if x != y]
    correct = total - len(residuals)
    proof = key_replay(packet, text, key)
    query = (second_key_query(packet, text, key, search) if residuals
             else dict(status="EXACT_TEXT", proof="same text as the planted witness"))
    cuts = packet["known_letter_masks"][str(known)]
    crib_match = all(left[:cut] == right[:cut] for left, right, cut in zip(text, truth, cuts, strict=True))
    return dict(correct=correct, characters=total, threshold=threshold, legal_key=proof["legal"],
                exact_messages=proof["exact_messages"], crib_match=crib_match,
                residuals=[dict(body=b, position=t, status=query["status"]) for b, t in residuals],
                equivalence=query, passed=(correct >= threshold and proof["exact"] and crib_match
                                            and query["status"] in {"SAT", "EXACT_TEXT"}))


def grade_null(packet, result, status):
    assert packet["kind"] == "shuffle"
    key = result.get("certificate")
    if key is not None:
        proof = key_replay(packet, key.get("plaintext") if isinstance(key, dict) else None, key)
        return dict(outcome="CERTIFICATE" if proof["exact"] else "INVALID_CERTIFICATE",
                    silent=False, exact_messages=proof["exact_messages"])
    if status in {"UNSAT", "UNSAT_ROOT"}:
        return dict(outcome="UNSAT", silent=True, exact_messages=0)
    if status in {"TIME_CAP", "MEMORY_CAP"}:
        return dict(outcome="CAP", silent=True, exact_messages=0)
    return dict(outcome=status, silent=False, exact_messages=0)


def toy_oracle(packet):
    """Enumerate every reset permutation and every pair of legal move rows."""
    n = packet["n"]
    readers, ciphertext = packet["sites"], packet["ciphertext"]
    universe = list(permutations(range(n)))
    rows = [row for row in universe if sum(i != x for i, x in enumerate(row)) <= 4]
    pulls = {row: tuple((x + 1) % n for x in row) for row in rows}
    outputs = Counter()
    for q, row0, row1 in product(universe, rows, rows):
        decoded = []
        for body in ciphertext:
            deck = q
            for glyph in body:
                if glyph == deck[readers[0]]:
                    decoded.append(0)
                    deck = tuple(deck[i] for i in pulls[row0])
                elif glyph == deck[readers[1]]:
                    decoded.append(1)
                    deck = tuple(deck[i] for i in pulls[row1])
                else:
                    break
            else:
                continue
            break
        else:
            outputs[tuple(decoded)] += 1
    return outputs, len(universe) * len(rows)**2


def toy_search(packet, text):
    from cg1426_pool import ProjectedModel
    from ck1571_transport import CheckedCadical
    from cl1466_engine import LayoutCase
    from fm1577_encoding import build, witness
    from sc1409_sat import FixedValues

    for readers in candidate_layouts(packet["n"], packet["a"], packet["reader_condition"]):
        case = LayoutCase(**(materialize(packet, text, readers) | dict(names={}, moves={})))
        with CheckedCadical() as solver:
            pool = build(solver, case, "W4")
            if solver.solve():
                cert, _ = witness(pool, ProjectedModel(FixedValues(solver)))
                return "SAT", dict(cert, sites=readers)
    return "UNSAT", None


def toy(deadline):
    text = [[0, 1, 0], [1, 0, 0]]
    n, readers = 5, [0, 2]
    q, rows = list(range(n)), [[0, 1, 2, 3, 4], [1, 2, 3, 0, 4]]
    answer = dict(q=q, T=rows, plaintext=text, sites=readers)
    packet = dict(n=n, a=2, sites=readers, kind="plant", reader_condition="floor",
                  ciphertext=encrypt(text, q, rows, readers), known_letter_masks={"0": [0, 0]})
    exact = grade_plant(packet, answer, answer, text, 0)
    assert exact["passed"] and exact["correct"] == exact["threshold"] == 6
    oracle, keys = toy_oracle(packet)
    changes, positive_residuals = Counter(), 0
    rejected_single = None
    for flat in product(range(2), repeat=6):
        require_time(deadline)
        alternative = [list(flat[:3]), list(flat[3:])]
        decision = second_key_query(packet, alternative, None, toy_search)
        assert decision["status"] == ("SAT" if flat in oracle else "UNSAT")
        changes[decision["status"]] += 1
        if alternative != text:
            adversarial = grade_plant(packet, answer, answer, alternative, 0, toy_search)
            assert not adversarial["passed"]
            assert all(r["status"] == decision["status"] for r in adversarial["residuals"])
            if decision["status"] == "UNSAT" and adversarial["correct"] == 5:
                rejected_single = adversarial["residuals"][0]
            if decision["status"] == "SAT":
                positive_residuals += len(adversarial["residuals"])
                found, witness = toy_search(packet, alternative)
                assert found == "SAT"
                verified = grade_plant(packet, answer, witness, alternative, 0, toy_search)
                assert verified["equivalence"]["proof"].startswith("supplied alternate key")
                assert verified["exact_messages"] == 2
    assert rejected_single is not None and positive_residuals
    valid_null = grade_null(dict(packet, kind="shuffle"), {"certificate": answer}, "SAT")
    assert valid_null["outcome"] == "CERTIFICATE" and not valid_null["silent"]
    assert grade_null(dict(packet, kind="shuffle"), {}, "UNSAT")["silent"]
    assert grade_null(dict(packet, kind="shuffle"), {}, "TIME_CAP")["silent"]
    assert second_key_query(packet, [[1, 1, 0], [1, 0, 0]], None)["status"] == "CAP"
    return dict(cards=n, all_legal_keys_enumerated=keys, legal_keys_matching=sum(oracle.values()),
                text_queries=sum(changes.values()), results=dict(changes),
                equivalent_residuals=positive_residuals, rejected_non_equivalent_residual=rejected_single,
                exact_plant=exact, null_status_cases=3)


def committed_freeze():
    import subprocess
    for name in ("PLAN.md", "GENERATOR.json"):
        path = OUT / name
        recorded = subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT)
        assert recorded == path.read_bytes(), name
    return pin(OUT / "PLAN.md")


def stage2():
    deadline = begin(2)
    plan = committed_freeze()
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] == "PASS"
    expected_tags = ([f"W4-29-{root}-{condition}" for root in ROSTER
                      for condition in ("floor", "family-F")]
                     + [f"W4-29-{root}-floor" for root in DEVELOPMENT])
    assert set(stage1["answers"]) == set(expected_tags)
    assert set(stage1["packets"]) == {tag+suffix for tag in expected_tags for suffix in ("", "-shuffle")}
    for tag, spec in stage1["packets"].items():
        packet_path = ROOT / spec["path"]
        assert spec == pin(packet_path)
        packet = read(packet_path)
        assert packet["id"] == tag and packet["known_letter_masks"] == masks()
        assert {"plaintext", "crib", "q", "T", "source_draw"}.isdisjoint(packet)
        assert ("sites" in packet) == (packet["reader_condition"] == "floor")
    checks = toy(deadline)
    require_time(deadline)
    checkpoint("STAGE2", status="PASS", toy=checks, frozen_plan=plan,
               grader=pin(ROOT / "scripts/gp1581_grade.py"),
               verified_packet_masks=len(stage1["packets"]), thresholds=dict(letters=TOTAL, correct=THRESHOLD))


def evaluate(packet_path, answer_path, seal_path, known, destination):
    """Grade one cell after all eight outputs for its condition are committed."""
    from gp1581_pilot import bounded_search

    assert destination.resolve().is_relative_to(WORK.resolve())
    plan = committed_freeze()
    seal, packet = read(seal_path), read(packet_path)
    stage = read(OUT / ("STAGE1.json" if packet["n"] == 29 else "STAGE4.json"))
    assert stage["packets"][packet["id"]] == pin(packet_path)
    assert seal["plan_sha256"] == plan["sha256"] and seal["known"] == known
    condition, n = packet["reader_condition"], packet["n"]
    labels = {f"W4-{n}-{root}-{condition}{suffix}" for root in ROSTER
              for suffix in ("", "-shuffle")}
    assert set(seal["outputs"]) == set(seal["statuses"]) == labels
    for expected in seal["outputs"].values():
        if expected is not None:
            path = (ROOT / expected["path"]).resolve()
            assert path.is_relative_to(WORK.resolve()) and expected == pin(path)
    cell = seal["outputs"][packet["id"]]
    result = read(ROOT / cell["path"]) if cell else {}
    if packet["kind"] == "shuffle":
        grade = grade_null(packet, result, seal["statuses"][packet["id"]])
    else:
        assert stage["answers"][packet["id"]] == pin(answer_path)
        answer, key = read(answer_path), result.get("certificate")
        grade = grade_plant(packet, answer, key, key.get("plaintext") if isinstance(key, dict) else None, known,
                            lambda p, t: bounded_search(p, t, destination.stem))
    write(destination, grade)


if __name__ == "__main__":
    setup()
    action, *args = sys.argv[1:]
    if action == "toy":
        stage2()
    elif action == "grade":
        packet, answer, seal, known, destination = args
        evaluate(Path(packet), Path(answer), Path(seal), int(known), Path(destination))
    else:
        raise SystemExit("Use toy or grade")
