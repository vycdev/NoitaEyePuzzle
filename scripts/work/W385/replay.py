"""Rebuild the placements from CSV and check every induced pair directly."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W385"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FORKS = ((24, ("E1", "W1", "E2")), (20, ("E4", "W4", "E5")))


def load(name):
    return json.loads((OUT / name).read_bytes())


def sources():
    note = (ROOT / "notes/gather/GATHER_2253.md").read_text(encoding="utf-8")
    row = next(line for line in note.splitlines() if line.startswith("| F2253-24 |"))
    quotes = [part for part in row.split('"') if part.startswith("I'll take old Bruin's eye")]
    texts = tuple("".join(c for c in quote.upper() if "A" <= c <= "Z") for quote in quotes)
    fork = sum(1 for _ in prefix_pairs(texts))
    assert len(texts) == 2 and fork == 19
    return quotes, texts, fork


def prefix_pairs(lines):
    for chars in zip(*lines):
        if len(set(chars)) > 1:
            break
        yield chars


def physical_csv():
    document = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    lookup = {("east" if p[0] == "E" else "west") + p[1:]: p for p in PANELS}
    by_panel = dict.fromkeys(PANELS)
    ranks = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            name, index = row["message"], int(row["index"])
            panel = lookup[name]
            assert index == len(ranks[panel])
            data = document[name]
            assert data["engine_id"] == PANELS.index(panel)
            saved = data["trigrams"][index]
            r = 2 * int(row["row_pair"])
            # Global order alternates up/down. Derive the local column from the
            # prior CSV row in this physical pair rather than using JSON coordinates.
            records = ranks[panel]
            local = 1 + records[-1][1] if records and records[-1][0] == r else 0
            c = 3 * (local // 2)
            if local % 2 == 0:
                sites = ((r, c), (r, c + 1), (r + 1, c))
                assert row["type"] == "up"
            else:
                sites = ((r + 1, c + 2), (r + 1, c + 1), (r, c + 2))
                assert row["type"] == "down"
            digits = "".join(str(data["rows"][y][x]) for y, x in sites)
            assert [list(pos) for pos in sites] == saved["coordinates"]
            assert row["digits_base5"] == digits and digits == "".join(map(str, saved["digits"]))
            value = int(row["value"])
            assert value == int(digits, 5) == data["values"][index]
            ranks[panel].append((r, local, value))
    for name, panel in lookup.items():
        assert len(ranks[panel]) == len(document[name]["values"])
        by_panel[panel] = [cell[2] for cell in ranks[panel][1:]]
        assert by_panel[panel][0] == 66
    return by_panel


def known_sites(bodies=None, crossed=False):
    sites = set()
    for fork, panels in FORKS:
        for left, right in combinations(panels, 2):
            if bodies:
                assert sum(1 for _ in prefix_pairs((bodies[left], bodies[right]))) == fork
            for h in (0, 1, fork):
                for c in (0, 1, fork):
                    if crossed or h == c:
                        sites.add(((left, h), (right, c)))
                        sites.add(((right, h), (left, c)))
    return sites


def relative_history(values):
    # Equal previous-occurrence distances encode the entire equality relation.
    last = {}
    distances = []
    for i, value in enumerate(values):
        distances.append(i - last[value] if value in last else 0)
        last[value] = i
    return tuple(distances)


def null_replay(bodies, sites, sources, stem, saved):
    rng = Random(3852253)
    target = Counter()
    for (p, i), (q, j) in sites:
        h = bodies[p][i:i + len(sources[0])]
        c = bodies[q][j:j + len(sources[1])]
        target[relative_history(h + c)] += 1
    scores = []
    forms = []
    for _ in range(999):
        shuffled = []
        for text in sources:
            tail = list(text[stem:])
            rng.shuffle(tail)
            shuffled.append(text[:stem] + "".join(tail))
        forms.append(tuple(shuffled))
        scores.append(target[relative_history("".join(shuffled))])
    exact = target[relative_history("".join(sources))]
    assert scores == saved["scores"] and saved["p"] == (1 + sum(x >= exact for x in scores)) / 1000
    assert (len(set(forms)), forms.count(tuple(sources))) == (saved["distinct_source_pairs"], saved["identity_draws"])
    return exact, len(scores)


def trace_rows(bodies, result, texts, stem, menu):
    audited = []
    seen = set()
    for row in result["rows"]:
        site = tuple(tuple(leg) for leg in row["site"])
        assert site not in seen and site in menu
        seen.add(site)
        cells = [tuple((a, bodies[p][start + i], [p, start + i]) for i, a in enumerate(text))
                 for (p, start), text in zip(site, texts)]
        n = len(cells[0])
        pair_codes = bytearray()
        bins = [[0] * 4 for _ in range(3)]
        for (i, (a, g, _)), (j, (b, h, _)) in combinations(enumerate(cells[0] + cells[1]), 2):
            code = 2 * (a == b) + (g == h)
            category = 0 if j < n else (2 if i >= n else 1)
            bins[category][code] += 1
            pair_codes.append(code)
        conflicts = sum(counts[1] + counts[2] for counts in bins)
        assert row["exact"] == (conflicts == 0)

        agenda = [cells[0][:stem], cells[1][:stem], cells[0][stem:], cells[1][stem:]]
        earlier = []
        error = None
        labels = ("hunting_stem", "cultivating_stem", "hunting_suffix", "cultivating_suffix")
        stage = "complete"
        for label, group in zip(labels, agenda):
            for a, g, pos in group:
                same_a = next((p for b, h, p in earlier if a == b and g != h), None)
                same_g = next((p for b, h, p in earlier if g == h and a != b), None)
                if same_a is not None or same_g is not None:
                    error = [same_a or same_g, pos, "letter" if same_a else "glyph"]
                    stage = label
                    break
                earlier.append((a, g, pos))
            if error:
                break
        assert (stage, error) == (row["stage"], row["conflict"])
        training = {a: g for a, g, _ in cells[0][:stem]}
        forecasts = None if stage == "hunting_stem" else [
            [[p, a, training[a], g] for a, g, p in group if a in training] for group in agenda[2:]
        ]
        assert forecasts == row["predictions"]
        qualifies = conflicts == 0 and min(map(len, forecasts)) >= 8
        assert qualifies == row["qualified"]
        if row["exact"]:
            assert all(row["chart"][a] == g for a, g, _ in earlier)
            assert len(set(row["chart"].values())) == len(row["chart"])
        audited.append({"site": site, "pair_counts": bins, "pair_code_sha256": sha256(pair_codes).hexdigest(),
                        "conflict": error})
    assert seen == menu and result["settings"] == len(menu)
    return audited


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "eyes", "crossed"))
    stage = parser.parse_args().stage
    start = perf_counter()
    primary = load(f"primary_{stage}.json")
    quotes, texts, stem = sources()
    assert primary["quotes"] == quotes and primary["source"] == list(texts)
    assert primary["stem"] == texts[0][:stem]
    branches = []
    if stage == "plants":
        for packet in primary["packets"]:
            for arm in packet["arms"]:
                bodies = arm["bodies"]
                for (p, i), text in zip(arm["site"], arm["planted_text"]):
                    assert bodies[p][i:i + len(text)] == [packet["key"][a] for a in text]
                rows = trace_rows(bodies, arm["result"], arm["scored_text"], stem, known_sites())
                count = null_replay(bodies, known_sites(), texts, stem, arm["result"]["null"])[1] if "null" in arm["result"] else 0
                branches.append({"arm": arm["kind"], "rows": rows, "null_draws": count})
    else:
        bodies = physical_csv()
        menu = known_sites(bodies, crossed=stage == "crossed")
        rows = trace_rows(bodies, primary["result"], texts, stem, menu)
        score, count = null_replay(bodies, menu, texts, stem, primary["null"])
        assert score == primary["result"]["score"]
        branches.append({"arm": stage, "rows": rows, "null_draws": count})
        if stage == "crossed":
            prior = load("primary_plants.json")
            original_arms = [arm for packet in prior["packets"] for arm in packet["arms"]]
            for arm, summary in zip(original_arms, primary["controls"]):
                assert (arm["kind"], arm["site"]) == (summary["arm"], summary["planted_site"])
                h, c = arm["scored_text"]
                target = relative_history(h + c)
                body = arm["bodies"]
                legal = {((p, i), (q, j)) for (p, i), (q, j) in menu
                         if relative_history(body[p][i:i + len(h)] + body[q][j:j + len(c)]) == target}
                certified = {tuple(tuple(leg) for leg in site) for site in summary["exact_sites"]}
                assert legal == certified and len(legal) == summary["score"]
                if "null" in summary:
                    exact, _ = null_replay(body, menu, texts, stem, summary["null"])
                    assert exact == summary["score"]
    total = sum(sum(sum(map(sum, row["pair_counts"])) for row in arm["rows"]) for arm in branches)
    receipt = {"physical_cells": 1036 if stage != "plants" else 0,
               "pair_comparisons": total, "pair_count_order": ["both_unequal", "glyph_only", "text_only", "both_equal"],
               "pair_count_groups": ["within_hunting", "between_branches", "within_cultivating"],
               "arms": branches, "seconds": perf_counter() - start}
    (OUT / f"replay_{stage}.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(stage, total, receipt["seconds"])


if __name__ == "__main__":
    main()
