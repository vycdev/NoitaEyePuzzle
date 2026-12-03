"""Test distributed escapes with fresh source fragments and unregistered heldouts."""

from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
import sys
import time

from common import GENERATED, LABELS, LENGTHS, LETTERS, SOURCE, case_directory, dump, load, rng_for, sha
from fit import removed_blocks
from generate import book_runes, choose_excluding, make_body, no_doubles, register_fragments
from offset import signature
from wider import train


EXPERIMENT = "carrier"
CASES = 96
ARMS = ("linked", "permuted")
BASE = GENERATED / EXPERIMENT
TRAINING = BASE / "carrier_learned.json"
REFERENCE = BASE / "carrier_reference.json"
PREDICTIONS = BASE / "carrier_predicted.json"


@lru_cache(maxsize=None)
def eligible_starts(text, width):
    return [i for i in range(len(text) - width + 1) if no_doubles(text[i:i + width])]


def register_holdout(runes, case, used, experiment, first_rune):
    rune, width = first_rune + case % 24, 25 + case % 10
    text = runes[rune - 1]
    starts = eligible_starts(text, width)
    rng = rng_for(experiment, "withheld-source", case)
    while True:
        i = rng.choice(starts)
        candidate = text[i:i + width]
        if candidate not in used:
            used.add(candidate)
            return {"rune": rune, "offset": i, "source": candidate, "eligible": len(starts)}


def noise_events(glyphs, span, pool, sizes, rng):
    room = len(glyphs)
    if span is None:
        gaps = sorted(rng.sample(range(1, room), 2))
    else:
        gaps = [rng.randrange(1, span[0]), rng.randrange(span[1] + 1, room)]
    nonreserved = [glyph for glyph in LABELS if glyph not in pool]
    events = []
    for gap, size in zip(gaps, sizes):
        markers = []
        filler = []
        for i in range(size):
            markers.append(choose_excluding(rng, pool, markers[-1:]))
            bad = filler[-1:] + ([glyphs[gap]] if i + 1 == size else [])
            filler.append(choose_excluding(rng, nonreserved, bad))
        events.append({"gap": gap, "markers": markers, "filler": filler})
    return events


def add_noise(body, events, removed):
    glyphs = body["glyphs"][:-removed]
    for event in reversed(events):
        glyphs[event["gap"]:event["gap"]] = event["markers"] + event["filler"]
    span = body["span"]
    if span is not None:
        before = sum(len(event["markers"]) + len(event["filler"])
                     for event in events if event["gap"] < span[0])
        span = [edge + before for edge in span]
    assert len(glyphs) == len(body["glyphs"])
    assert no_doubles(glyphs)
    return {"glyphs": glyphs, "span": span, "width": body["width"]}


def generate(experiment=EXPERIMENT, cases=CASES, training_runes=(1, 27, 40),
             first_rune=3, expose_training_spans=True):
    destination = GENERATED / experiment
    runes = book_runes()
    fragments = register_fragments(runes, training_runes, experiment)
    frequencies = Counter("".join(runes[40:49]))
    aliases = sorted(LETTERS, key=lambda letter: (-frequencies[letter], LETTERS.index(letter)))[:22]
    manifest = {"source_sha256": sha(SOURCE), "alias_letters": aliases,
                "burst_count": 2, "cases": cases, "files_sha256": {}}
    used = set()
    for case in range(cases):
        pool = sorted(rng_for(experiment, "shared-pool", case).sample(LABELS, 3))
        case_fragments = fragments + [register_holdout(runes, case, used, experiment, first_rune)]
        copies = [[], []]
        truth = []
        for index, length in enumerate(LENGTHS):
            copy_index = index // 2 if index < 6 else 3 if index >= 7 else None
            source = case_fragments[copy_index]["source"] if copy_index is not None else ""
            rng = rng_for(experiment, "background", case, index)
            sizes = [rng.randint(1, 4), rng.randint(1, 4)]
            trimmed = 2 * sum(sizes)
            base, key = make_body(length, pool, source, runes[40 + index], aliases,
                                  rng_for(experiment, "shared-body", case, index),
                                  2, (1, 2, 3, 4), extra_right=trimmed)
            events = noise_events(base["linked"]["glyphs"][:-trimmed],
                                  base["linked"]["span"], pool, sizes, rng)
            for panel, arm in zip(copies, ARMS):
                panel.append(add_noise(base[arm], events, trimmed))
            truth.append({"base": base, "key": {"copy_index": copy_index, **key},
                          "background": events, "trimmed": trimmed})
        for panel, arm in zip(copies, ARMS):
            withheld = [{"glyphs": body["glyphs"], "width": body["width"]} for body in panel[7:]]
            training = panel[:7] if expose_training_spans else [
                {"glyphs": body["glyphs"], "width": body["width"]} for body in panel[:7]
            ]
            for split, content in (("training", training), ("withheld", withheld)):
                path = case_directory(experiment, split, case) / f"{arm}.json"
                dump(path, content)
                manifest["files_sha256"][str(path.relative_to(destination))] = sha(path)
        path = case_directory(experiment, "truth", case) / "key.json"
        dump(path, {"pool": pool, "bodies": truth, "fragments": case_fragments})
        manifest["files_sha256"][str(path.relative_to(destination))] = sha(path)
    dump(destination / "manifest.json", manifest)


