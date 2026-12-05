#!/usr/bin/env python3
"""Rebuild physical glyphs and independently enumerate cut masks and chart incidences."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import time


ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated/work_W386"
RESULTS = ROOT / "results/work/W386"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
TITLE = "A CUNNING CONTRAPTION".split()
HINT = "THE SECRET LIES IN MUSIC".split()


def physical():
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    bodies, boundaries, rows = [], [], []
    for name in NAMES:
        message = messages[name]
        site_map = {(site["row"], site["col"]): site["orientation"] for site in message["glyphs"]}
        from_rows = {(r, c): value for r, line in enumerate(message["rows"])
                     for c, value in enumerate(line)}
        assert site_map == from_rows
        assert "5".join("".join(map(str, row)) for row in message["rows"]) + "5" == message["rendered_stream"]
        consumed = []
        values = []
        starts = []
        for pair in range(len(message["rows"]) // 2):
            top = 2 * pair
            lower = top + 1
            if pair:
                starts.append(len(values) - 1)
            for col in range(max(len(message["rows"][top]), len(message["rows"][lower]))):
                if col % 3 == 1:
                    continue
                is_up = col % 3 == 0
                if is_up:
                    anchors = ((top, col), (top, col + 1), (lower, col))
                else:
                    anchors = ((lower, col), (lower, col - 1), (top, col))
                if not any(anchor in site_map for anchor in anchors):
                    continue
                digits = "".join(str(site_map[anchor]) for anchor in anchors)
                trigram = message["trigrams"][len(values)]
                direction = "up" if is_up else "down"
                value = int(digits, 5)
                assert (trigram["type"], trigram["row_pair"], trigram["index"]) == (
                    direction, pair, len(values))
                assert tuple(map(tuple, trigram["coordinates"])) == anchors
                assert value == trigram["value"] and tuple(map(int, digits)) == tuple(trigram["digits"])
                rows.append(dict(message=name, index=str(len(values)), row_pair=str(pair),
                                 type=direction, digits_base5=digits, value=str(value)))
                values.append(value)
                consumed.extend(anchors)
        assert len(consumed) == len(site_map) and set(consumed) == set(site_map)
        assert values == message["values"]
        assert values[1] == 66
        bodies.append(values[1:])
        boundaries.append(starts)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        assert list(csv.DictReader(handle)) == rows
    return bodies, boundaries


def masks(values):
    indices = defaultdict(int)
    for i, value in enumerate(values):
        indices[value] |= 1 << i
    return frozenset(indices.values())


def segment_word(word):
    for flags in range(1 << (len(word) - 1)):
        ends = [0] + [i + 1 for i in range(len(word) - 1) if flags & (1 << i)] + [len(word)]
        if all(right - left <= 3 for left, right in zip(ends, ends[1:])):
            yield tuple(word[left:right] for left, right in zip(ends, ends[1:]))


def domain(words, accepted):
    groups = defaultdict(list)
    if not accepted:
        return groups
    for chunked in product(*(tuple(segment_word(word)) for word in words)):
        cut = tuple(u for word in chunked for u in word)
        signature = masks(cut)
        if signature in accepted:
            groups[signature].append(cut)
    return groups


def read_titles(case, sealed):
    bodies, words = case["bodies"], case["title"]
    shortest = sum(-(-len(word) // 3) for word in words)
    longest = len("".join(words))
    signatures = {(p, i): [masks(body[i:i + k]) for k in range(shortest, longest + 1)
                            if len(body) >= i + k]
                  for p, body in enumerate(bodies) for i in (0, 1)}
    by_shape = domain(words, {key for spans in signatures.values() for key in spans})
    checked = 0
    for row in sealed["rows"]:
        panel, start = row["panel"], row["start"]
        glyphs = bodies[panel][start:]
        cuts = sorted(cut for signature in signatures[panel, start]
                      for cut in by_shape.get(signature, ())
                      if row["model"] != "letter" or len(cut) == longest)
        assert [tuple(cut) for cut in row["cuts"]] == cuts
        per_glyph = defaultdict(set)
        min_width = min(map(len, cuts), default=0)
        safe_glyphs = set(glyphs[:min_width])
        for cut in cuts:
            for glyph, unit in zip(glyphs, cut):
                if glyph in safe_glyphs:
                    per_glyph[glyph].add(unit)
        force = sorted((next(iter(units)), glyph) for glyph, units in per_glyph.items()
                       if len(units) == 1)
        assert [tuple(pair) for pair in row["forced"]] == force
        checked += len(cuts)
    return checked


def hint_inventory(words):
    return {word[a:b] for word in words for a in range(len(word))
            for b in range(a + 1, min(a + 3, len(word)) + 1)}


def word_locations(words, cut):
    endpoints = []
    total = 0
    for word in words:
        total += len(word)
        endpoints.append(total)
    locations = []
    offset = 0
    for unit in cut:
        word = sum(end <= offset for end in endpoints)
        offset += len(unit)
        assert offset <= endpoints[word]
        locations.append(word)
    return locations


class TitleSupport:
    """Index each title chart by bindings it makes and by units it consumes."""

    def __init__(self, glyphs, cuts):
        self.glyphs = set(glyphs)
        self.available = (1 << len(cuts)) - 1
        self.bindings = defaultdict(int)
        self.occupied = defaultdict(int)
        for i, cut in enumerate(cuts):
            slot = 1 << i
            for glyph, unit in set(zip(glyphs, cut)):
                self.bindings[glyph, unit] |= slot
                self.occupied[unit] |= slot

    def matching(self, glyphs, cut):
        available = self.available
        for glyph, unit in set(zip(glyphs, cut)):
            if glyph in self.glyphs:
                available &= self.bindings[glyph, unit]
            else:
                available &= ~self.occupied[unit]
            if not available:
                break
        return available


def hint_index(case, full):
    bodies, words = case["bodies"], case["hint"]
    low, high = sum((len(w) + 2) // 3 for w in words), len("".join(words))
    bottom = sum((len(w) + 2) // 3 for w in case["title"])
    top = 1 + len("".join(case["title"]))
    receivers = defaultdict(list)
    for p, body in enumerate(bodies):
        for offset in range(2):
            for n in range(low, high + 1):
                receivers[tuple(body[offset:offset + n])].append((p, offset))
    views = {}
    for p, body in enumerate(bodies):
        allowed = set(range(bottom, top + 1))
        allowed.update(s for s in case["row_starts"][p] if bottom <= s < 32)
        for s in allowed:
            for n in range(low, high + 1):
                cipher = tuple(body[s:s + n])
                if len(cipher) != n:
                    continue
                matches = [(r, x) for r, x in receivers.get(cipher, ()) if r != p]
                if not full and not matches:
                    continue
                views.setdefault((p, s), []).append((cipher, matches))
    possibilities = domain(words, {masks(view) for spans in views.values() for view, _ in spans})
    return {key: [(cipher, matches, possibilities.get(masks(cipher), []))
                  for cipher, matches in value] for key, value in views.items()}


def exact_score(case, sealed, expected):
    full = case["id"] == "eye"
    views = hint_index(case, full)
    by_model = {}
    locations = []
    checked = 0
    for model in ("letter", "bounded"):
        totals = Counter()
        shared_units = hint_inventory(case["hint"])
        for row in (r for r in sealed["rows"] if r["model"] == model and r["cuts"]):
            p, s = row["panel"], row["start"]
            body = case["bodies"][p]
            totals["title_placements"] += 1
            totals["title_cuts"] += len(row["cuts"])
            forced = dict(row["forced"])
            totals["title_forced_shared_max"] = max(totals["title_forced_shared_max"],
                                                    len(forced.keys() & shared_units))
            hits = defaultdict(Counter)
            by_width = defaultdict(list)
            for cut in row["cuts"]:
                by_width[len(cut)].append(cut)
            for width, title_cuts in by_width.items():
                title_cipher = body[s:s + width]
                support = TitleSupport(title_cipher, title_cuts)
                end = s + width
                starts = [("immediate", end)]
                next_row = [mark for mark in case["row_starts"][p] if end <= mark < 32]
                if next_row:
                    starts.append(("row", min(next_row)))
                for track, offset in starts:
                    for hint_cipher, receivers, cuts in views.get((p, offset), ()):
                        for hc in cuts:
                            if model == "letter" and any(len(unit) != 1 for unit in hc):
                                continue
                            valid = support.matching(hint_cipher, hc)
                            if not valid:
                                continue
                            first = (valid & -valid).bit_length() - 1
                            assert masks(title_cuts[first] + list(hc)) == masks(
                                title_cipher + list(hint_cipher))
                            count = bin(valid).count("1")
                            checked += count
                            forecasts = [i for i, unit in enumerate(hc) if forced.get(unit) == hint_cipher[i]]
                            hosts = word_locations(case["hint"], hc)
                            repeats = len({hc[i] for i in forecasts}) < len(
                                {(hc[i], hosts[i]) for i in forecasts})
                            stats = hits[width, track, offset]
                            stats["local"] += count
                            stats["transfer"] += count * len(receivers)
                            stats["qualified"] += count * len(receivers) * (
                                repeats and len(forecasts) >= 4)
                            totals["local_peak"] = max(totals["local_peak"], len(forecasts))
                            if receivers:
                                totals["transfer_peak"] = max(totals["transfer_peak"], len(forecasts))
                                totals["score"] = max(totals["score"], len(forecasts) * repeats)
            for outcome in hits.values():
                for key in ("local", "transfer", "qualified"):
                    totals[key] += outcome[key]
                totals["local_rows"] += outcome["local"] > 0
                totals["transfer_rows"] += outcome["transfer"] > 0
            if hits and full:
                locations.append((p, s, model, sorted((*coords, v["local"], v["transfer"], v["qualified"])
                                                      for coords, v in hits.items())))
        by_model[model] = totals
    for model, totals in by_model.items():
        assert {k: totals[k] for k in expected["totals"][model]} == expected["totals"][model], (
            case["id"], model, totals, expected["totals"][model])
    assert max(x["score"] for x in by_model.values()) == expected["score"]
    assert sorted(locations) == sorted(
        (row["panel"], row["start"], row["model"], sorted(map(tuple, row["counts"])))
        for row in expected.get("locations", ()))
    return checked


def verify_selected(case, recorded, seal):
    for kind, row in recorded.get("best", {}).items():
        model = kind.split("_")[0]
        p, start = row["panel"], row["title_start"]
        tc, hc = row["title_cut"], row["hint_cut"]
        offset = row["hint_start"]
        for words, cut in ((case["title"], tc), (case["hint"], hc)):
            assert "".join(cut) == "".join(words)
            word_locations(words, cut)
            assert max(map(len, cut)) <= (1 if model == "letter" else 3)
        assert tc in next(x["cuts"] for x in seal if
                          (x["panel"], x["start"], x["model"]) == (p, start, model))
        chart = dict(row["chart"])
        assert set(chart) == set(tc + hc) and len(chart) == len(set(chart.values()))
        assert ((row["track"] == "immediate" and offset == start + len(tc)) or
                (row["track"] == "row" and offset == min(s for s in case["row_starts"][p]
                                                         if start + len(tc) <= s < 32)))
        glyphs = [chart[unit] for unit in hc]
        assert [chart[unit] for unit in tc] == case["bodies"][p][start:start + len(tc)]
        assert glyphs == case["bodies"][p][offset:offset + len(hc)]
        if row["receiver"] is not None:
            r, s = row["receiver"]
            assert p != r and s in (0, 1) and glyphs == case["bodies"][r][s:s + len(hc)]
        sealed = next(x["forced"] for x in seal if
                      (x["panel"], x["start"], x["model"]) == (p, start, model))
        assert row["forced"] == sealed
        forecasts = [(i, u, g) for i, (u, g) in enumerate(zip(hc, glyphs)) if [u, g] in sealed]
        assert [i for i, _, _ in forecasts] == row["forecast_cells"]
        hosts = word_locations(case["hint"], hc)
        assert row["distinct"] == len({u for _, u, _ in forecasts})
        assert row["word_reuse"] == (row["distinct"] < len({(u, hosts[i]) for i, u, _ in forecasts}))


def verify_plant(case, sealed):
    truth = case["truth"]
    bodies = case["bodies"]
    p, s, q, j = (truth[k] for k in ("panel", "start", "target", "target_start"))
    tc, hc = truth["title"], truth["hint"]
    model = "letter" if case["id"].startswith("letter:") else "bounded"
    row = next(row for row in sealed["rows"] if
               (row["panel"], row["start"], row["model"]) == (p, s, model))
    assert list(tc) in row["cuts"]
    prefix = bodies[p][s:s + len(tc)]
    local = bodies[p][truth["local"]:truth["local"] + len(hc)]
    target = bodies[q][j:j + len(hc)]
    chart = {u: g for u, g in zip(tc + hc, prefix + local)}
    assert chart == truth["chart"] and len(set(chart.values())) == len(chart)
    differences = sum(a != b for a, b in zip(local, target))
    forwards = any(hc[a] == hc[b] and target[a] != target[b]
                   for a in range(len(hc)) for b in range(a))
    reverse = any(hc[a] != hc[b] and target[a] == target[b]
                  for a in range(len(hc)) for b in range(a))
    status = truth["kind"]
    assert differences == (status != "positive")
    assert forwards == (status == "split")
    assert reverse == (status == "merge")
    assert (masks(tc + hc + hc) == masks(prefix + local + target)) == (status == "positive")
    forecasts = [i for i, (u, g) in enumerate(zip(hc, local)) if [u, g] in row["forced"]]
    words = word_locations(case["hint"], hc)
    reuse = len({hc[i] for i in forecasts}) < len({(hc[i], words[i]) for i in forecasts})
    return dict(id=case["id"], status=status, forecasts=len(forecasts), cross_word=reuse,
                qualified=status == "positive" and len(forecasts) >= 4 and reuse)


def emitted_cases(stage):
    if stage == "plants":
        from screen import qualify_plants
        yield from qualify_plants()
        return
    bodies, row_starts = physical()
    rng = random.Random(386399)
    for index in range(-1, 399):
        all_words = []
        for phrase in (TITLE, HINT):
            words = []
            for word in phrase:
                perm = list(word)
                if index >= 0:
                    for i in reversed(range(1, len(perm))):
                        j = rng.randrange(i + 1)
                        perm[j], perm[i] = perm[i], perm[j]
                words.append("".join(perm))
            all_words.append(words)
        yield dict(id="eye" if index == -1 else f"shuffle:{index}", title=all_words[0],
                   hint=all_words[1], bodies=bodies, row_starts=row_starts)


def run(stage):
    started = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    begin = time.process_time()
    primary = json.loads((RESULTS / f"{stage}.json").read_text())
    seal = GEN / f"{stage}_title_seal.jsonl.gz"
    assert hashlib.sha256(seal.read_bytes()).hexdigest() == primary["sha256"]
    totals = Counter()
    plants = []
    with gzip.open(seal, "rt", encoding="utf-8") as handle:
        for case, row, line in zip(emitted_cases(stage), primary["rows"], handle):
            if time.process_time() - begin > 1200:
                raise TimeoutError("independent implementation CPU cap")
            sealed = json.loads(line)
            assert case["id"] == row["id"] == sealed["id"]
            totals["cases"] += 1
            totals["title_cuts"] += read_titles(case, sealed)
            totals["compatible_local_cut_pairs"] += exact_score(case, sealed, row)
            verify_selected(case, row, sealed["rows"])
            totals["selected_bindings"] += sum(len(v["chart"]) for v in row.get("best", {}).values())
            if stage == "plants":
                plants.append(verify_plant(case, sealed))
    assert totals["cases"] == primary["cases"]
    result = dict(started=started, finished=subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip(),
        cpu=time.process_time() - begin, seal_sha256=primary["sha256"], totals=totals, plants=plants)
    (RESULTS / f"{stage}_replay.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def tiny():
    from join import SharedChartJoin
    from screen import utc, write

    started = utc()
    glyphs = tuple(product(range(3), repeat=3))
    units = tuple(product("ABCD", repeat=3))
    totals = Counter()
    for tc in glyphs:
        title_cuts = [cut for cut in units if masks(cut) == masks(tc)]
        support = TitleSupport(tc, title_cuts)
        join = SharedChartJoin(tc, title_cuts, set("ABCD"))
        for hc in glyphs:
            for cut in units:
                if masks(cut) != masks(hc):
                    continue
                incidence = masks(tc + hc)
                compatible = [(j, title) for j, title in enumerate(title_cuts)
                              if masks(title + cut) == incidence]
                expected = sum(1 << j for j, _ in compatible)
                assert support.matching(hc, cut) == expected
                count, first = join.match(dict(zip(hc, cut)))
                assert count == len(compatible)
                assert first == min((title for _, title in compatible), default=None)
                totals["comparisons"] += len(title_cuts)
                totals["accepted"] += count
                totals["queries"] += 1
    write(RESULTS / "join_audit.json", dict(started=started, finished=utc(), **totals))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "main", "tiny"))
    stage = parser.parse_args().stage
    if stage == "tiny":
        tiny()
    else:
        run(stage)
