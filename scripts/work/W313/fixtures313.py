"""Draw matched width-17 synthetic packets and regenerate the development case."""

import itertools
import random
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W313"
RESULT = ROOT / "results/work/W313"
sys.path.insert(0, str(ROOT / "scripts/work/W294"))

import solver
from fixtures import ALPHABET, LENGTHS, READERS, SIZE, menu, model, source
from run import file_pin, load, save

WIDTH, BANK_SIZE, ATTEMPTS = 17, 32, 128
POSITIONS = tuple(range(13, 18))
SEEDS = tuple(range(313010, 313026))
BOOK = ROOT / model.SOURCES["FI30"]


def stream(seed, role):
    return random.Random(f"W313:{seed}:{role}")


def encode(opening):
    return tuple(tuple(ALPHABET.index(p) for p in row) for row in opening)


def topology(rows):
    for i, j in itertools.combinations(range(len(rows)), 2):
        depth = min(model.expected_prefix(i, j), len(rows[i]))
        if rows[i][:depth] != rows[j][:depth]:
            return False
        if depth < len(rows[i]) and rows[i][depth] == rows[j][depth]:
            return False
    return True


def neighbours(opening, positions, readers=READERS):
    """Use cell, alternative rank, body order on an integer-coded opener."""
    for cell in positions:
        j = cell - 1
        for rank in range(readers):
            for panel, row in enumerate(opening):
                if row[j] != rank:
                    edited = row[:j] + (rank,) + row[j + 1:]
                    yield (cell, rank, panel), opening[:panel] + (edited,) + opening[panel + 1:]


@lru_cache(maxsize=1)
def pools():
    return source.verse_halves("FI30")


def draw_opening(pool, rng):
    """Use W240's source draws and stop internal branches at the crib width."""
    rows, origins = [None] * len(LENGTHS), []

    def visit(node, prefix, forbidden):
        stop = WIDTH if isinstance(node, int) else min(WIDTH, node[0])
        segment, origin = pool.draw(prefix, stop - len(prefix), rng, forbidden)
        text = prefix + segment
        origins.append((leaves(node), len(prefix), stop, origin))
        if stop == WIDTH:
            for panel in leaves(node):
                rows[panel] = text
        else:
            sibling_letters = set()
            for child in node[1]:
                sibling_letters.add(visit(child, text, sibling_letters))
        return segment[0]

    visit(model.TREE, "", ())
    return tuple(rows), origins


def build_bank():
    early, _ = pools()
    rng = stream(313000, "bank")
    bank, seen = [], set()
    for number in range(1, ATTEMPTS + 1):
        try:
            opening, origins = draw_opening(early, rng)
        except ValueError:
            continue
        if opening in seen:
            continue
        assert topology(opening)
        seen.add(opening)
        bank.append({"opening": opening, "origins": origins, "attempt": number})
        if len(bank) == BANK_SIZE:
            break
    assert len(bank) == BANK_SIZE
    return {"book": file_pin(BOOK), "entries": bank}


def leaves(node):
    if isinstance(node, int):
        return (node,)
    return tuple(panel for child in node[1] for panel in leaves(child))


def complete(opening, late, rng):
    bodies, origins = [None] * len(opening), []

    def visit(node, prefix, forbidden):
        leaf = isinstance(node, int)
        stop = LENGTHS[node] if leaf else node[0]
        supplied = opening[leaves(node)[0]][len(prefix):stop]
        text = prefix + supplied
        if len(text) < stop:
            tail, origin = late.draw(text, stop - len(text), rng, () if supplied else forbidden)
            origins.append((leaves(node), len(text), stop, origin))
            text += tail
        if leaf:
            bodies[node] = text
        else:
            taken = set()
            for child in node[1]:
                next_char = visit(child, text, taken)
                assert next_char not in taken
                taken.add(next_char)
        return text[len(prefix)]

    visit(model.TREE, "", ())
    model.check_tree(bodies)
    assert tuple(row[:WIDTH] for row in bodies) == opening
    return bodies, origins


