"""Primary W425 linked-crib screen. Run with python3 -B."""

import csv
import json
import random
import unicodedata
from collections import defaultdict
from itertools import combinations, groupby, permutations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W425"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
WORDS = ("πρωτομαίστωρ", "αὐθεντία")
ARMS = ("stripped", "accent")
ORDERS = ("title-first", "honorific-first")
RULES = ((ORDERS[0], 1), (ORDERS[0], 2), (ORDERS[1], 2))
ACCENTS = {"\u0300", "\u0301", "\u0342"}
GLYPHS = range(83)


def tokenize(word, accented):
    letters = []
    for char in unicodedata.normalize("NFD", word.lower()):
        if not unicodedata.combining(char):
            letters.append((char, False))
        elif accented and char in ACCENTS:
            letters[-1] = (letters[-1][0], True)
    return tuple((*letter, i > 0 and letter == letters[i - 1])
                 for i, letter in enumerate(letters))


def sources():
    return {arm: tuple(tokenize(word, arm == "accent") for word in WORDS) for arm in ARMS}


def opportunity(title, companion):
    positions = [i for i, token in enumerate(companion) if token in title]
    return {"types": len({companion[i] for i in positions}), "offsets": positions}


def eligible(opportunities):
    return opportunities["types"] >= 2 and len(opportunities["offsets"]) >= 3


def read_csv():
    rows = defaultdict(list)
    with CSV.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            rows[row["message"]].append((int(row["index"]), int(row["row_pair"]),
                                          row["type"], row["digits_base5"], int(row["value"])))
    assert set(rows) == set(PANELS)
    return dict(rows)


def body_and_rows(rows):
    assert [row[0] for row in rows] == list(range(len(rows)))
    spans = []
    for ordinal, group in groupby(rows, key=lambda row: row[1]):
        cells = list(group)
        assert ordinal == len(spans)
        spans.append((cells[0][0], len(cells)))
    return tuple(row[-1] for row in rows), tuple(spans)


def panel_sites(rows, order, ordinal, title_width, companion_width):
    # The title's ordinal is counted among row pairs that fit a full title.
    title_starts = [(start, size) for start, size in rows if size >= title_width]
    if len(title_starts) < ordinal:
        return None
    title_at, _ = title_starts[ordinal - 1]
    other_starts = [start for start, size in rows if size >= companion_width]
    if order == "title-first":
        companion_at = next((start for start in other_starts if start > title_at), None)
    else:
        companion_at = next((start for start in reversed(other_starts) if start < title_at), None)
    return (title_at, companion_at) if companion_at is not None else None


def layouts(geometry, normalized):
    menu = {}
    for arm, (title, companion) in normalized.items():
        if not eligible(opportunity(title, companion)):
            continue
        for order, ordinal in RULES:
            sites = [(i, *starts) for i, row_pairs in enumerate(geometry)
                     if (starts := panel_sites(row_pairs, order, ordinal, len(title), len(companion)))]
            menu[(arm, order, ordinal)] = tuple(combinations(sites, 2))
    return menu


def crop(bodies, sites, widths):
    titles, companions = [], []
    for panel, title_at, companion_at in sites:
        titles.append(bodies[panel][title_at:title_at + widths[0]])
        companions.append(bodies[panel][companion_at:companion_at + widths[1]])
    return tuple(titles), tuple(companions)


def extend_chart(words, spans, sealed=()):
    assert len(words) == len(spans)
    encode = dict(sealed)
    decode = {glyph: token for token, glyph in sealed}
    for word, span in zip(words, spans):
        assert len(word) == len(span)
        for token, glyph in zip(word, span):
            if token in encode and encode[token] != glyph:
                return None
            if glyph in decode and decode[glyph] != token:
                return None
            encode[token] = glyph
            decode[glyph] = token
    return tuple(encode.items())


def judge(normalized, titles, companions):
    title, companion = normalized
    sealed = extend_chart((title, title), titles)
    if sealed is None:
        return False, False, False, 0
    named = dict(sealed)
    forecasts = tuple((i, named[token]) for i, token in enumerate(companion) if token in named)
    if not all(span[i] == glyph for span in companions for i, glyph in forecasts):
        return True, False, False, 0
    completed = extend_chart((companion, companion), companions, sealed)
    if completed is None:
        return True, True, False, 0
    encode = dict(completed)
    decode = {glyph: token for token, glyph in completed}
    for word, spans in ((title, titles), (companion, companions)):
        for span in spans:
            assert tuple(encode[token] for token in word) == span
            assert tuple(decode[glyph] for glyph in span) == word
    score = 2 * len(forecasts) if eligible(opportunity(title, companion)) else 0
    return True, True, True, score


def census(bodies, menu, normalized, judge_layout=judge):
    tallies = {}
    witnesses = []
    for label, places in menu.items():
        words = normalized[label[0]]
        totals = dict.fromkeys(("titles", "locked", "exact", "qualified", "maximum"), 0)
        widths = tuple(map(len, words))
        for sites in places:
            titles, companions = crop(bodies, sites, widths)
            trained, locked, exact, score = judge_layout(words, titles, companions)
            totals["titles"] += trained
            totals["locked"] += locked
            totals["exact"] += exact
            totals["qualified"] += bool(score)
            totals["maximum"] = max(totals["maximum"], score)
            if score:
                witnesses.append((label, sites, score))
        tallies["/".join(map(str, label))] = {"menu": len(places), **totals}
    return {"tallies": tallies, "witnesses": witnesses,
            "score": max((row["maximum"] for row in tallies.values()), default=0)}


def random_chart(tokens, first, rng):
    tokens = sorted(set(tokens))
    if first is None:
        return dict(zip(tokens, rng.sample(GLYPHS, len(tokens))))
    tokens.remove(first)
    return {first: 66, **dict(zip(tokens, rng.sample([g for g in GLYPHS if g != 66],
                                                    len(tokens))))}


