"""Held-out forecasting for inverse-only W306 charts."""

from collections import Counter, defaultdict
from itertools import product
import json
import random
from time import perf_counter

from scripts.work.W306 import contexts, placement, replay, sampling, screen as base

PLANT_SEED = 30608
SEED = 20261204315


def functional(values, tokens):
    chart = {}
    for value, token in zip(values, tokens):
        if chart.setdefault(value, token) != token:
            return None
    return chart


def summary(head_chart, head, tail, tags):
    actual = tags[base.HEAD_LENGTH:]
    forecasts = {i: head_chart[glyph] for i, glyph in enumerate(tail) if glyph in head_chart}
    hits = [i for i, predicted in forecasts.items() if predicted == actual[i]]
    distinct = len({actual[i] for i in hits})
    outside = len({actual[i] for i in hits if i >= 5})
    compatible = functional(head + tail, tags) is not None
    if compatible:
        names = defaultdict(set)
        for tag, glyph in zip(tags, head + tail):
            names[tag].add(glyph)
        cap = max(map(len, names.values()))
    else:
        cap = None
    return {"forecasts": forecasts, "hits": hits, "distinct": distinct, "outside": outside,
            "cap": cap, "qualifies": compatible and len(hits) >= 8 and distinct >= 4 and outside >= 3}


def check(head, tail, tags, grade):
    values = head + tail
    groups = {glyph: [i for i, value in enumerate(values) if value == glyph] for glyph in set(values)}
    owners = {glyph: {tags[i] for i in indices} for glyph, indices in groups.items()}
    compatible = all(len(tokens) == 1 for tokens in owners.values())
    assert compatible == (grade["cap"] is not None)
    if compatible:
        alphabet = {tag: tuple(sorted(glyph for glyph, owners_here in owners.items() if tag in owners_here))
                    for tag in set(tags)}
        assert grade["cap"] == max(map(len, alphabet.values()))
        assert tuple(next(iter(owners[glyph])) for glyph in values) == tags
        indices = [alphabet[tag].index(glyph) for tag, glyph in zip(tags, values)]
        assert tuple(alphabet[tag][i] for tag, i in zip(tags, indices)) == values
    reference_forecast = {i: tags[head.index(glyph)] for i, glyph in enumerate(tail) if glyph in head}
    assert grade["forecasts"] == reference_forecast
    correct = [i for i, t in reference_forecast.items() if t == tags[base.HEAD_LENGTH + i]]
    assert grade["hits"] == correct
    return compatible


def windows(body, tags, audit):
    out = {}
    for start in range(base.MASK, len(body) - len(tags) + 1):
        values = body[start:start + len(tags)]
        chart = functional(values, tags)
        if audit:
            equal_first = placement.signature(values)
            assert (chart is not None) == all(tags[i] == tags[j] for i, j in enumerate(equal_first))
        if chart is not None:
            out[start] = values, chart
    return out


def menu(source, bodies, original_frames, audit=False):
    results, examples = {}, []
    for law in base.LAWS:
        tags = base.encode_tags(source, law)
        counts = Counter(head=0, tail=0, exact=0, qualified=0, original_exact=0, original_qualified=0)
        aliases = Counter()
        early = Counter()
        for panel, body in bodies.items():
            first = windows(body, tags[:base.HEAD_LENGTH], audit)
            second = windows(body, tags[base.HEAD_LENGTH:], audit)
            counts["head"] += len(first)
            counts["tail"] += len(second)
            for a, b in product(first, second):
                if a + base.HEAD_LENGTH > b:
                    continue
                head, ht = first[a]
                tail, tt = second[b]
                overlap = ht.keys() & tt.keys()
                compatible = all(ht[glyph] == tt[glyph] for glyph in overlap)
                if audit:
                    assert compatible == (functional(head + tail, tags) is not None)
                if not compatible:
                    continue
                grade = summary(ht, head, tail, tags)
                assert grade["cap"] is not None
                if audit:
                    assert check(head, tail, tags, grade)
                original = base.Frame(panel, a, b) in original_frames
                counts["exact"] += 1
                counts["qualified"] += int(grade["qualifies"])
                counts["original_exact"] += int(original)
                counts["original_qualified"] += int(original and grade["qualifies"])
                aliases[grade["cap"]] += 1
                early[len(grade["hits"])] += 1
                if audit:
                    examples.append({"law": law, "frame": [panel, a, b], "original": original,
                                     "grade": grade})
        results[law] = {"counts": counts, "alias_caps": aliases, "forecast_hits": early}
    return results, examples


