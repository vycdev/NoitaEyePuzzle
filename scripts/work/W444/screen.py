"""Frozen W444 chart screen. Run source, controls, then eye."""

import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import random
import re
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W444"
BULK = ROOT / "generated/work_W444/scratch"
SOURCE = "The definition of death is the disjunction of the composite"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")


@dataclass(frozen=True)
class Quote:
    tokens: tuple
    cut: int
    forecasts: tuple

    @property
    def opportunities(self):
        return len(self.tokens), self.cut, len(self.forecasts), len(set(self.tokens[i] for i in self.forecasts))

    @property
    def eligible(self):
        return self.opportunities[2] >= 6 and self.opportunities[3] >= 3


def normalize(text):
    return re.sub("[^A-Z]", "", text.upper())


def terms():
    words = SOURCE.split()
    split = words.index("disjunction")
    return words[:split], words[split:]


def quote_for(left, right, width):
    first = normalize(" ".join(left))
    letters = first + normalize(" ".join(right))
    units = [letters[i:i + width] for i in range(0, len(letters), width)]
    tokens = tuple((unit, int(i > 0 and unit == units[i - 1])) for i, unit in enumerate(units))
    # In a generic terminal-only split count a complete terminal singleton too.
    cut = len(units) if len(first) == len(letters) else len(first) // width
    trained = set(tokens[:cut])
    forecasts = tuple(i for i in range(cut, len(tokens)) if tokens[i] in trained)
    return Quote(tokens, cut, forecasts)


def dump(path, payload):
    path.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")


def get_arms():
    left, right = terms()
    return {width: quote_for(left, right, width) for width in (1, 2)}


def source_stage():
    gather = (ROOT / "notes/gather/GATHER_2204.md").read_text(encoding="utf-8")
    line, = [line for line in gather.splitlines() if line.startswith("| F2204-40 |")]
    assert f"“{SOURCE}”" in line
    archive = json.loads((ROOT / "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json").read_text())
    archived = {entry["id"]: entry for entry in archive["cribs"] if entry["id"] in {"SOC013", "SOC014"}}
    assert set(archived) == {"SOC013", "SOC014"}
    for key, prefix in (("SOC013", SOURCE[:19]), ("SOC014", SOURCE[:19].upper())):
        entry = archived[key]
        assert (entry["text"], entry["length_codepoints"]) == (prefix, len(prefix))
        assert entry["UTF8_sha256"] == sha256(prefix.encode()).hexdigest()
    arms = get_arms()
    assert " ".join(sum(terms(), [])) == SOURCE
    assert quote_for(["ABA"], ["ABZ"], 1).tokens[-3:] == (("A", 1), ("B", 0), ("Z", 0))
    probe = quote_for(["AB"], ["ABA"], 2)
    assert probe.tokens == (("AB", 0), ("AB", 1), ("A", 0)) and probe.cut == 1
    assert quote_for(["A"], ["BA"], 2).cut == 0
    assert quote_for(["ABA"], [], 2).cut == 2
    result = {
        "source": SOURCE,
        "archived_prefixes": {key: entry["text"] for key, entry in archived.items()},
        "normalized": normalize(SOURCE),
        "normalized_cut": len(normalize(" ".join(terms()[0]))),
        "arms": {width: {"tokens": quote.tokens, "cut": quote.cut, "forecasts": quote.forecasts,
                         "forecast_types": sorted({quote.tokens[i] for i in quote.forecasts}),
                         "opportunities": quote.opportunities, "eligible": quote.eligible}
                 for width, quote in arms.items()},
    }
    dump(RESULTS / "source.json", result)
    print({width: q.opportunities for width, q in arms.items()})


def extend(tokens, tape, forward=None):
    """Return the injective chart or a reproducible first violation."""
    chart = dict(forward or {})
    inverse = {glyph: token for token, glyph in chart.items()}
    for offset, (token, glyph) in enumerate(zip(tokens, tape)):
        if token in chart and chart[token] != glyph:
            return None, ("split", offset, token, glyph, chart[token])
        if glyph in inverse and inverse[glyph] != token:
            return None, ("merge", offset, token, glyph, inverse[glyph])
        chart[token] = glyph
        inverse[glyph] = token
    assert len(tokens) == len(tape)
    return chart, None


def placements(tapes, starts, length):
    return [(panel, mode, start) for panel in NAMES for mode, start in enumerate(starts[panel])
            if start + length <= len(tapes[panel])]


def train(quote, tapes, sites):
    rows = []
    for panel, mode, start in sites:
        chart, conflict = extend(quote.tokens[:quote.cut], tapes[panel][start:start + quote.cut])
        serialized = [[*token, glyph] for token, glyph in sorted(chart.items())] if chart is not None else None
        forecast = [[i, *quote.tokens[i], chart[quote.tokens[i]]] for i in quote.forecasts] if chart is not None else []
        rows.append({"site": [panel, mode, start], "chart": serialized, "forecasts": forecast, "conflict": conflict})
    return rows


