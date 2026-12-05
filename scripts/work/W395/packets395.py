"""Draw W376 B charts and separate the inputs for W376 E's three stages."""

from collections import defaultdict
from contextlib import contextmanager
from hashlib import sha256
import json
from time import perf_counter

import distinct
import protocol


NAMESPACE = "W395|primary"
EDITIONS = ("EN", "FI")
ARMS = (*distinct.ARMS, "euler")
PACKETS = 8
EULER_REPLAY = "W376|congruence"
RUNO_DELTA = 27
PRIOR_CASES = 12
PRIOR_RECEIPT = "results/work/W376/congruence_generation.json"


@contextmanager
def draw_namespace(namespace):
    original = distinct.NAMESPACE
    distinct.NAMESPACE = namespace
    try:
        yield
    finally:
        distinct.NAMESPACE = original


def mapped(book):
    """Keep B's internal rune-slot numbers, with G's XLIV–L remapping."""
    return {r: protocol.Rune(book[r + RUNO_DELTA - 1]) for r in distinct.RUNES}


def remap_windows(windows):
    return [[r + RUNO_DELTA, lo, hi] for r, lo, hi, *_ in windows]


def accept(runes, occupied, language, index):
    outcomes = []
    for attempt in range(1, protocol.PROPOSALS + 1):
        outcome, frame = distinct.propose(runes, occupied, language, index, attempt)
        outcomes.append(outcome)
        if frame is not None:
            for number, lo, hi, *_ in frame["windows"]:
                occupied[number].append((lo, hi))
            return outcomes, frame
    return outcomes, None


def payload_hash(rows):
    return sha256((json.dumps(rows, separators=(",", ":"), allow_nan=False) + "\n").encode()).hexdigest()


def exclusions(books, historical):
    """Recover exclusions from seeds and verify against old opaque-input hashes."""
    occupied = {lang: defaultdict(list) for lang in EDITIONS}
    training, holdout = [], []
    proposals = {}
    for lang in EDITIONS:
        tag = f"congruence-{lang}"
        for index in range(PRIOR_CASES):
            attempts, frame = accept(books[lang], occupied[lang], tag, index)
            assert frame is not None and attempts[-1] == "accepted"
            proposals[(lang, index)] = len(attempts)
            euler = protocol.euler_twin(frame["wires"]["paired"], distinct.NAMESPACE, tag, index)
            assert euler != frame["wires"]["paired"]
            tokens = {arm: protocol.ticket(distinct.NAMESPACE, tag, index, arm) for arm in ARMS}
            protocol.distribute(training, holdout, tokens, dict(frame["wires"], euler=euler))
    digests = {}
    for stage, rows in (("training", training), ("holdout", holdout)):
        protocol.seeded(EULER_REPLAY, f"{stage}-order").shuffle(rows)
        filename = f"congruence_{stage}.json"
        digests[filename] = payload_hash(rows)
        assert digests[filename] == historical["sha256"][filename]
    assert historical["case_count"] == len(proposals) and historical["tickets"] == len(training)
    return occupied, {"opaque_input_sha256": digests, "window_count": 9 * len(proposals),
                      "proposals": sum(proposals.values())}


def segment(panels):
    mask, cut = protocol.PREFIX, protocol.cut
    return {
        "training": [body[mask:] for body in panels[:6]],
        "registration": [body[mask:cut(len(body))] for body in panels[6:]],
        "holdout": [body[cut(len(body)):] for body in panels[6:]],
    }


def assert_anatomy(panels):
    assert tuple(map(len, panels)) == protocol.LENGTHS
    assert all(row[0] == protocol.ANCHOR for row in panels)
    assert all(a != b for row in panels for a, b in zip(row, row[1:]))
    assert {glyph for row in panels for glyph in row[1:]} == set(range(protocol.LABELS))


def generate(bulk, results, root):
    started = perf_counter()
    books = {lang: mapped(load()) for lang, load in zip(EDITIONS, (protocol.english_runes, protocol.finnish_runes))}
    occupied, legacy = exclusions(books, protocol.read(root / PRIOR_RECEIPT))
    previous = {lang: remap_windows([(r, lo, hi) for r, bounds in sorted(rows.items()) for lo, hi in bounds])
                for lang, rows in occupied.items()}
    stages = {name: [] for name in ("training", "registration", "holdout")}
    cases = []
    with draw_namespace(NAMESPACE):
        for lang in EDITIONS:
            for index in range(PACKETS):
                attempts, frame = accept(books[lang], occupied[lang], lang, index)
                case = {"language": lang, "index": index, "attempts": attempts, "status": "proposal_cap"}
                cases.append(case)
                if frame is None:
                    continue
                case.update(frame)
                try:
                    twin = protocol.euler_twin(frame["wires"]["paired"], NAMESPACE, lang, index)
                except RuntimeError as err:
                    case.update(status="euler_cap", error=str(err))
                    continue
                if twin == frame["wires"]["paired"]:
                    case["status"] = "euler_identity"
                    continue
                tokens = {arm: protocol.ticket(NAMESPACE, lang, index, arm) for arm in ARMS}
                case.update(status="complete", tickets=tokens, euler_panels=twin)
                for arm, wire in dict(frame["wires"], euler=twin).items():
                    assert_anatomy(wire)
                    for stage, cells in segment(wire).items():
                        stages[stage].append({"id": tokens[arm], "panels": cells})
    files = {}
    for stage, rows in stages.items():
        protocol.seeded(NAMESPACE, f"{stage}-order").shuffle(rows)
        path = bulk / f"transfer_{stage}.json"
        protocol.store(path, rows)
        files[path.name] = protocol.sha(path)
    evaluation = bulk / "quartets.json"
    protocol.store(evaluation, {"cases": cases, "old_windows": previous})
    files[evaluation.name] = protocol.sha(evaluation)
    protocol.store(results / "transfer_registration_input.json",
                   {"sha256": files["transfer_registration.json"], "tickets": len(stages["registration"])})
    receipt = {"sha256": files, "legacy_exclusion": legacy, "namespace": NAMESPACE,
               "quartets": len(cases), "tickets": len(stages["training"]), "seconds": perf_counter() - started}
    protocol.store(results / "generation.json", receipt)
    print(receipt)
