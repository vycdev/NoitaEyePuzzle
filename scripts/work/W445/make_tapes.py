"""Generate W445 flat tapes and separate procedural evaluator records."""

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W445"
RESULTS = ROOT / "results/work/W445"
NOTE = ROOT / "notes/work/WORK_W445.md"

saved_path = sys.path[:]
try:
    sys.path.insert(0, str(HERE.parent / "W409"))
    from generate import LENGTHS, load_words, rng as w409_rng, sample_envelopes
finally:
    sys.path[:] = saved_path

SEED = "20261209:W445:main"
EDITIONS = ("EN", "FI")
ARMS = ("plant", "order", "phase")
OPENING = 24
COUNT = 24
A = tuple(f"A{i}" for i in range(3))
B = tuple(f"B{i}" for i in range(3))
DA = tuple(f"D{x}" for x in A)
DB = tuple(f"D{x}" for x in B)
TAGS = A + B + DA + DB


def rng_for(seed, *parts):
    return random.Random(":".join(map(str, (seed,) + parts)))


def store(path, value):
    with path.open("x", encoding="utf-8") as file:
        json.dump(value, file, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        file.write("\n")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def protocol():
    return NOTE.read_text(encoding="utf-8").split(
        "## Test as fixed before running\n", 1
    )[1].split("\n## ", 1)[0].strip()


def body_plan(envelope, cap, draw):
    marks = []
    ordinary_width = 0
    for index, word in enumerate(envelope):
        if ordinary_width >= OPENING and 5 <= len(word) <= 9 and draw.random() < .30:
            marks.append((index, draw.randint(1, 3), draw.choice(A), draw.choice(B)))
        ordinary_width += len(word)
        if ordinary_width + 4 * len(marks) > cap:
            return envelope[:index], [mark for mark in marks if mark[0] < index]
    raise ValueError("envelope exhausted before nominal cap")


def make_decoys(words, marks, draw):
    marked_words = {index for index, _, _, _ in marks}
    available = []
    offset = 0
    for index, word in enumerate(words):
        if offset >= OPENING and index not in marked_words:
            available.extend((index, gap) for gap in range(1, len(word)))
        offset += len(word)
    tags = [f"D{tag}" for mark in marks for tag in mark[2:]]
    initial_capacity = len(available)
    if initial_capacity < len(tags):
        available.extend((index, early_gap) for index, gap, _, _ in marks
                         for early_gap in range(len(words[index]) - gap))
    assert len(available) >= len(tags)
    destinations = draw.sample(available, len(tags))
    draw.shuffle(tags)
    sites = sorted((index, gap, tag) for (index, gap), tag in zip(destinations, tags))
    return sites, initial_capacity


def phase_slots(words):
    slots = []
    start = 0
    for index, word in enumerate(words):
        if start >= OPENING:
            slots.append(index)
        start += len(word)
    return slots


def emit(words, mark_sites, decoys, naming):
    insertions = defaultdict(dict)
    for index, gap, tag in mark_sites + decoys:
        assert gap not in insertions[index]
        insertions[index][gap] = tag
    output = []
    for index, word in enumerate(words):
        edits = insertions[index]
        for gap, letter in enumerate(word):
            if gap in edits:
                output.append(naming[edits[gap]])
            output.append(naming[letter])
        if len(word) in edits:
            output.append(naming[edits[len(word)]])
    return output


def make_body(envelope, cap, naming, draw):
    words, marks = body_plan(envelope, cap, draw("marks"))
    decoys, initial_capacity = make_decoys(words, marks, draw("decoys"))
    order_draw = draw("order")
    flips = [order_draw.randrange(2) for _ in marks]
    slots = phase_slots(words)
    assert len(slots) >= 2 or not marks
    shift = draw("phase").randrange(1, len(slots)) if len(slots) >= 2 else 0
    rotation = dict(zip(slots, slots[shift:] + slots[:shift]))

    sites = {arm: [] for arm in ARMS}
    for (index, gap, a, b), flipped in zip(marks, flips):
        width = len(words[index])
        sites["plant"].extend(((index, width - gap, a), (index, width, b)))
        first, last = (b, a) if flipped else (a, b)
        sites["order"].extend(((index, width - gap, first), (index, width, last)))
        destination = rotation[index]
        sites["phase"].extend(((index, width - gap, a), (destination, len(words[destination]), b)))
    tapes = {arm: emit(words, edits, decoys, naming) for arm, edits in sites.items()}
    assert len({len(tape) for tape in tapes.values()}) == 1
    return tapes, {
        "used_words": len(words), "marks": marks, "decoys": decoys, "flips": flips,
        "shift": shift, "initial_decoy_capacity": initial_capacity,
    }


def build(seed=SEED, count=COUNT, caps=LENGTHS, reserved_extra=None, letters=272,
          root_sampler=sample_envelopes):
    tickets = []
    editions = {}
    snapshots = {}
    for edition in EDITIONS:
        words, sha256 = load_words(edition)
        prior = sample_envelopes(words, w409_rng("roots", edition), 144)
        if reserved_extra:
            prior += reserved_extra[edition]
        selected = root_sampler(
            words, rng_for(seed, "roots", edition), count * len(caps), prior, letters=letters
        )
        alphabet = sorted({ch for rune in words.values() for word in rune for ch in word})
        snapshots[edition] = sha256
        editions[edition] = []
        for packet in range(count):
            naming = dict(zip(
                alphabet + list(TAGS),
                rng_for(seed, "naming", edition, packet).sample(range(83), len(alphabet) + len(TAGS)),
            ))
            packet_roots = selected[packet * len(caps):(packet + 1) * len(caps)]
            truth = {"naming": naming, "roots": packet_roots, "bodies": []}
            editions[edition].append(truth)
            frames = {arm: [] for arm in ARMS}
            for body, (cap, (runo, lo, hi)) in enumerate(zip(caps, packet_roots)):
                def draw(purpose):
                    return rng_for(seed, purpose, edition, packet, body)

                tapes, plan = make_body(words[runo][lo:hi], cap, naming, draw)
                truth["bodies"].append(plan)
                for arm in ARMS:
                    frames[arm].append(tapes[arm])
            for arm in ARMS:
                tickets.append(((edition, packet, arm), frames[arm]))
    rng_for(seed, "tickets").shuffle(tickets)
    views = {}
    key = {}
    for index, (tag, bodies) in enumerate(tickets):
        identifier = f"t{index:03d}"
        views[identifier] = bodies
        key[identifier] = tag
    truth = {"editions": editions, "lookup": key, "books": snapshots, "seed": seed, "caps": caps}
    if letters != 272:
        truth["letters"] = letters
    return views, truth


def main():
    started = time.monotonic()
    frozen = protocol()
    assert SEED in frozen and "Fixed at " in frozen
    note = NOTE.read_text(encoding="utf-8")
    amendment = note.split("## Follow-up 1 —", 1)[1].split("\n## ", 1)[0].strip()
    assert "seven eligible unmarked gaps" in amendment
    views, truth = build()
    truth["protocol_sha256"] = hashlib.sha256(frozen.encode()).hexdigest()
    truth["completion_sha256"] = hashlib.sha256(amendment.encode()).hexdigest()
    store(BULK / "main_tapes.json", views)
    store(BULK / "main_truth.json", truth)
    print(f"{len(views)} tapes in {time.monotonic() - started:.3f} s")


if __name__ == "__main__":
    main()
