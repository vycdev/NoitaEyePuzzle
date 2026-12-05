"""Packet and holdout plumbing for the frozen W376 benchmark."""

from collections import defaultdict
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W350"))
from design350 import (ANCHOR, BOOKS, LABELS, LENGTHS, PHASES, PREFIX, PROPOSALS,
                       Rune, canonical, chart_rows, english_runes, euler_twin,
                       finnish_runes, interval, kth_bit, pairing, popcount, read,
                       seeded, sha, store, ticket)

BULK = ROOT / "generated/work_W376"
RESULTS = ROOT / "results/work/W376"
PRIMARY = "W376|primary"
RUNES = range(10, 17)
PACKETS = 12
OFFSET = 17


def starts(mask, offset=OFFSET):
    return [0] + [offset * ((mask >> bit) & 1) for bit in range(7, -1, -1)]


def cut(length):
    return PREFIX + (length - PREFIX) // 2


def legal_offsets(rune, length, forbidden_first, deltas, occupied):
    hi = len(rune.source) - length + 1
    legal = interval(0, hi) & ~rune.ranks[forbidden_first]
    for lo, end in occupied:
        legal &= ~interval(max(0, lo - length + 1), min(hi, end))
    for j in range(length - 1):
        legal &= ~(rune.deltas[deltas[j % PHASES]] >> j)
        if not legal:
            break
    return legal


def propose(runes, occupied, language, index, attempt):
    def stream(*parts):
        return seeded(PRIMARY, language, index, attempt, *parts)

    assigned = pairing(stream("phase-pairs"))
    shifts = [0] * PHASES
    draws = stream("shifts").sample(range(LABELS), PHASES // 2)
    for (a, b), shift in zip(assigned, draws):
        shifts[a] = shifts[b] = shift
    deck = list(range(LABELS))
    stream("glyph-order").shuffle(deck)
    mask = stream("phase-mask").randrange(1, 256)
    chart = chart_rows(shifts)
    chart_deltas = [(shifts[r] - shifts[(r + 1) % PHASES]) % LABELS for r in range(PHASES)]
    rune_stream = stream("runes")
    numbers = [rune_stream.choice(RUNES) for _ in LENGTHS]
    provisional = defaultdict(list)
    windows, panels = [], []
    for body, (number, framed, phase) in enumerate(zip(numbers, LENGTHS, starts(mask))):
        rune = runes[number]
        length = framed - 1
        eligible = legal_offsets(rune, length, chart[phase].index(deck.index(ANCHOR)),
                                 chart_deltas[phase:] + chart_deltas[:phase],
                                 occupied[number] + provisional[number])
        count = popcount(eligible)
        if not count:
            return f"empty_body_{body}", None
        rank = stream("start", body).randrange(count)
        lo = kth_bit(eligible, rank)
        end = lo + length
        provisional[number].append((lo, end))
        windows.append([number, lo, end, count, rank])
        panels.append([ANCHOR] + [deck[chart[(phase + j) % PHASES][plain]]
                                  for j, plain in enumerate(rune.source[lo:end])])
    assert tuple(map(len, panels)) == LENGTHS
    assert all(all(a != b for a, b in zip(panel, panel[1:])) for panel in panels)
    palette = len({c for panel in panels for c in panel[1:]})
    if palette != LABELS:
        return f"palette_{palette}", None
    return "accepted", {"mask": mask, "pairing": canonical(assigned), "shifts": shifts,
                        "glyph_order": deck, "windows": windows, "panels": panels}


def distribute(training, holdout, tokens, arms):
    for arm, panels in arms.items():
        token = tokens[arm]
        training.append({"id": token, "panels": [row[PREFIX:cut(len(row))] for row in panels]})
        holdout.append({"id": token, "panels": [row[cut(len(row)):] for row in panels]})


def generate():
    began = perf_counter()
    training, holdout, cases = [], [], []
    for language, loader in (("EN", english_runes), ("FI", finnish_runes)):
        book = loader()
        runes = {n: Rune(book[n - 1]) for n in RUNES}
        occupied = defaultdict(list)
        for index in range(PACKETS):
            case = {"language": language, "index": index, "attempts": []}
            cases.append(case)
            for attempt in range(1, PROPOSALS + 1):
                outcome, plant = propose(runes, occupied, language, index, attempt)
                case["attempts"].append(outcome)
                if plant is not None:
                    break
            if plant is None:
                case["status"] = "proposal_cap"
                continue
            case.update(plant)
            for number, lo, hi, *_ in plant["windows"]:
                occupied[number].append((lo, hi))
            try:
                twin = euler_twin(plant["panels"], PRIMARY, language, index)
            except RuntimeError as error:
                case.update(status="euler_cap", error=str(error))
                continue
            if twin == plant["panels"]:
                case["status"] = "euler_identity"
                continue
            case["status"] = "complete"
            case["euler_panels"] = twin
            case["tickets"] = {arm: ticket(PRIMARY, language, index, arm) for arm in ("plant", "euler")}
            distribute(training, holdout, case["tickets"], {"plant": plant["panels"], "euler": twin})

    write_packets(PRIMARY, "primary", training, holdout, cases, began)


def write_packets(namespace, prefix, training, holdout, cases, began):
    seeded(namespace, "training-order").shuffle(training)
    seeded(namespace, "holdout-order").shuffle(holdout)
    names = {kind: f"{prefix}_{kind}.json" for kind in ("training", "holdout", "answers")}
    for kind, rows in zip(names, (training, holdout, cases)):
        store(BULK / names[kind], rows)
    receipt = {"namespace": namespace, "seconds": perf_counter() - began,
               "tickets": len(training), "case_count": len(cases),
               "sha256": {name: sha(BULK / name) for name in names.values()}}
    store(RESULTS / f"{prefix}_generation.json", receipt)
    print(receipt)


if __name__ == "__main__":
    generate()