def make_plant(k, normalized, menu, lengths, seed_start=425100):
    rng = random.Random(seed_start + k)
    order = ORDERS[k // 16]
    arm = ARMS[(k // 8) % 2]
    ordinal = 1 + k % 2 if order == ORDERS[0] else 2
    label = (arm, order, ordinal)
    sites = rng.choice(menu[label])
    return label, sites, *make_packets(normalized[arm], sites, lengths, rng)


def legal_seams(packet):
    return all(body[0] == 66 and all(a is None or a != b for a, b in zip(body, body[1:]))
               for body in packet)


def make_packets(words, sites, lengths, rng):
    title, companion = words
    starts = set(at for _, at, _ in sites), set(at for _, _, at in sites)
    shared_first = title[0] if 0 in starts[0] else companion[0] if 0 in starts[1] else None
    split_first = companion[0] if 0 in starts[1] else None
    def fixed_cells(title_chart, companion_chart):
        packet = [[66] + [None] * (length - 1) for length in lengths]
        for panel, title_at, companion_at in sites:
            packet[panel][title_at:title_at + len(title)] = [title_chart[t] for t in title]
            packet[panel][companion_at:companion_at + len(companion)] = [
                companion_chart[t] for t in companion]
        return packet

    for _ in range(4096):
        shared_chart = random_chart(title + companion, shared_first, rng)
        positive = fixed_cells(shared_chart, shared_chart)
        if legal_seams(positive):
            break
    else:
        raise RuntimeError("shared-chart seam redraw cap")

    for _ in range(4096):
        split_chart = random_chart(companion, split_first, rng)
        if all(shared_chart[token] == split_chart[token] for token in companion):
            continue
        changed = fixed_cells(shared_chart, split_chart)
        if legal_seams(changed):
            break
    else:
        raise RuntimeError("split-chart seam redraw cap")

    return paired_filler(positive, changed, rng)


def paired_filler(positive, changed, rng):
    for a, b in zip(positive, changed):
        for i in range(len(a)):
            assert (a[i] is None) == (b[i] is None)
            if a[i] is None:
                blocked = {a[i - 1], b[i - 1]}
                if i + 1 < len(a):
                    blocked.update((a[i + 1], b[i + 1]))
                a[i] = b[i] = rng.choice([glyph for glyph in GLYPHS if glyph not in blocked])
        for body in (a, b):
            assert body[0] == 66 and all(x != y for x, y in zip(body, body[1:]))
    return tuple(map(tuple, positive)), tuple(map(tuple, changed))


def relabel_companion(words, permutation):
    title, companion = words
    classes = tuple(dict.fromkeys(companion))
    mapping = {token: classes[i] for token, i in zip(classes, permutation)}
    return title, tuple(mapping[token] for token in companion)


def write_receipt(filename, receipt):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / filename).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n",
                                encoding="utf-8")


def main():
    from replay import audit_layouts, check_physical, independent_judge, independent_sources

    started = perf_counter()
    normalized = sources()
    assert normalized == independent_sources()
    opportunities = {arm: opportunity(*words) for arm, words in normalized.items()}
    if not any(map(eligible, opportunities.values())):
        write_receipt("primary.json", {"opportunities": opportunities, "eye_data": False})
        return

    raw = read_csv()
    physical = check_physical(JSON, raw, PANELS)
    bodies, geometry = zip(*(body_and_rows(raw[panel]) for panel in PANELS))
    menu = layouts(geometry, normalized)
    audit_layouts(physical, menu, normalized)
    lengths = list(map(len, bodies))

    def checked_census(packet, words):
        computed = census(packet, menu, words)
        assert computed == census(packet, menu, words, independent_judge)
        return computed

    controls = []
    for k in range(32):
        label, sites, positive, changed = make_plant(k, normalized, menu, lengths)
        row = {"case": k, "label": label, "sites": sites}
        words = normalized[label[0]]
        for name, packet in (("positive", positive), ("changed", changed)):
            spans = crop(packet, sites, tuple(map(len, words)))
            row[name] = {"designated": judge(words, *spans), **checked_census(packet, normalized)}
        controls.append(row)

    eye = checked_census(bodies, normalized)
    assert len({len(set(companion)) for _, companion in normalized.values()}) == 1
    width = len(set(next(iter(normalized.values()))[1]))
    permutations_drawn = random.Random(425399).sample(list(permutations(range(width)))[1:], 399)
    nulls = []
    for permutation in permutations_drawn:
        permuted = {arm: relabel_companion(words, permutation) for arm, words in normalized.items()}
        for arm, words in permuted.items():
            assert opportunity(*words)["types"] == opportunities[arm]["types"]
        nulls.append(checked_census(bodies, permuted)["score"])

    positive = sum(bool(row["positive"]["score"]) for row in controls)
    changed = sum(bool(row["changed"]["score"]) for row in controls)
    numerator = 1 + sum(score >= eye["score"] for score in nulls)
    signal = positive >= 24 and changed <= 2 and eye["score"] > 0 and numerator <= 20
    receipt = {"eye_data": True, "sources": normalized, "opportunities": opportunities,
               "lengths": lengths, "row_pairs": dict(zip(PANELS, geometry)),
               "eye": eye, "controls": controls, "positive_calls": positive,
               "changed_calls": changed, "permutations": permutations_drawn, "null_scores": nulls,
               "inclusive_tail": [numerator, 400], "signal": signal,
               "elapsed_seconds": perf_counter() - started}
    write_receipt("primary.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items()
                      if key not in {"controls", "permutations", "null_scores", "row_pairs"}},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
