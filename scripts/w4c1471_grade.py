"""Independently replay and grade certificates with the pinned C1 selector."""
from bt1440_run import selector_notes
from cl1466_engine import load_case
from lf1458_family import make_context
from lr1434_score import Model, select
from nm1399_run import physical as narrow_physical
import pf1451_pool
from sc1409_replay_io import pin, read, text_hash
from w4c1471_watch import GIB


def w4_physical(packet, key, text, names=None, moves=None):
    """Validate W4 legality, and check exact replay as decks and positions."""
    n, a, readers = (packet[field] for field in ("n", "a", "readers"))
    identity = list(range(n))
    q, rows = key["q"], key["T"]
    assert sorted(q) == identity and len(rows) == a and rows[0] == identity
    assert all(q[slot] == glyph for slot, glyph in (names or {}).items())
    assert all(rows[x] == row for x, row in (moves or {}).items())
    reader_set = set(readers)
    pulls, pushes = [], []
    for reader, row in zip(readers, rows, strict=True):
        assert sorted(row) == identity and sum(i != j for i, j in enumerate(row)) <= 4
        pull = [(site + 1) % n for site in row]
        push = [pull.index(site) for site in identity]
        assert push[reader] not in reader_set
        pulls.append(pull)
        pushes.append(push)
    for body, cipher, crib in zip(text, packet["ciphertext"], packet["crib"], strict=True):
        deck, positions = list(q), [q.index(g) for g in identity]
        for x, glyph, known in zip(body, cipher, crib, strict=True):
            assert 0 <= x < a and (known is None or x == known)
            reader = readers[x]
            assert deck[reader] == glyph and positions[glyph] == reader
            deck = [deck[site] for site in pulls[x]]
            positions = [pushes[x][site] for site in positions]


def replay(case, record, checker):
    key = record["witness"]
    checker(case.packet(), key, key["plaintext"], case.names, case.moves)
    assert record["text_sha256"] == text_hash(key["plaintext"])


def grade_replay(specs, path, timing):
    assert timing["watchdog"] is None
    result, expected = read(path), read(specs["archive"]["path"])
    records, archived = result["certificates"], expected["certificates"]
    assert result["status"] == expected["status"] == "TEXT_LIMIT"
    assert len(records) == len(archived) == 400
    texts = lambda pool: [bytes(x for line in row["witness"]["plaintext"] for x in line)
                          for row in pool]
    assert texts(records) == texts(archived)
    assert result["initial_cnf"] == expected["initial_cnf"]
    case = load_case(specs["packet"]["path"])
    truth = read(specs["answer"]["path"])
    independent = make_context(case.readers)

    def validate(packet, row):
        assert packet == case
        replay(case, row, narrow_physical)
        key = row["witness"]
        assert independent["legal"](key, case.n, case.a)
        assert independent["encrypt"](key["plaintext"], key, case.n, case.a) == case.ciphertext
        assert independent["decrypt"](case.ciphertext, key, case.n, case.a) == key["plaintext"]

    original = pf1451_pool.validate_witness
    try:
        pf1451_pool.validate_witness = validate
        grade = pf1451_pool.decide(case, truth, [("L1249", records)])
        previous = pf1451_pool.decide(case, truth, [("L1249", archived)])
    finally:
        pf1451_pool.validate_witness = original
    assert grade["c1"] == previous["c1"] and grade["c1"]["correct"] == 1027
    return dict(output=pin(path), child=timing, certificates=len(records),
                C1=grade["c1"], byte_identical_ordered_texts=True,
                exact_replays=len(records) * 9, initial_cnf=result["initial_cnf"])


def grade_w4(case, path, timing, answer):
    result = read(path) if path.exists() else {"status": "BEFORE_SNAPSHOT"}
    records = [row for row in result.get("certificates", [])
               if row["seconds"] + result["solver_startup_seconds"] <= timing["budget_seconds"]
               and row["peak_rss_bytes"] < 4 * GIB]
    for row in records:
        replay(case, row, w4_physical)
    if answer is not None:
        w4_physical(case.packet(), answer, answer["plaintext"], case.names, case.moves)
        assert result["status"] not in {"UNSAT", "UNSAT_ROOT"}, "Exact planted key contradicts UNSAT"

    model = Model(case)
    config = pf1451_pool.score_config()
    selector, scores = select(model, records, config["thresholds"])
    picked = selector["C1"]
    reference = None if answer is None else bytes(x for line in answer["plaintext"] for x in line)
    residuals = []
    for row in records:
        text = bytes(x for line in row["witness"]["plaintext"] for x in line)
        residuals.append(None if reference is None else
                         [i for i, (a, b) in enumerate(zip(reference, text, strict=True)) if a != b])
    correct = [None if r is None else len(reference) - len(r) for r in residuals]
    best = max((n for n in correct if n is not None), default=None)
    c1 = None if picked is None else dict(correct=correct[picked], residual_positions=residuals[picked],
                                          text_sha256=records[picked]["text_sha256"],
                                          exact_messages=9, equivalent=answer is not None)
    pass_98 = c1 is not None and c1["correct"] is not None and c1["correct"] >= 1007
    if answer is None:
        miss = None if not records else "null certificate"
    elif pass_98:
        miss = None
    elif timing["watchdog"] == "memory":
        miss = "memory"
    elif best is not None and best >= 1007:
        miss = "selection-limited"
    else:
        miss = "search-limited"
    keys = {(tuple(row["witness"]["q"]), tuple(map(tuple, row["witness"]["T"]))) for row in records}
    return dict(status=result["status"], output=pin(path) if path.exists() else None,
                certificates=len(records), distinct_legal_keys=len(keys), best_correct=best,
                C1=c1, pass_98=pass_98, miss=miss,
                C1_reason=selector_notes(model, records, scores, config)["reason"],
                old4_at_or_above_floor=sum(s["old4"] >= config["floor"] for s in scores),
                exact_replays=9 * len(records), initial_cnf=result.get("initial_cnf"),
                final_cnf=result.get("current_cnf"), sat=result.get("sat"),
                build_and_root_seconds=result.get("build_and_root_seconds"),
                first_certificate_seconds=records[0]["seconds"] if records else None,
                complete_models=result.get("complete_sat_models"),
                timing=timing)