def learn():
    return [{arm: train(load(case_directory(EXPERIMENT, "training", case) / f"{arm}.json"))
             for arm in ARMS} for case in range(CASES)]


def make_reference():
    bank = {}
    runes = book_runes()
    for width in range(25, 35):
        keys = defaultdict(set)
        window_count = 0
        for rune, text in enumerate(runes, 1):
            for start in eligible_starts(text, width):
                key = signature(text[start:start + width]).hex()
                keys[key].add(rune)
                window_count += 1
        bank[width] = {"windows": window_count, "patterns": {key: sorted(runes) for key, runes in keys.items()}}
    return bank


def windows_with_two_blocks(body, pool, mode):
    glyphs = body["glyphs"]
    blocks = removed_blocks(glyphs, pool, mode)
    if blocks is None:
        return {}, []
    dead = {pos for lo, hi in blocks for pos in range(lo, hi)}
    keep = [pos for pos in range(len(glyphs)) if pos not in dead]
    gaps = [bisect_left(keep, lo) for lo, _ in blocks]
    width = body["width"]
    keys = defaultdict(list)
    for start in range(len(keep) - width + 1):
        if sum(start < gap < start + width for gap in gaps) == 2:
            keys[signature([glyphs[pos] for pos in keep[start:start + width]]).hex()].append(start)
    return keys, keep


def test(panel, pool, mode, reference, excluded):
    if pool is None:
        return {"pool": None, "matches": [], "with_reference": [], "rune_excluded": []}
    (a, ka), (b, kb) = [windows_with_two_blocks(body, set(pool), mode) for body in panel]
    width = panel[0]["width"]
    hits = []
    for key in a.keys() & b.keys():
        for i in a[key]:
            for j in b[key]:
                hits.append(([ka[i:i + width], kb[j:j + width]], reference.get(key, [])))
    hits.sort()
    return {"pool": pool, "matches": [pair for pair, _ in hits],
            "with_reference": [pair for pair, sources in hits if sources],
            "rune_excluded": [pair for pair, sources in hits if any(rune != excluded for rune in sources)]}


def predict():
    fits, reference = load(TRAINING), load(REFERENCE)
    rows = []
    for case in range(CASES):
        row = {}
        for arm in ARMS:
            panel = load(case_directory(EXPERIMENT, "withheld", case) / f"{arm}.json")
            pool = fits[case][arm]["fits"]["copies"]["winner"]
            membership = reference[str(panel[0]["width"])]["patterns"]
            row[arm] = {mode: test(panel, pool, mode, membership, 3 + case % 24)
                        for mode in ("linked", "constant")}
        rows.append(row)
    return {"training_sha256": sha(TRAINING), "reference_sha256": sha(REFERENCE), "cases": rows}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("generate", "learn", "reference", "predict"):
        raise SystemExit("usage: carrier.py generate|learn|reference|predict")
    action = sys.argv[1]
    t0 = time.monotonic()
    if action == "generate":
        generate()
        artifact = BASE / "manifest.json"
    elif action == "learn":
        dump(TRAINING, learn())
        artifact = TRAINING
    elif action == "reference":
        dump(REFERENCE, make_reference())
        artifact = REFERENCE
    else:
        dump(PREDICTIONS, predict())
        artifact = PREDICTIONS
    print(f"carrier {action}: {time.monotonic() - t0:.3f}s, SHA-256 {sha(artifact)}")


if __name__ == "__main__":
    main()
