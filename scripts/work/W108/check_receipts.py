"""Verify W108 seals, source disjointness and independent full planted replay."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W108"
GENERATED = ROOT / "generated/work_W108"
SCRIPTS = ROOT / "scripts/work/W108"
BOOK_DIR = ROOT / "data/reference_texts"
P = 83
CORPORA = {
    "EN": ("kalevala_english_pg5186.txt", "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
           r"^RUNE (XI|XII|XIII|XIV|XV|XVI|XVII|XVIII|XIX|XX|XXI)\.$"),
    "FI": ("kalevala_finnish_pg7000.txt", "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ",
           r"^ *(?:Yhdestoista|Kahdestoista|Kolmastoista|Neljästoista|Viidestoista|Kuudestoista|"
           r"Seitsemästoista|Kahdeksastoista|Yhdeksästoista|Kahdeskymmenes|Yhdeskolmatta) runo$"),
}
STAGES = {
    "baseline": ("affine_join", "baseline_predictions", "base"),
    "window_ladder": ("window_ladder", "ladder_predictions", "ladder"),
    "slope_ladder": ("slope_ladder", "slope_predictions", "ladder"),
    "single_bridge": ("single_bridge", "single_bridge_predictions", "single-bridge"),
    "wrong_crib": ("wrong_crib", "wrong_crib_predictions", "ladder"),
    "free_slopes": ("free_slopes", "free_slope_predictions", "ladder"),
}
FORECAST_FIELDS = {
    "predictions", "joint_predictions", "separate_predictions", "separate", "clean_predictions",
    "named_oracle", "named_ceiling",
}


def book_map(edition):
    filename, alphabet, marker = CORPORA[edition]
    with (BOOK_DIR / filename).open(encoding="utf-8", newline=None) as handle:
        contents = unicodedata.normalize("NFC", handle.read())
    starts = list(re.finditer(marker, contents, flags=re.MULTILINE))
    assert len(starts) == 11
    classes = {letter: rank % 3 for rank, letter in enumerate(alphabet)}
    by_rune = {}
    for number, (a, b) in enumerate(zip(starts, starts[1:]), 11):
        body = contents[a.end():b.start()]
        line = contents.count("\n", 0, a.end()) + 1
        rows = list(enumerate(body.splitlines(), line))
        if edition == "EN":
            title_position = next(i for i, (_, text) in enumerate(rows) if text.strip())
            rows = rows[title_position + 1:]
        by_rune[number] = [(classes[c], row) for row, text in rows for c in text.upper() if c in classes]
    return by_rune


def forecasts_match(sealed, scored):
    count = 0
    if isinstance(sealed, list):
        for i, value in enumerate(sealed):
            count += forecasts_match(value, scored[i])
    elif isinstance(sealed, dict):
        for name, value in sealed.items():
            if name in FORECAST_FIELDS:
                assert value == scored[name]
                count += 1
            elif isinstance(value, (list, dict)):
                count += forecasts_match(value, scored[name])
    return count


def make_permutation(slope, offset):
    values = [offset]
    for _ in range(1, P):
        next_value = values[-1] + slope
        values.append(next_value - P if next_value >= P else next_value)
    assert len(set(values)) == P
    return values


def check_stage(stage, configuration, books, occupied):
    runner, sealed_name, seed_arm = configuration
    receipt_bytes = (RESULTS / f"{stage}.json").read_bytes()
    data = json.loads(receipt_bytes)
    sealed = (GENERATED / f"{sealed_name}.json").read_bytes()
    assert sha256(sealed).hexdigest() == data["prediction_sha256"]
    assert sha256((SCRIPTS / f"{runner}.py").read_bytes()).hexdigest() == data["script_sha256"]
    raw_cases, sealed_cases = data["cases"], json.loads(sealed)
    assert len(raw_cases) == len(sealed_cases)
    check_count = Counter()
    for raw, sealed_case in zip(raw_cases, sealed_cases):
        assert raw["edition"] == sealed_case["edition"] and raw["case"] == sealed_case["case"]
        check_count["forecast_fields"] += forecasts_match(sealed_case, raw)
        plant = raw.get("plant", raw)
        edition, case = raw["edition"], raw["case"]
        for arm, value in plant["seeds"].items():
            material = f"W108/{seed_arm}/{edition}/{case}/{arm}".encode("ascii")
            assert value == int(sha256(material).hexdigest(), 16)
        slots = plant["chart"]
        assert sorted(slots) == list(range(P))
        assert len(set(plant["slopes"])) == 3 and all(0 < a < P for a in plant["slopes"])
        physical = {glyph: x for x, glyph in enumerate(slots)}
        perms = [make_permutation(a, b) for a, b in zip(plant["slopes"], plant["offsets"])]
        for window in plant["windows"]:
            rune, start = window["rune"], window["start"]
            used = set(range(start, start + 32))
            assert not used & occupied[edition, rune]
            occupied[edition, rune].update(used)
            source = books[edition][rune][start:start + 32]
            moves = window["actions"] if "actions" in window else window["moves"]
            assert moves == [move for move, _ in source]
            assert len(source) == 32 and window["line"] == source[0][1]
            path = window["path"]
            assert len(path) == 33
            replay = [path[0]]
            state = physical[path[0]]
            for move in moves:
                state = perms[move][state]
                replay.append(slots[state])
            assert replay == path
            check_count["transitions"] += len(moves)
            check_count["source_windows"] += 1
            check_count["adjacent_equalities"] += sum(a == b for a, b in zip(path, path[1:]))
    assert len(receipt_bytes) < 1024 ** 2
    return dict(check_count), len(receipt_bytes)


def prefix_only_witness(case, traces, side, index):
    from exact_replay import Key, bind, explicit_replay

    physical = {name: x for x, name in enumerate(case["chart"])}
    fixed_names = set(traces[1 - side].glyphs) | set(traces[side].glyphs[index + 1:])
    coords = {name: physical[name] for name in fixed_names}
    named = {value: name for name, value in coords.items()}
    permutations = [make_permutation(a, b) for a, b in zip(case["slopes"], case["offsets"])]
    state = physical[traces[side].glyphs[index + 1]]
    for action, name in reversed(tuple(zip(traces[side].actions[:index + 1], traces[side].glyphs[:index + 1]))):
        state = permutations[action].index(state)
        if not bind(named, coords, name, state):
            return False
    witness = Key(coords, dict(enumerate(case["offsets"])))
    assert all(not explicit_replay(witness, trace, case["slopes"]) for trace in traces)
    return True


def check_full_wrong_cribs():
    from exact_replay import Trace
    from window_ladder import direct_keys
    from wrong_crib import substitute

    record = json.loads((RESULTS / "wrong_crib.json").read_text())
    counts = Counter()
    sites = Counter()
    for case in record["cases"]:
        full = tuple(Trace(tuple(w["actions"]), tuple(w["path"])) for w in case["windows"])
        for row in case["trials"]:
            if not row["joint"]:
                continue
            traces = list(full)
            side = row["side"]
            traces[side] = substitute(full[side], row["index"], row["new"])
            keys = direct_keys(traces, case["slopes"])
            assert bool(keys) == row["full_extension"]
            counts["checked"] += 1
            if keys:
                counts["full_extensions"] += 1
                if not row["planted_action_tie"]:
                    counts["different_under_planted_key"] += 1
                    sites[row["index"]] += 1
                    counts["prefix_only_witnesses"] += prefix_only_witness(case, traces, side, row["index"])
    return {"counts": dict(counts), "genuine_wrong_sites": dict(sorted(sites.items()))}


def main():
    books = {edition: book_map(edition) for edition in CORPORA}
    occupied = {(edition, rune): set() for edition, book in books.items() for rune in book}
    results = {}
    sizes = {"exact_replay": (RESULTS / "exact_replay.json").stat().st_size}
    for stage, configuration in STAGES.items():
        if (RESULTS / f"{stage}.json").exists():
            results[stage], sizes[stage] = check_stage(stage, configuration, books, occupied)
    if "single_bridge" in results and "slope_ladder" in results:
        from single_bridge import prior_stages
        prior_stages()
    query = RESULTS / "query_reveal.json"
    if query.exists():
        query_bytes = query.read_bytes()
        sizes["query_reveal"] = len(query_bytes)
        record = json.loads(query_bytes)
        choices = (GENERATED / "query_choices.json").read_bytes()
        assert sha256(choices).hexdigest() == record["choice_sha256"]
        assert sha256((SCRIPTS / "query_reveal.py").read_bytes()).hexdigest() == record["script_sha256"]
        selected = json.loads(choices)
        assert len(selected) == len(record["cases"])
        for choice, case in zip(selected, record["cases"]):
            assert all(value == case[name] for name, value in choice.items())
            assert case["chosen"]["query"] == choice["selected"]
            assert sum(row["correct"] for row in case["control"]) == case["uniform_total"]
    longer = RESULTS / "free_slopes_more_training.json"
    if longer.exists():
        longer_bytes = longer.read_bytes()
        sizes["free_slopes_more_training"] = len(longer_bytes)
        record = json.loads(longer_bytes)
        sealed = (GENERATED / "free_slope_24_predictions.json").read_bytes()
        assert sha256(sealed).hexdigest() == record["prediction_sha256"]
        assert sha256((SCRIPTS / "free_slopes_more_training.py").read_bytes()).hexdigest() == record["script_sha256"]
        assert sha256((RESULTS / "free_slopes.json").read_bytes()).hexdigest() == record["input_sha256"]
        assert forecasts_match(json.loads(sealed), record["cases"]) == 2 * len(record["cases"])
    assert all(size < 1024 ** 2 for size in sizes.values()) and sum(sizes.values()) < 5 * 1024 ** 2
    aggregate = Counter()
    for result in results.values():
        aggregate.update(result)
    wrong_checks = check_full_wrong_cribs() if "wrong_crib" in results else None
    report = {"verified": results, "total": dict(aggregate), "result_sizes": sizes, "wrong_full_checks": wrong_checks,
              "missing_stages": [stage for stage in STAGES if stage not in results]}
    (RESULTS / "receipt_checks.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report["total"], sort_keys=True))


if __name__ == "__main__":
    main()