def make_ticket(seed, record, index):
    bank = [encode(entry["opening"]) for entry in record["entries"]]
    opener = bank[index]
    genuine = {b"".join(bytes(row) for row in member) for member in bank}
    edits = [(edit, alternate) for edit, alternate in neighbours(opener, POSITIONS)
             if topology(alternate) and b"".join(bytes(row) for row in alternate) not in genuine]
    edit, alternate = stream(seed, "edit").choice(edits)
    cell, rank, panel = edit
    delta = [(i, j, q) for i, (head, other) in enumerate(zip(opener, alternate))
             for j, (p, q) in enumerate(zip(head, other)) if p != q]
    assert delta == [(panel, cell - 1, rank)] and model.FORKS[panel] < cell
    model.check_tree(alternate, clipped=True)
    assert all(alternate != member for member in bank)

    rng = stream(seed, "source")
    original = tuple(record["entries"][index]["opening"])
    for tries in range(1, ATTEMPTS + 1):
        try:
            bodies, origins = complete(original, pools()[1], rng)
            break
        except ValueError:
            continue
    else:
        return None, {"source_unavailable": True, "attempts": ATTEMPTS}
    deck = list(range(SIZE))
    stream(seed, "deck").shuffle(deck)
    schedule_index = stream(seed, "schedule").randrange(len(menu()))
    a, b, depth = menu()[schedule_index]
    reads = {ch: (a * i + b) % SIZE for i, ch in enumerate(ALPHABET)}
    wire = [model.encrypt(body, deck, depth, reads)[0] for body in bodies]
    assert all(p != q for body in wire for p, q in zip(body, body[1:]))
    mutant = bank[:index] + [alternate] + bank[index + 1:]
    order = ["correct", "wrong"]
    stream(seed, "packet-order").shuffle(order)
    packets = {arm: {"bank": bank if label == "correct" else mutant, "wire": wire}
               for arm, label in zip("ab", order)}
    truth = {"index": index, "bodies": bodies, "deck": deck, "schedule": schedule_index,
             "edit": edit, "source_windows": origins, "arms": dict(zip("ab", order)),
             "attempts": tries, "editable_choices": len(edits)}
    return packets, truth


def prepare(directory):
    directory.mkdir()
    record = build_bank()
    save(directory / "bank.json.gz", record)
    present = stream(313000, "truth-index").sample(range(BANK_SIZE), len(SEEDS))
    evaluator = directory / "evaluator"
    evaluator.mkdir()
    for seed, index in zip(SEEDS, present):
        packets, truth = make_ticket(seed, record, index)
        save(evaluator / f"{seed}.json.gz", truth)
        if packets is None:
            save(directory / f"{seed}.unavailable.json", {"attempts": ATTEMPTS})
            continue
        for arm, packet in packets.items():
            save(directory / f"{seed}-{arm}.input.json.gz", packet)


def archive(directory):
    """Recreate the archived public synthetic benchmark from scratch in W313."""
    import late_openers
    from fixtures import frozen_bank

    directory.mkdir()
    bank = directory / "regenerated-bank.json.gz"
    save(bank, frozen_bank())
    late_openers.BANK, late_openers.WORK = bank, directory
    seed = 272314
    late_openers.prepare(directory, seed)
    truth = load(directory / "answers.private.json.gz")
    old_bank = [encode(e["opening"]) for e in load(bank)["entries"]]
    run = next(r for r in load(ROOT / "results/work/W294/late_openers.json")["rows"] if r["seed"] == seed)
    later = next(r for r in load(ROOT / "results/work/W294/long_forecasts.json")["rows"] if r["seed"] == seed)
    old_errors = late_openers.selections()[seed]["metrics"]["40"]["grade"]["wrong_cells"]
    late_errors = [cell for block in later["blocks"] for cell in block.get("wrong_cells", [])]
    targets = {(model.NAMES.index(cell["body"]), cell["cell"] - 1): ALPHABET.index(cell["forecast"])
               for cell in old_errors + late_errors}
    assert len(targets) == 6
    wrong = old_bank[truth["chosen"]["bank_index"]]
    known_keys = [(row["schedule"], row["key"]) for row in run["horizons"]["full"]["witnesses"]]
    return truth, wrong, targets, known_keys