def evaluate(quote, tapes, sites, training, detail=False):
    transfers = []
    rows = []
    max_score = 0
    fits = 0
    layout_count = 0
    for trained in training:
        panel_a, mode_a, start_a = trained["site"]
        first = tapes[panel_a][start_a:start_a + len(quote.tokens)]
        layout_count += sum(panel_a != site[0] for site in sites)
        if trained["chart"] is None:
            rows.append({"site": trained["site"], "first_fit": False, "conflict": trained["conflict"]})
            continue
        chart = {(unit, tag): glyph for unit, tag, glyph in trained["chart"]}
        complete, conflict = extend(quote.tokens, first)
        if complete is None:
            rows.append({"site": trained["site"], "first_fit": False, "conflict": conflict})
            continue
        fits += 1
        rows.append({"site": trained["site"], "first_fit": True, "conflict": None})
        assert all(complete[token] == glyph for token, glyph in chart.items())
        for panel_b, mode_b, start_b in sites:
            if panel_a == panel_b:
                continue
            second = tapes[panel_b][start_b + quote.cut:start_b + len(quote.tokens)]
            score = sum(second[i - quote.cut] == glyph for i, _, _, glyph in trained["forecasts"])
            max_score = max(max_score, score)
            second_chart, second_conflict = extend(quote.tokens[quote.cut:], second, chart)
            if second_chart is not None:
                assert score == len(quote.forecasts)
                assert [complete[token] for token in quote.tokens] == first
                assert [second_chart[token] for token in quote.tokens[quote.cut:]] == second
                shared, _ = extend(quote.tokens[quote.cut:], second, complete)
                transfers.append({"roles": [panel_a, mode_a, panel_b, mode_b], "score": score,
                                  "common_completion": shared is not None})
            if detail:
                rows.append({"site_a": trained["site"], "site_b": [panel_b, mode_b, start_b],
                             "score": score, "second_conflict": second_conflict})
    return {"placements": len(sites), "layouts": layout_count,
            "training_fits": sum(row["chart"] is not None for row in training), "first_fits": fits,
            "max_score": max_score, "transfers": transfers, **({"rows": rows} if detail else {})}


def screen(quote, tapes, starts, detail=False):
    sites = placements(tapes, starts, len(quote.tokens))
    return evaluate(quote, tapes, sites, train(quote, tapes, sites), detail)


def make_tape(rng, plant=None, start=None):
    forced = {0: 66}
    if plant is not None:
        forced.update({start + i: glyph for i, glyph in enumerate(plant)})
    tape = []
    for i in range(112):
        blocked = {tape[-1] if tape else None, forced.get(i + 1)}
        glyph = forced[i] if i in forced else rng.choice([glyph for glyph in range(83) if glyph not in blocked])
        assert glyph not in blocked
        tape.append(glyph)
    return tape


def random_chart(rng, quote):
    types = sorted(set(quote.tokens))
    chart = dict(zip(types, rng.sample(range(83), len(types))))
    if chart[quote.tokens[0]] == 66:
        spare = rng.choice([glyph for glyph in range(83) if glyph not in chart.values()])
        chart[quote.tokens[0]] = spare
    return chart


def control_stage():
    started = perf_counter()
    controls = []
    starts = {name: (1, 24) for name in NAMES}
    modes = list(product(range(2), repeat=2))
    for width, quote in get_arms().items():
        if not quote.eligible:
            continue
        rng = random.Random(44401 + width)
        for i in range(24):
            mode_a, mode_b = modes[i % len(modes)]
            panel_a, panel_b = rng.sample(NAMES, 2)
            role = [panel_a, mode_a, panel_b, mode_b]
            chart = random_chart(rng, quote)
            wire = [chart[token] for token in quote.tokens]
            tapes = {name: make_tape(rng, wire, starts[name][mode_a if name == panel_a else mode_b])
                     if name in (panel_a, panel_b) else make_tape(rng) for name in NAMES}
            wrong = tapes.copy()
            start_b = starts[panel_b][mode_b]
            changed = list(wire)
            if i % 2 == 0:
                while all(changed[k] == wire[k] for k in quote.forecasts):
                    other_chart = random_chart(rng, quote)
                    changed = [other_chart[token] for token in quote.tokens]
                wrong_kind = "independent_chart"
            else:
                offset = rng.choice(quote.forecasts)
                neighbors = tapes[panel_b][start_b + offset - 1:start_b + offset + 2]
                changed[offset] = rng.choice([glyph for glyph in range(83)
                                             if glyph not in wire and glyph not in neighbors])
                wrong_kind = "changed_forecast"
            wrong[panel_b] = tapes[panel_b].copy()
            wrong[panel_b][start_b:start_b + len(changed)] = changed
            # Independent renaming can affect either junction, so repair only filler at those junctions.
            for k in [start_b - 1, start_b + len(changed)]:
                labels = wrong[panel_b]
                neighbors = labels[max(0, k - 1):k] + labels[k + 1:k + 2]
                if labels[k] in neighbors:
                    assert k != 0
                    labels[k] = rng.choice([glyph for glyph in range(83) if glyph not in neighbors])
            assert all(a != b for a, b in zip(wrong[panel_b], wrong[panel_b][1:]))
            pass_run = screen(quote, tapes, starts)
            wrong_run = screen(quote, wrong, starts)
            controls.append({"arm": width, "index": i, "role": role, "wrong_kind": wrong_kind,
                             "positive": pass_run, "wrong": wrong_run, "tapes": tapes, "wrong_tapes": wrong})
    dump(BULK / "controls.json", controls)
    compact = [{key: value for key, value in row.items() if key not in ("tapes", "wrong_tapes")} for row in controls]
    dump(RESULTS / "controls.json", {"packets": compact, "seconds": perf_counter() - started})
    positives = sum(any(hit["roles"] == row["role"] for hit in row["positive"]["transfers"]) for row in compact)
    negatives = sum(bool(row["wrong"]["transfers"]) for row in compact)
    print(f"controls {positives}/{len(compact)} true roles, {negatives}/{len(compact)} wrong calls")


