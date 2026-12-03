"""Test common-chart forecasts with zero or one shared disclosed glyph."""

import argparse
from collections import Counter
from itertools import combinations
import signal
from time import perf_counter

from crib import audit_census, later_sources
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, encrypt, load, mixed_selectors, packet, rng_for
from run import MODELS, assess_plant, packet_id, physical_replay, seal, solve_packet
from run import timer_expired, verify_seal


PUBLIC = GENERATED / "overlap.public.json"
ANSWERS = GENERATED / "overlap.answers.json"
FORECASTS = GENERATED / "overlap.forecasts.json"
AUDIT = GENERATED / "overlap.audit.json"


def shift_menus(left, right, q):
    differences = Counter((a - b) % q for a in set(left) for b in set(right))
    return [[d for d in range(q) if differences[d] == shared] for shared in (0, 1)]


def generate():
    q = FIELD
    earlier = [load(RESULTS / f"{name}.json") for name in ("base", "phase", "inverse")]
    crib_sources = {"rows": {f"{edition}/plant": {"source": [
        {"rune": row["rune"], "index": row["index"]}
        for row in later_sources(edition, "crib", earlier[:2])
    ]} for edition in BOOKS}}
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "overlap", [*earlier, crib_sources]))
        for i in range(8):
            name = f"{edition}{i}"
            rng = rng_for("overlap", edition, i, "key")
            mixed_rng = rng_for("overlap", edition, i, "mixed")
            origins = sources[2 * i:2 * i + 2]
            actions = [item["actions"] for item in origins]
            for attempt in range(1, 129):
                chart = rng.sample(range(q), q)
                slopes = rng.sample(range(1, q), 4)
                selectors = rng.sample(range(1, q), 4)
                left_reset = rng.randrange(q)
                left = encrypt(actions[0], slopes, selectors, chart, q, left_reset)
                left_coords = [chart[glyph] for glyph in left[:PREFIX]]
                right_zero = encrypt(actions[1], slopes, selectors, chart, q, 0)
                menus = shift_menus(left_coords, [chart[glyph] for glyph in right_zero[:PREFIX]], q)
                if all(menus):
                    break
            else:
                answers[name] = {"unavailable": ["zero", "one", "mixed_zero", "mixed_one"], "sources": origins}
                continue
            answer = answers[name] = {
                "key_attempts": attempt, "chart": chart, "sources": origins,
                "arms": {}, "unavailable": [],
            }
            for mixed_attempt in range(1, 129):
                mixed = mixed_selectors(q, selectors, mixed_rng)
                mixed_zero = encrypt(actions[1], slopes, mixed, chart, q, 0)
                mixed_menus = shift_menus(left_coords, [chart[glyph] for glyph in mixed_zero[:PREFIX]], q)
                if all(mixed_menus):
                    break
            else:
                mixed = None
                answer["unavailable"] = ["mixed_zero", "mixed_one"]
            answer["mixed_attempts"] = mixed_attempt
            for shared, label in enumerate(("zero", "one")):
                variants = [(label, selectors, menus, rng)]
                if mixed is not None:
                    variants.append((f"mixed_{label}", mixed, mixed_menus, mixed_rng))
                for arm, vector, shift_sets, random in variants:
                    reset = random.choice(shift_sets[shared])
                    right = encrypt(actions[1], slopes, vector, chart, q, reset)
                    assert len(set(left[:PREFIX]).intersection(right[:PREFIX])) == shared
                    emissions = [left, right]
                    public.append(packet(name, arm, q, slopes, actions, emissions, PREFIX))
                    answer["arms"][arm] = {
                        "selectors": selectors, "right_selectors": vector, "resets": [left_reset, reset],
                        "multipliers": [1, 1], "emissions": emissions, "shift_menus": shift_sets,
                    }
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("overlap", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} low-overlap packets.", flush=True)


def tiny_sets():
    checks = []
    for q in (5, 7):
        subsets = [set(subset) for size in range(2, q + 1)
                   for subset in combinations(range(q), size)]
        counts = Counter()
        for left in subsets:
            for right in subsets:
                menus = shift_menus(left, right, q)
                truth = [[] for _ in range(2)]
                for shift in range(q):
                    shared = len(left.intersection((g + shift) % q for g in right))
                    if shared <= 1:
                        truth[shared].append(shift)
                assert menus == truth
                assert len(menus[0]) >= q - len(left) * len(right)
                counts[len(menus[0])] += 1
        checks.append({"q": q, "subset_pairs": len(subsets) ** 2, "zero_share_menu_size_histogram": counts})
    return checks


def audit():
    started = perf_counter()
    commitment = verify_seal("overlap", PUBLIC, FORECASTS)
    data = audit_census(load(PUBLIC), load(FORECASTS)["rows"])
    dump(AUDIT, {**data, "seal": commitment, "tiny": tiny_sets(), "wall_seconds": perf_counter() - started})
    print(f"Independently checked {len(data['rows'])} low-overlap packets.")


def grade():
    commitment = verify_seal("overlap", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    public, forecast, actuals = load(PUBLIC), load(FORECASTS), load(ANSWERS)
    rows = {}
    for entry in public:
        case, arm, q = (entry[key] for key in ("case", "arm", "q"))
        ident = packet_id(entry)
        actual = actuals[case]
        models = forecast["rows"][ident]["models"]
        counts = audited["rows"][ident]
        key = {**actual["arms"][arm], "chart": actual["chart"]}
        left, right = entry["windows"]
        observed_left = set(left["seen"])
        physical_menus = [[] for _ in range(2)]
        for reset in range(q):
            emitted = physical_replay(q, entry["slopes"], key["right_selectors"], key["chart"],
                                      right["actions"][:PREFIX], reset)
            shared = len(observed_left.intersection(emitted))
            if shared <= 1:
                physical_menus[shared].append(reset)
        assert physical_menus == key["shift_menus"], ident
        assert key["resets"][1] in physical_menus[int(arm.endswith("one"))]
        rows[ident] = {
            "counts": {side: counts[side] for side in MODELS},
            "actual_shift": key["resets"][1], "oracle_shift_counts": list(map(len, physical_menus)),
            "cpu_seconds": forecast["rows"][ident]["cpu_seconds"],
        }
        if arm.startswith("mixed_"):
            applied = physical_replay(q, entry["slopes"], key["right_selectors"], key["chart"],
                                      right["actions"], key["resets"][1])
            assert applied == key["emissions"][1]
            continue
        rows[ident]["source"] = [{k: v for k, v in source.items() if k != "actions"}
                                 for source in actual["sources"]]
        rows[ident]["forecast_result"] = result = assess_plant(entry, key, models)
        if result is not None and arm == "zero" and result["cross_window"]:
            assert len(physical_menus[0]) == 1, ident
    dump(RESULTS / "overlap.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows,
        "draws": {case: {k: entry[k] for k in ("key_attempts", "mixed_attempts", "unavailable") if k in entry}
                  for case, entry in actuals.items()},
        "forecast_wall_seconds": forecast["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
        "tiny": audited["tiny"],
    })
    print(f"Graded {len(public)} low-overlap packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
