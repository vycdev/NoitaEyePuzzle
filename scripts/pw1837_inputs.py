"""Build and verify opened W4 decks and equal-size crib masks."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copy2
from unittest.mock import patch

from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from el1774_model import Practice
from fm1577_common import LENGTHS
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from hw1772_packets import matched_shuffle
from lw1780_layout import check_packet, physical
from nj1606_common import mask
from se1731_panel import checked, confirm_pushed, git
import lw1780_data as generator
import sw1791_panel as panel

WORK = ROOT / "generated/prefixw4_1837"
OUT = ROOT / "results/prefixw4_1837_20261126"
ARCHIVE = ROOT / "results/sealw4na2_1791_20261125"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
REVISION = panel.prior.FREEZE
PLANTS = ("en0", "en1", "fi0", "fi1")
TARGETS = (840, 720, 600, 450, 300, 151)
BUDGET = 2400
ROUND_TRIP = dict(decoded=True, forward=True, letters=1027, messages=9, reverse=True)


def configure(entry):
    panel.WORK, panel.OUT, panel.__file__ = WORK, OUT, str(entry)
    return panel.configure()


def start(stage, **fields):
    if panel.remaining() <= 240:
        raise TimeoutError("Awake closeout reserve reached")
    return panel.checkpoint(f"STAGE{stage}_START", status="RUNNING", **fields)


def derive(master, label):
    value = sha256(f"PREFIXW4_1837/{master}/{label}".encode()).digest()[:16]
    return (1 << 128) | int.from_bytes(value, "big")


class OpeningPractice(Practice):
    def __init__(self, frame, bodies):
        self.pairs = [tuple(row) for row in frame["opening_pairs"]]
        self.lengths = frame["lengths"]
        self.recipe = practice_recipe(self.pairs, frame["opening_tree"])
        self.bodies = bodies
        self.windows = []


def stage0(runtime):
    start(0, reader_commit=REVISION)
    git("fetch", "origin", "main")
    freeze = read(panel.OLD_FREEZE)
    assert confirm_pushed(panel.OLD_FREEZE) == REVISION
    specs = {spec["path"]: spec for spec in freeze["code"] + freeze["inherited_code"]}
    assert len(specs) == 119
    for spec in specs.values():
        panel.prior.same_as_commit(checked(spec), REVISION)
    assert tuple(freeze["start_order"]) == runtime.STARTS and len(runtime.STARTS) == 19
    assert freeze["reader_budget_cpu_seconds"] == BUDGET
    asset_receipt = ARCHIVE / "BUILD.json"
    assert confirm_pushed(asset_receipt)
    assets = [verify(spec, copy2(checked(spec), WORK / "assets" / Path(spec["path"]).name))
              for spec in read(asset_receipt)["files"]]
    assert len(assets) == 18

    decision_path = ARCHIVE / "DECISION_sealed-en0.json"
    assert confirm_pushed(decision_path)
    decision = read(decision_path)
    packet = read(checked(decision["packet"]))
    key = read(checked(decision["witness"]))
    check_packet(packet, 83)
    assert decision["status"] == "CERTIFIED" and physical(packet, key, frozen_law=False) == ROUND_TRIP

    # The published framing is a prior opening-depth receipt. No Eye glyphs
    # or post-opening template coordinates enter the generator.
    protocol = read(FRAME)["framing"]
    frame = {name: protocol[name] for name in ("lengths", "opening_pairs", "opening_tree")}
    assert frame["lengths"] == list(LENGTHS)
    pairs = [tuple(item) for item in frame["opening_pairs"]]
    assert len(pairs) == 36 and sorted({d for _, _, d in pairs}) == [2, 5, 9, 20, 24]

    books = read(OUT / "BOOKS.json")
    bodies = {}
    for book in books.values():
        _, body = generator.parse_body(checked(book["raw"]).read_text(encoding="utf-8-sig"))
        assert sha256(body.encode()).hexdigest() == book["normalized_sha256"]
        bodies[book["id"]] = body
    model = OpeningPractice(frame, bodies)
    plants = {}
    with patch.object(generator, "derive", derive):
        for tag in PLANTS:
            seed = derive(1837, tag)
            packet, key, evidence = generator.draw(model, books[tag], seed, LENGTHS)
            check_packet(packet, 83)
            assert physical(packet, key, frozen_law=False) == ROUND_TRIP
            assert prefix_lengths(packet["ciphertext"]) == prefix_lengths(key["plaintext"]) == pairs
            for i, j, depth in pairs:
                deck = key["q"]
                for x in key["plaintext"][i][:depth]:
                    deck = [deck[(old + 1) % packet["n"]] for old in key["T"][x]]
                x, y = key["plaintext"][i][depth], key["plaintext"][j][depth]
                assert x != y and key["T"][x] != key["T"][y]
                assert deck[packet["sites"][x]] == packet["ciphertext"][i][depth]
                assert deck[packet["sites"][y]] == packet["ciphertext"][j][depth]
            public, answer = WORK / "inputs" / f"{tag}.deck.json", answer_path(tag)
            write(public, {name: value for name, value in packet.items() if name != "crib"})
            write(answer, key)
            plants[tag] = dict(seed=seed, packet=pin(public), answer=pin(answer), evidence=evidence)
    assert len({tuple(row["evidence"]["sites"]) for row in plants.values()}) == 4
    elapsed = awake() - read(OUT / "START.json")["start_awake"]
    if elapsed > 1800:
        raise TimeoutError("Stage 0 exceeded its measured awake limit")
    return panel.checkpoint("STAGE0", status="PASS", reader_commit=REVISION, code=list(specs.values()),
                            reader_freeze=pin(panel.OLD_FREEZE), assets=assets,
                            archived=dict(decision=pin(decision_path), packet=decision["packet"],
                                          witness=decision["witness"], replay=ROUND_TRIP),
                            opening_geometry=frame, frame_glyph=66,
                            geometry_receipt=str(FRAME.relative_to(ROOT)),
                            books=pin(OUT / "BOOKS.json"), plants=plants)


def answer_path(tag):
    return WORK / "evaluator" / f"{tag}.answer.json"


def counts(text, cuts):
    used = {x for row in text for x in row[:-1] if x != 0}
    observations = Counter(x for row, cut in zip(text, cuts, strict=True)
                           for x in row[:max(0, cut - 1)] if x != 0)
    exposed = sorted(observations)
    assert set(exposed) <= used
    assert exposed == [x for x in sorted(used)
                       if any(x in row[:max(0, cut - 1)] for row, cut in zip(text, cuts, strict=True))]
    return dict(used=len(used), exposed=exposed, absent=sorted(used - set(exposed)),
                observations=observations, unused=sorted(set(range(1, 27)) - used))


def rung_specs(frame):
    pairs = frame["opening_pairs"]
    openings = [max(depth for a, b, depth in pairs if i in (a, b)) for i in range(9)]

    def prefix(length):
        return [min(size, max(opening, length))
                for size, opening in zip(LENGTHS, openings, strict=True)]

    def charge(cuts):
        return sum(len({tuple(j for j in range(9) if i == j or
                                  (min(i, j), max(i, j), t) in ties)
                        for i, cut in enumerate(cuts) if t < cut})
                   for t in range(max(cuts)))

    ties = {(a, b, t) for a, b, d in pairs for t in range(d)}
    rungs = {}
    for target in TARGETS:
        length = min(range(max(LENGTHS) + 1), key=lambda L: (abs(sum(prefix(L)) - target), L))
        p = prefix(length)
        c = openings.copy()
        extra = sum(p) - sum(c)
        for i, size in enumerate(LENGTHS):
            taken = min(extra, size - c[i])
            c[i] += taken
            extra -= taken
        assert extra == 0 and sum(p) == sum(c) and charge(p) == charge(c)
        rungs[str(target)] = dict(L=length, positions=sum(p), charged=charge(p), P=p, C=c)
    return rungs


def stage1(stage0_receipt, runner):
    start(1)
    rungs = rung_specs(stage0_receipt["opening_geometry"])
    assert rungs["151"]["positions"] == 151 and rungs["151"]["charged"] == 42
    assert rungs["840"]["positions"] == 837
    inputs, exposure = {}, {}
    for tag, plant in stage0_receipt["plants"].items():
        key = read(checked(plant["answer"]))
        deck = read(checked(plant["packet"])) | {"crib": key["plaintext"]}
        for target, rung in rungs.items():
            exposure.setdefault(target, {})[tag] = {
                shape: counts(key["plaintext"], rung[shape]) for shape in ("P", "C")
            }
            search_tag = f"P{target}-{tag}"
            path = WORK / "inputs" / f"{search_tag}.packet.json"
            packet = mask(deck, rung["P"])
            check_packet(packet, 83)
            write(path, packet)
            inputs[search_tag] = pin(path)
        if tag == "en0":
            path = WORK / "inputs/C840-en0.packet.json"
            write(path, mask(deck, rungs["840"]["C"]))
            inputs["C840-en0"] = pin(path)
            cuts = rungs["840"]["P"]
            parent = read(checked(inputs["P840-en0"]))
            with patch("nj1606_common.protected_positions", return_value=set()):
                null, evidence = matched_shuffle(parent, cuts, derive(1837, "shuffle"))
            assert prefix_lengths(null["ciphertext"]) == prefix_lengths(parent["ciphertext"])
            path = WORK / "inputs/P840-shuffle.packet.json"
            write(path, null)
            inputs["P840-shuffle"] = pin(path)
    panel.checkpoint("STAGE1", status="PASS", exposure=exposure, shuffle=evidence, inputs=inputs)
    freeze = read(panel.OLD_FREEZE)
    paths = ["scripts/pw1837_inputs.py", "scripts/pw1837_run.py", "scripts/pw1837_sources.py"]
    panel.checkpoint(
        "FREEZE", status="FROZEN", stage0=pin(OUT / "STAGE0.json"), inputs=pin(OUT / "STAGE1.json"),
        rungs=rungs, order=TARGETS, reader_commit=REVISION, starts=runner.STARTS,
        proposal_work=freeze["proposal_work"], selection=freeze["selection"],
        reader_budget_cpu_seconds=BUDGET, timer_reserve_cpu_seconds=freeze["timer_reserve_cpu_seconds"],
        read_rule="At least 1,007/1,027 and exact legal re-encryption of all nine messages.",
        rung_rule="At least 3/4 reads. A readable shuffled key invalidates a positive panel.",
        gates="An EN0 concentrated 840-tier read is required. If P840 reads fewer than two, skip "
              "the curve. Stop the descending curve on two consecutive completed zero-read rungs. "
              "Reserve the final 1,450 awake seconds for the oracle and delivery.",
        oracle="Repeat each miss at the highest completed failing rung and each P840 miss. Fix "
               "only structurally absent used rows in the exact reader with the original best of "
               "19 proposal starts and original menus, crib and CPU ceiling. Exact packet "
               "domains exclude alternatives for the fixed rows. Retest unchanged when there "
               "are zero absent rows. "
               "Oracle results leave baseline grades unchanged.",
        measurement="Rungs target supplied positions for comparability with 1791. Charge an "
                    "opening class once across messages. C starts with the same openings and "
                    "extends messages in recorded order, whole messages first. Both counts match.",
        null="EN0 hidden tails permuted per message at P840 with glyph counts and no doubles "
             "preserved. Reuse proposals if the prefix and root fingerprints match. Reader gets "
             "the same full allowance and may stop on a complete proof.",
        final_awake_reserve_seconds=240, curve_oracle_reserve_seconds=1450, workers=2, code=[pin(ROOT / path) for path in paths],
        stage2_order=("C840-en0", "P840-en0", "P840-en1", "P840-fi0", "P840-fi1", "P840-shuffle"))
    return panel.publish("Freeze the W4 opening-prefix supply comparison",
                         [OUT / "FREEZE.json", OUT, WORK / ".gitignore", *paths])
