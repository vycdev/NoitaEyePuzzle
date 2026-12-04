"""Independent W299 coordinates, equality kernels, forecasts and null scores."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import sys
from time import perf_counter
from unicodedata import normalize

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W299"
sys.path.append(str(ROOT / "scripts/work/W221"))
import audit as physical

MOD = 83
SOURCE = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
SPELLINGS = ("SILMA", "SILMÄ")
VERSIONS = "AB"
ORDERS = ("AB", "BA", "AA", "BB")
OTHER = {"A": "B", "B": "A"}
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def original_words():
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    quotations = {}
    for variant, j in zip("AB", (877, 20471)):
        text = ["".join(c for c in normalize("NFC", line).upper() if c.isalpha()) for line in lines[j:j + 2]]
        quotations[variant] = text
    heads = {s: {k: v[0].replace("SILMA", s) for k, v in quotations.items()} for s in SPELLINGS}
    tail = {k: v[1] for k, v in quotations.items()}
    return heads, tail


def kernel(sequence):
    return tuple(sequence.index(c) for c in sequence)


def oracle_check(heads, tails, saved):
    assert heads == saved["source_spellings"] and tails == saved["held_lines"]
    for spell, variants in heads.items():
        assert (kernel(variants["A"]) == kernel(variants["B"])) == saved["oracle"][spell][
            "both_full_heads_trainable_on_same_leg"]
        for variant, rival in ("AB", "BA"):
            h, q, alt = variants[variant], tails[variant], tails[rival]
            published = saved["oracle"][spell][variant]
            predicted = [[i, c] for i, c in enumerate(q) if h.find(c) >= 0]
            expected = [[i, x, y] for i, (x, y) in enumerate(zip(q, alt))
                        if x != y and min(h.find(x), h.find(y)) >= 0]
            assert predicted == published["forecasts"]
            assert set(published["distinct_forecast_letters"]) == {c for _, c in predicted}
            assert expected == published["same_chart_differences"]


def read_observed(physical_glyph):
    digits = physical_glyph[1]
    return int("".join(map(str, digits)), base=5)


def check_conflict(record, full, corrected):
    first, second, relation = record
    assert 0 <= first < second < len(corrected)
    if relation == "repeated_letter":
        assert full[first] == full[second] and corrected[first] != corrected[second]
    elif relation == "different_letters":
        assert full[first] != full[second] and corrected[first] == corrected[second]
    else:
        raise AssertionError(relation)


def prepare(atlas, bodies, heads, tails, frames=None, expected=None, checks=None):
    eligible = []
    for i, (row, offset, spelling, arm) in enumerate(product(atlas, (0, 4), SPELLINGS, range(2))):
        legs = [(panel, begin + offset) for panel, begin, _ in atlas[row]]
        if expected is not None:
            saved = expected["rows"][i]
            assert (row, offset, spelling, arm, [list(leg) for leg in legs]) == (
                saved["row"], saved["offset"], saved["spelling"], saved["arm"], saved["legs"])
        candidates = []
        for panel, start in legs:
            for v, rival in ("AB", "BA"):
                head = heads[spelling][v]
                word = head + tails[v]
                width = len(head) + max(map(len, tails.values()))
                observed = tuple(bodies[panel][start:start + width])
                corrected = tuple((value - arm * i) % MOD for i, value in enumerate(observed))
                fits = len(word) <= len(observed)
                trains = fits and kernel(head) == kernel(corrected[:len(head)])
                candidates.append((word, head, start, arm, len(observed), corrected, fits, trains))
                if expected is not None:
                    stored = saved["probes"][len(candidates) - 1]
                    predicted = predicates(candidates[-1], tails[v], tails[rival])
                    assert predicted[:3] == (stored["bounds"], stored["training"], stored["exact"])
                    assert list(map(list, predicted[3])) == stored["forecasts"]
                    assert list(predicted[4]) == stored["different_held_cells"]
                    if stored["conflict"]:
                        check_conflict(stored["conflict"], word, corrected)
                        for j in stored["conflict"][:2]:
                            assert read_observed(frames[panel][start + j + 1]) == observed[j]
                            checks["eye_obstruction_physical_cells"] += 1
                    if stored["exact"]:
                        replay_word(word, stored["chart"], start, arm, frames[panel], checks, "eye")
                    checks["eye_legs"] += 1
        pairs = ((0, 3), (1, 2), (0, 2), (1, 3))
        for order, (left, right) in zip(ORDERS, pairs):
            tests = [candidates[left], candidates[right]]
            if expected is not None:
                different = [predicates(test, tails[v], tails[OTHER[v]]) for test, v in zip(tests, order)]
                assert list(judge(different, order)) == saved["outcomes"][order]
                checks["eye_nominal_assignments"] += 1
            if all(test[-1] for test in tests):
                eligible.append(((row, offset, spelling, arm, order), tuple(panel for panel, _ in legs), tests))
    return eligible


def predicates(candidate, tail, comparison):
    _, head, start, arm, width, corrected, bounds, training = candidate
    if not training:
        return bounds, False, False, (), ()
    n = len(head)
    forecasts = []
    differences = []
    for i, c in enumerate(tail):
        entry = head.find(c)
        if entry < 0:
            continue
        actual = (corrected[n + i] + arm * (n + i)) % MOD
        prediction = (corrected[entry] + arm * (n + i)) % MOD
        forecasts.append((i, c, prediction, actual))
        if i < len(comparison) and comparison[i] in head and comparison[i] != c:
            differences.append(i)
    exact = kernel(head + tail) == kernel(corrected[:n + len(tail)])
    return bounds, training, exact, tuple(forecasts), tuple(differences)


def judge(legs, order):
    bound, training, exact = (all(x[j] for x in legs) for j in range(3))
    power = training and all(len(x[3]) >= 4 and len({f[1] for f in x[3]}) >= 3 for x in legs)
    difference = training and any(x[4] for x in legs)
    qualified = order[0] != order[1] and exact and power and difference
    return bound, training, exact, power, difference, qualified


def matching(edges):
    edges = list(set(map(frozenset, edges)))
    for size in range(min(len(edges), 4), 0, -1):
        if any(len(set.union(*(set(e) for e in subset))) == 2 * size for subset in combinations(edges, size)):
            return size
    return 0


def menu(eligible, tails):
    exact_hits, qualified_edges, qualifying_ids = [], [], []
    for identifier, panels, tests in eligible:
        order = identifier[-1]
        results = [predicates(test, tails[v], tails[OTHER[v]]) for test, v in zip(tests, order)]
        verdict = judge(results, order)
        if verdict[2]:
            exact_hits.append(identifier)
        if verdict[5]:
            qualified_edges.append(panels)
            qualifying_ids.append(identifier)
    score = {"score": matching(qualified_edges), "mixed_exact_count": sum(i[-1][0] != i[-1][1] for i in exact_hits),
             "same_exact_count": sum(i[-1][0] == i[-1][1] for i in exact_hits)}
    return score, exact_hits, qualifying_ids


def replay_word(word, chart, start, arm, raw, checks, label):
    inverse = {v: k for k, v in chart.items()}
    assert len(chart) == len(inverse)
    decoded = []
    for i, letter in enumerate(word, start):
        glyph = read_observed(raw[i + 1])
        assert glyph == (chart[letter] + arm * i) % MOD
        decoded.append(inverse[(glyph - arm * i) % MOD])
        checks[f"{label}_physical_cells"] += 1
    assert "".join(decoded) == word


def null_words(tails):
    rng = Random(2992263)
    repeated = "LAULETAHAN"
    for _ in range(199):
        out = {}
        for version in "AB":
            prefix = repeated if version == "A" else ""
            word = list(tails[version][len(prefix):])
            rng.shuffle(word)
            out[version] = prefix + "".join(word)
            assert Counter(out[version]) == Counter(tails[version])
        yield out


def reverse_build(bodies):
    return physical.plant_geometry(bodies)


def check_plants(atlas, heads, tails, saved, draws, checks):
    rng = Random(2992253)
    row_pairs = [(a, b) for a, b in combinations(atlas, 2)
                 if not ({p for p, _, _ in atlas[a]} & {p for p, _, _ in atlas[b]})]
    for index, (spelling, arm, _) in enumerate(product(SPELLINGS, (0, 1), range(3))):
        pair = rng.choice(row_pairs)
        bodies = {panel: [rng.randrange(MOD) for _ in range(140)] for panel in PANELS}
        packet = saved["packets"][index]
        assert packet["index"] == index
        true, transformed, swapped_sources = {}, {}, {}
        for n, (row, order) in enumerate(zip(pair, ("AB", "BA"))):
            case = packet["cases"][n]
            offset = 4 * ((index + n) % 2)
            assert case["id"] == [row, offset, spelling, arm, order]
            for k, ((panel, begin, _), v) in enumerate(zip(atlas[row], order)):
                start = begin + offset
                head = heads[spelling][v]
                word = head + tails[v]
                alphabet = sorted(set(word))
                key = dict(zip(alphabet, rng.sample(range(MOD), len(alphabet))))
                leg = case["legs"][k]
                assert (key, panel, start, v) == (leg["key"], leg["panel"], leg["start"], leg["version"])
                glyphs = [(arm * i + key[c]) % MOD for i, c in enumerate(word, start)]
                bodies[panel][start:start + len(word)] = glyphs
                assert (all(x != y for x, y in zip(glyphs, glyphs[1:]))) == leg["no_double_span"]
                true[panel] = (word, key, start)
                if k == (index + n) % 2:
                    i, j = leg["wrong_swap"]
                    swapped = list(tails[v])
                    valid = [(a, b) for a, b in combinations(range(len(swapped)), 2)
                             if (v == "B" or a >= 10) and swapped[a] != swapped[b]
                             and all(c in head for c in (swapped[a], swapped[b]))]
                    assert (i, j) == min(valid)
                    swapped[i], swapped[j] = swapped[j], swapped[i]
                    transformed[panel] = (head + "".join(swapped), key, start)
                    alt = tails[OTHER[v]]
                    new_letters = sorted(set(alt) - key.keys())
                    remaining = sorted(set(range(MOD)) - set(key.values()))
                    other_chart = dict(key, **dict(zip(new_letters, remaining)))
                    cross_word = head + alt
                    cross = [(arm * p + other_chart[c]) % MOD for p, c in enumerate(cross_word, start)]
                    # The true continuation has a trained mismatch before any padding.
                    contradictions = [m for m, (a, b) in enumerate(zip(tails[v], alt))
                                      if a in head and b in head and a != b]
                    assert contradictions and not case["cross_source_correct_exact"]
                    assert case["cross_source_wrong_exact"]
                    swapped_sources[panel] = (cross_word, other_chart, start, cross)
                else:
                    assert leg["wrong_swap"] is None
        ready = prepare(atlas, bodies, heads, tails)
        summary, hits, qualifiers = menu(ready, tails)
        positive_frames = reverse_build(bodies)
        for panel, (word, key, start) in true.items():
            replay_word(word, key, start, arm, positive_frames[panel], checks, "plant")
            v = "A" if word.endswith(tails["A"]) else "B"
            checks["plant_forecasts"] += sum(c in heads[spelling][v] for c in tails[v])
        assert summary["score"] == packet["positive_score"]
        assert list(map(list, hits)) == packet["positive_exact_hits"]
        null_scores = [menu(ready, draw)[0] for draw in draws]
        assert null_scores == packet["positive_nulls"]
        assert packet["tail_numerator"] == 1 + sum(n["score"] >= summary["score"] for n in null_scores)
        checks["plant_null_assignments"] += len(draws) * 576
        for panel, (word, key, start) in transformed.items():
            bodies[panel][start:start + len(word)] = [(arm * i + key[c]) % MOD for i, c in enumerate(word, start)]
        wrong_frames = reverse_build(bodies)
        for panel, (word, key, start) in transformed.items():
            replay_word(word, key, start, arm, wrong_frames[panel], checks, "wrong")
        wrong_summary, wrong, wrong_qualifiers = menu(prepare(atlas, bodies, heads, tails), tails)
        assert wrong_summary["score"] == packet["wrong_score"]
        assert list(map(list, wrong)) == packet["wrong_exact_hits"]
        for case in packet["cases"]:
            identity = tuple(case["id"])
            assert case["exact"] == (identity in hits) and case["qualified"] == (identity in qualifiers)
            assert case["wrong_exact"] == (identity in wrong) and case["wrong_qualified"] == (identity in wrong_qualifiers)
        for panel, (word, key, start, values) in swapped_sources.items():
            bodies[panel][start:start + len(word)] = values
        cross_frames = reverse_build(bodies)
        for panel, (word, key, start, values) in swapped_sources.items():
            replay_word(word, key, start, arm, cross_frames[panel], checks, "cross_source")
        checks["synthetic_nominal_assignments"] += 2 * 576


def main():
    started = perf_counter()
    saved, bank, oracle = load("primary.json"), load("controls.json"), load("oracle.json")
    for path, digest in saved["input_sha256"].items():
        assert sha256((ROOT / path).read_bytes()).hexdigest() == digest
    atlas, bodies, frames = physical.load_frames()
    assert {glyph for body in bodies.values() for glyph in body} == set(range(MOD))
    heads, tails = original_words()
    oracle_check(heads, tails, oracle)
    checks = Counter(physical_eye_trigrams=sum(map(len, frames.values())), atlas_cores=len(atlas))
    ready = prepare(atlas, bodies, heads, tails, frames, saved["eyes"], checks)
    actual, hits, qualified = menu(ready, tails)
    assert all(value == saved["eyes"][name] for name, value in actual.items())
    assert list(map(list, hits)) == saved["eyes"]["exact_hits"]
    assert list(map(list, qualified)) == [x[:5] for x in saved["eyes"]["hits"]]
    draws = list(null_words(tails))
    assessed = [menu(ready, draw)[0] for draw in draws]
    assert assessed == saved["nulls"]
    checks["eye_null_assignments"] = len(draws) * 576
    assert saved["tail_numerator"] == 1 + sum(x["score"] >= actual["score"] for x in assessed)
    check_plants(atlas, heads, tails, bank, draws, checks)
    result = {"checks": dict(checks), "wall_seconds": perf_counter() - started, "status": "pass"}
    (OUT / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