def load_csv():
    tapes = {name: [] for name in NAMES}
    starts = {name: [1] for name in NAMES}
    previous_pair = {}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            panel = row["message"]
            raw, row_pair, glyph = (int(row[key]) for key in ("index", "row_pair", "value"))
            assert len(tapes[panel]) == raw
            assert glyph == int(row["digits_base5"], 5)
            if row_pair != previous_pair.get(panel) and raw - 1 >= 24 and len(starts[panel]) == 1:
                starts[panel].append(raw - 1)
            previous_pair[panel] = row_pair
            tapes[panel].append(glyph)
    assert all(len(starts[name]) == 2 and tapes[name][1] == 66 for name in NAMES)
    return {name: raw[1:] for name, raw in tapes.items()}, starts


def placebos(eligible):
    rng = random.Random(44499)
    left, right = terms()
    draws = []
    seen = 0
    while len(draws) < 399 and seen < 100_000:
        seen += 1
        shuffled = rng.sample(left, len(left)), rng.sample(right, len(right))
        candidates = {width: quote_for(*shuffled, width) for width in eligible}
        if all(candidates[width].opportunities == quote.opportunities for width, quote in eligible.items()):
            draws.append((shuffled, candidates))
    if len(draws) != 399:
        raise RuntimeError("placebo cap, classification UNKNOWN")
    return draws, seen


def eye_stage():
    assert (RESULTS / "source.json").is_file() and (RESULTS / "controls.json").is_file()
    started = perf_counter()
    eligible = {width: quote for width, quote in get_arms().items() if quote.eligible}
    tapes, starts = load_csv()
    primary_sites = {width: placements(tapes, starts, len(quote.tokens)) for width, quote in eligible.items()}
    sealing = {width: train(quote, tapes, primary_sites[width]) for width, quote in eligible.items()}
    path = BULK / "eye_forecasts.json"
    dump(path, sealing)
    seal_hash = sha256(path.read_bytes()).hexdigest()
    sealing = json.loads(path.read_text())
    primary = {width: evaluate(quote, tapes, primary_sites[width], sealing[str(width)], detail=True)
               for width, quote in eligible.items()}
    draws, attempts = placebos(eligible)
    nulls = []
    for shuffled, candidates in draws:
        variants = [screen(quote, tapes, starts) for quote in candidates.values()]
        nulls.append({"terms": shuffled, "max_score": max((v["max_score"] for v in variants), default=0),
                      "first_fits": sum(v["first_fits"] for v in variants),
                      "transfers": sum(len(v["transfers"]) for v in variants)})
    scores = [row["max_score"] for row in nulls]
    max_score = max((row["max_score"] for row in primary.values()), default=0)
    for row in primary.values():
        for transfer in row["transfers"]:
            transfer["tail"] = (1 + sum(score >= transfer["score"] for score in scores)) / 400
    receipt = {"starts": starts, "lengths": {name: len(tape) for name, tape in tapes.items()}, "arms": primary,
               "forecast_sha256": seal_hash, "max_score": max_score,
               "max_tail": (1 + sum(score >= max_score for score in scores)) / 400,
               "placebo_attempts": attempts, "placebos": nulls, "seconds": perf_counter() - started}
    dump(RESULTS / "eye.json", receipt)
    print({width: {key: val for key, val in row.items() if key != "rows"} for width, row in primary.items()})
    print(f"Eye maximum {max_score}, inclusive tail {receipt['max_tail']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("source", "controls", "eye"))
    args = parser.parse_args()
    {"source": source_stage, "controls": control_stage, "eye": eye_stage}[args.stage]()