def controls(source):
    rng = random.Random(PLANT_SEED)
    witnesses = []
    for law, geometry, replicate in product(base.LAWS, ("row", "packed"), range(4)):
        start = 25 + 26 * (replicate % 3) if geometry == "row" else 38 + 7 * replicate
        b = start + (26 if geometry == "row" else base.HEAD_LENGTH)
        frame = base.Frame("plant", start, b)
        tags = base.encode_tags(source, law)
        alphabet = tuple(dict.fromkeys(tags))
        labels = rng.sample(range(83), len(alphabet) + 1)
        chart, alternate = dict(zip(alphabet, labels)), labels[-1]
        emitted = tuple(alternate if i == 13 else chart[tag] for i, tag in enumerate(tags))
        assert tags[13] == ("K", 0)
        raw = [rng.randrange(83) for _ in range(130)]
        for position, glyph in zip(frame.positions(), emitted):
            raw[position + 1] = glyph
        cells = replay.physical_cells(replay.paint_carrier(raw))[1:]
        values = frame.extract(tuple(cell.value for cell in cells))
        assert values == emitted
        head, tail = values[:base.HEAD_LENGTH], values[base.HEAD_LENGTH:]
        trained = functional(head, tags[:base.HEAD_LENGTH])
        good = summary(trained, head, tail, tags)
        assert check(head, tail, tags, good) and good["cap"] == 2 and good["qualifies"]
        changed = []
        for i, tag in enumerate(tags[base.HEAD_LENGTH:]):
            if tag[0] == "U":
                raw[b + i + 1] = chart["P", 0]
                changed.append(i)
        bad_cells = replay.physical_cells(replay.paint_carrier(raw))[1:]
        bad_tail = tuple(cell.value for cell in bad_cells[b:b + base.TAIL_LENGTH])
        assert bad_tail[:5] == tail[:5] and functional(bad_tail, tags[base.HEAD_LENGTH:]) is not None
        bad = summary(trained, head, bad_tail, tags)
        assert not check(head, bad_tail, tags, bad)
        assert len(bad["hits"]) >= 8 and not bad["qualifies"]
        assert [i for i in bad["forecasts"] if i not in bad["hits"]] == changed
        witnesses.append({"law": law, "geometry": geometry, "frame": [start, b],
                          "positive": good, "changed_offsets": changed, "negative": bad})
    return witnesses


def score(result):
    return sum(row["counts"]["qualified"] for row in result.values())


def main():
    start, begun = base.utc(), perf_counter()
    source = base.load_source((base.ROOT / base.SOURCE_PATH).read_bytes())
    plants = controls(source)
    bodies, starts, records = base.load_target((base.ROOT / base.TRIGRAMS).read_bytes())
    atlas = (base.ROOT / base.ATLAS).read_text()
    original, _ = base.frames_for({p: len(bodies[p]) for p in base.NAMES}, starts, base.atlas_rows(atlas))
    geometry, _ = replay.audit_geometry(
        (base.ROOT / base.MESSAGES).read_bytes(), atlas, base.NAMES, records, starts, original)
    target, compatible = menu(source, bodies, original, audit=True)
    for row in compatible:
        panel, head, tail = row["frame"]
        cells = geometry[panel]
        pos = base.Frame(panel, head, tail).positions()
        observed = tuple(cells[i].value for i in pos)
        assert observed == base.Frame(panel, head, tail).extract(bodies[panel])
        row["physical_glyphs"] = observed
        row["physical_pupils"] = [cells[i].coordinates for i in pos]
    distance = json.loads((base.RESULTS / "distance.json").read_text())
    assert target["repeat"]["counts"]["exact"] == distance["target"]["inverse"].get("0", 0)
    assert target["repeat"]["counts"]["original_exact"] == distance["primary"]["inverse"].get("0", 0)
    decoys, _ = contexts.source_controls(source)
    rng = random.Random(SEED)
    nulls = {"source": [], "euler": []}
    for i, decoy in enumerate(decoys, 1):
        counts, _ = menu(decoy, bodies, original)
        nulls["source"].append(counts)
        shuffled = {p: sampling.euler_reorder(body, rng) for p, body in bodies.items()}
        counts, _ = menu(source, shuffled, original)
        nulls["euler"].append(counts)
        if i % 50 == 0:
            print(f"{i}/{base.DRAWS} draws per null, {perf_counter() - begun:.1f}s", flush=True)
    observed = score(target)
    tails = {k: 1 + sum(score(draw) >= observed for draw in draws) for k, draws in nulls.items()}
    output = {"start_utc": start, "end_utc": base.utc(), "seconds": perf_counter() - begun,
              "seeds": {"plants": PLANT_SEED, "source": contexts.SOURCE_SEED, "euler": SEED},
              "controls": plants, "target": target, "exact_matches": compatible, "nulls": nulls,
              "tail_numerators": tails, "tail_denominator": base.DRAWS + 1}
    (base.RESULTS / "homophones.json").write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"seconds": output["seconds"], "target": target, "tails": tails}))


if __name__ == "__main__":
    main()
