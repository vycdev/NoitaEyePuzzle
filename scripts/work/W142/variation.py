"""Follow-up F synthetic marker variability as a training discriminator."""

from collections import defaultdict
from itertools import combinations
from time import perf_counter

from exposure import ARMS, arm_name, evaluate, fixture_stream, genuine, project_windows, replay_projected
from plants import BACKGROUND_WORDS, verse_words
from replay import route
from screen import LENGTHS, TRAIN, atlas_masks, geometry, save, utc

SEEDS = (14220268000, 14220268001, 14220268002)
SOURCE_WORD_OFFSET = 48_640
PANEL_WORDS = 84
PACKETS = 24


def variations(hits, width, body, h, t):
    parts = set()
    for (a, b), (c, d) in combinations(hits, 2):
        assert a <= c
        if b + width <= c and b - a != d - c and body[a + h] != body[c + h] and body[b + t] != body[d + t]:
            parts.update((b - a, d - c))
    return tuple(sorted(parts))


def reference_variations(hits, width, body, h, t):
    bounds = {}
    for a, b in hits:
        key = b - a, body[a + h], body[b + t]
        end, latest = bounds.get(key, (b + width, a))
        bounds[key] = (min(end, b + width), max(latest, a))
    parts = set()
    for left, right in combinations(bounds, 2):
        if any(a == b for a, b in zip(left, right)):
            continue
        low_l, high_l = bounds[left]
        low_r, high_r = bounds[right]
        if low_l <= high_r or low_r <= high_l:
            parts.update((left[0], right[0]))
    return tuple(sorted(parts))


def score(hits, parts):
    counts = [len({b - a for a, b in h}) for h in hits]
    return (sum(bool(part) for part in parts), sum(map(len, parts)),
            sum(bool(n) for n in counts), sum(counts))


def rank(groups, bodies, w, h, t, variation):
    priorities = {}
    for key, entries in groups.items():
        training = entries[:TRAIN]
        strong_support = sum(bool(variation(sorted(hits), w, body, h, t))
                             for body, hits in zip(bodies[:TRAIN], training))
        priorities[key] = (strong_support, sum(bool(hits) for hits in training),
                           len({b - a for hits in training for a, b in hits}))
    top = max(priorities.values())
    key = min(key for key, count in priorities.items() if count == top)
    hits = tuple(tuple(sorted(h)) for h in groups[key])
    parts = tuple(variation(hit, w, body, h, t) for hit, body in zip(hits, bodies))
    return {"key": key, "training_priority": top, "hits": hits,
            "participating": parts, "score": score(hits[TRAIN:], parts[TRAIN:])}


def variant_arm(bodies, geometry, arm):
    w, h, t = arm
    groups = defaultdict(lambda: [list() for _ in bodies])
    for i, entries in enumerate(project_windows(bodies, geometry[w], h, t, w)):
        for a, b, key in entries:
            groups[key][i].append((a, b))
    return rank({key: g for key, g in groups.items() if any(g[:TRAIN])},
                bodies, w, h, t, variations)


def replay_arm(bodies, arm):
    w, h, t = arm
    strings = defaultdict(lambda: [list() for _ in bodies])
    for i, body in enumerate(bodies):
        text = "".join(map(chr, body))
        for a, tails in route(w, i).items():
            for b in tails:
                suffix = text[b:b + w]
                key = text[a + 1 - h] + suffix[:t] + suffix[t + 1:]
                strings[key][i].append((a, b))
    groups = {tuple(map(ord, key)): g for key, g in strings.items() if any(g[:TRAIN])}
    return rank(groups, bodies, w, h, t, reference_variations)


def genuine_scores(bodies, recorded, fixture, widths=(2, 3)):
    head, tail = fixture["marker"]
    omitted_head, omitted_tail = fixture["omission"]
    for arm in ARMS:
        w, h, t = arm
        if w not in widths:
            continue
        result = recorded[arm_name(arm)]
        if h != omitted_head or result["score"][0] < 3:
            continue
        for offset in range(4 - w):
            if t + offset != omitted_tail:
                continue
            key = (head[1 - h],) + tuple(tail[offset + n] for n in range(w) if n != t)
            if result["key"] != key:
                continue
            genuine = 0
            for body, true, hits in zip(bodies[TRAIN:], fixture["layouts"][TRAIN:],
                                        result["hits"][TRAIN:]):
                witnessed = [(a, b + offset) for a, b, _ in true if (a, b + offset) in hits]
                genuine += bool(reference_variations(witnessed, w, body, h, t))
            if genuine >= 3:
                yield result["score"]
                break


def varied_genuine(bodies, recorded, fixture):
    return any(genuine_scores(bodies, recorded, fixture))


def compact_verse():
    """Adapt disjoint 42+42 word blocks to the original generator's interface."""
    source = verse_words()
    view = []
    for j in range(PACKETS):
        for i, n in enumerate(LENGTHS):
            start = SOURCE_WORD_OFFSET + (j * len(LENGTHS) + i) * PANEL_WORDS
            half = PANEL_WORDS // 2
            block = source[start:start + PANEL_WORDS]
            assert len(block) == PANEL_WORDS and sum(map(len, block[:half])) >= n
            # The extra copies are inert. The first partition is truncated to n
            # letters and the second uses only the first word of each length.
            view.extend((block[:half] * 2)[:BACKGROUND_WORDS])
            view.extend((block[half:] * 2)[:BACKGROUND_WORDS])
    return tuple(view)


def main():
    timer = perf_counter()
    started = utc()
    masks = atlas_masks()
    windows = geometry(masks)
    rows = []
    for plant, decoy, fixture in fixture_stream(masks, windows, PACKETS, 0, SEEDS, compact_verse()):
        row = {"packet": fixture["packet"], "omission": fixture["omission"]}
        if "unavailable" in fixture:
            row["unavailable"] = fixture["unavailable"]
            rows.append(row)
            continue
        for name, bodies in (("plant", plant), ("decoy", decoy)):
            original = evaluate(bodies, windows)
            replay_projected(bodies, original)
            variant = {arm_name(arm): variant_arm(bodies, windows, arm) for arm in ARMS}
            for arm in ARMS:
                assert variant[arm_name(arm)] == replay_arm(bodies, arm)
            row[name] = {label: {"call": any(arm["score"][0] >= 3 for arm in result.values()),
                                 "score": max(arm["score"] for arm in result.values())}
                         for label, result in (("original", original), ("variable", variant))}
            if name == "plant":
                row[name]["original"]["true_call"] = genuine(original, fixture["layouts"],
                                                              fixture["marker"], fixture["omission"])
                row[name]["variable"]["true_call"] = varied_genuine(bodies, variant, fixture)
        rows.append(row)
    save("variation.json", {"started_utc": started, "finished_utc": utc(),
                             "elapsed_seconds": perf_counter() - timer, "seeds": SEEDS,
                             "source_word_offset": SOURCE_WORD_OFFSET, "panel_words": PANEL_WORDS,
                             "rows": rows})


if __name__ == "__main__":
    main()
