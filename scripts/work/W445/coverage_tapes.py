"""Generate fresh fully held-out stress tapes from unused W445 passage roots."""

import hashlib
from itertools import accumulate
import time

from homophone_tapes import allocate, emit, widths
from make_tapes import BULK, COUNT, NOTE, build, load, load_words, rng_for, sample_envelopes, store, w409_rng
from omission_tapes import choose_profiles
from ordinal_tapes import reservations


SEED = "20261209:W445:coverage_confirm"
WIDTHS = (221, 193, 177)
GRID = 12


def available_stretches(words, reserved):
    for runo in range(17, 51):
        blocked = sorted((lo, hi) for rune, lo, hi in reserved if rune == runo)
        start = 0
        for lo, hi in blocked:
            if lo > start:
                yield runo, start, lo
            start = max(start, hi)
        if start < len(words[runo]):
            yield runo, start, len(words[runo])


def earliest_packing(words, reserved, letters):
    roots = []
    for runo, lo, hi in available_stretches(words, reserved):
        start = lo
        raw = 0
        for index in range(lo, hi):
            raw += len(words[runo][index])
            if raw >= letters:
                roots.append([runo, start, index + 1])
                start = index + 1
                raw = 0
    return roots


def draw_packing(words, draw, quota, reserved, letters):
    roots = earliest_packing(words, reserved, letters)
    draw.shuffle(roots)
    assert len(roots) >= quota
    return roots[:quota]


def prior_sources():
    saved = reservations()
    earlier = load(BULK / "ordinal_truth.json")["base"]["editions"]
    for edition, packets in earlier.items():
        saved[edition].extend([rune, lo, lo + body["used_words"]]
                              for packet in packets for (rune, lo, _), body in zip(packet["roots"], packet["bodies"]))
    return saved


def choose_width(books, earlier):
    capacity = {}
    for letters in WIDTHS:
        case = {}
        for edition, words in books.items():
            previous = sample_envelopes(words, w409_rng("roots", edition), 144)
            case[edition] = len(earliest_packing(words, previous + earlier[edition], letters))
        capacity[letters] = case
        if min(case.values()) >= COUNT * GRID:
            return letters, capacity
    return None, capacity


def main():
    start = time.monotonic()
    note = NOTE.read_text().split("## Follow-up 10 —", 1)[1].split("\n## ", 1)[0].strip()
    assert SEED in note and "before drawing" in note
    earlier = prior_sources()
    books = {edition: load_words(edition)[0] for edition in ("EN", "FI")}
    letters, capacity = choose_width(books, earlier)
    print(f"packing capacity {capacity}, chosen minimum {letters}")
    if letters is None:
        store(BULK / "coverage_capacity.json", capacity)
        return
    base, truth = build(SEED, caps=(letters - 1,) * GRID, letters=letters, reserved_extra=earlier,
                        root_sampler=draw_packing)
    partial, damage = choose_profiles(books, base, truth, seed=SEED)
    by_edition = {edition: widths(words) for edition, words in books.items()}
    new = []
    bank = {}
    for ticket, (edition, packet, arm) in truth["lookup"].items():
        naming = truth["editions"][edition][packet]["naming"]
        chart = allocate(naming, by_edition[edition], rng_for(SEED, "homophone_naming", edition, packet))
        bank[f"{edition}:{packet}"] = chart
        new.append((ticket, "omission", partial[ticket, "both"]))
        for mode in ("reset", "stagger"):
            tapes = []
            for index, tape in enumerate(base[ticket]):
                rng = rng_for(SEED, "homophone_phase", edition, packet, index)
                phase = {symbol: rng.randrange(len(slots)) if mode == "stagger" else 0
                         for symbol, slots in chart.items()}
                tapes.append(emit(tape, naming, chart, phase))
            new.append((ticket, mode, tapes))
    rng_for(SEED, "profiles").shuffle(new)
    blind, lookup, recorded = {}, {}, {}
    for index, (base_id, mode, tapes) in enumerate(new):
        key = f"g{index:03d}"
        blind[key] = {"bounded": mode == "omission", "tapes": tapes}
        lookup[key] = base_id, mode
        if mode == "omission":
            recorded[key] = damage[base_id, "both"]
    store(BULK / "coverage_confirm_tapes.json", blind)
    store(BULK / "coverage_confirm_truth.json", {
        "base": truth, "clean": base, "lookup": lookup, "damage": recorded, "charts": bank,
        "capacity": capacity, "protocol_sha256": hashlib.sha256(note.encode()).hexdigest(),
    })
    print(f"{len(blind)} fresh coverage tickets in {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
