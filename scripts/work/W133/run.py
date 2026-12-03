"""Solve, seal, verify and grade in separate commands."""

import argparse
from itertools import permutations, product
import signal
import subprocess
from time import perf_counter, process_time

from exact import Problem
from packets import GENERATED, RESULTS, digest, dump, encrypt, load


MODELS = {"left": (0,), "right": (1,), "joint": (0, 1)}
CAP_SECONDS = 60


class PacketTimeout(Exception):
    pass


def timer_expired(_signal, _frame):
    raise PacketTimeout


def packet_id(packet):
    return f"{packet['case']}/{packet['arm']}"


def solve_packet(packet):
    output = {}
    started = process_time()
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        for model, indices in MODELS.items():
            output[model] = Problem(packet, indices).solve()
    except PacketTimeout:
        for model in MODELS:
            output.setdefault(model, {"status": "CAP"})
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    return {"cpu_seconds": process_time() - started, "models": output}


def seal(prefix, public_path, forecast_path):
    dump(GENERATED / f"{prefix}.seal.json",
         {"public_sha256": digest(public_path), "forecasts_sha256": digest(forecast_path)})


def verify_seal(prefix, public_path, forecast_path):
    sealed = load(GENERATED / f"{prefix}.seal.json")
    assert sealed == {"public_sha256": digest(public_path), "forecasts_sha256": digest(forecast_path)}
    return sealed


def solve():
    public = GENERATED / "base.public.json"
    forecast = GENERATED / "base.forecasts.json"
    started = perf_counter()
    packets = load(public)
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in packets}
    dump(forecast, {"packets": rows, "wall_seconds": perf_counter() - started})
    seal("base", public, forecast)
    print(f"Sealed {len(rows)} packets in {perf_counter() - started:.3f} wall seconds.")


def physical_replay(q, slopes, selectors, chart, actions, reset, multiplier=1):
    """Move cards by forward placement, independently of affine accumulation."""
    deck = [None] * q
    inverse = pow(multiplier, -1, q)
    for label, coordinate in enumerate(chart):
        deck[(coordinate - reset) * inverse % q] = label
    output = []
    for action in actions:
        moved = [None] * q
        a = slopes[action]
        r = selectors[action]
        for old_slot, glyph in enumerate(deck):
            moved[a * (old_slot - r) % q] = glyph
        deck = moved
        output.append(deck[0])
    return output


def check_witness(packet, indices, witness):
    q, slopes = packet["q"], packet["slopes"]
    selectors = witness["selectors_and_resets"][:len(slopes)]
    resets = witness["selectors_and_resets"][len(slopes):]
    assert len(set(selectors)) == len(slopes) and all(0 < r < q for r in selectors)
    assert all(0 <= reset < q for reset in resets)
    chart = dict(witness["partial_chart"])
    assert len(set(chart.values())) == len(chart) and all(0 <= x < q for x in chart.values())
    assert all(0 <= name < q for name in chart)
    assert list(chart.values())[:2] == [0, 1]
    chart.update(zip(sorted(set(range(q)) - chart.keys()), sorted(set(range(q)) - set(chart.values()))))
    for j, i in enumerate(indices):
        window = packet["windows"][i]
        labels = physical_replay(q, slopes, selectors, [chart[label] for label in range(q)],
                                 window["actions"], resets[j], witness["multipliers"][j])
        assert labels[:len(window["seen"])] == window["seen"]
        assert [chart[name] for name in labels] == witness["emitted_coordinates"][j]
    return sum(len(packet["windows"][i]["actions"]) for i in indices)


def witness_key(key, chart):
    return tuple(key), tuple(sorted(chart.items()))


def tiny_brute(packet, indices):
    q, slopes = packet["q"], packet["slopes"]
    windows = [packet["windows"][i] for i in indices]
    models = set()
    predictions = [[set() for _ in window["actions"][len(window["seen"]):]] for window in windows]
    for selectors in permutations(range(1, q)):
        traces = [
            [physical_replay(q, slopes, selectors, list(range(q)), window["actions"], origin)
             for origin in range(q)]
            for window in windows
        ]
        for resets in product(range(q), repeat=len(indices)):
            chart, names = {}, {}
            for window, segment, reset in zip(windows, traces, resets):
                for name, position in zip(window["seen"], segment[reset]):
                    if chart.get(name, position) != position or names.get(position, name) != name:
                        break
                    chart[name] = position
                    names[position] = name
                else:
                    continue
                break
            else:
                coordinates = list(chart.values())
                scale = pow((coordinates[1] - coordinates[0]) % q, -1, q)
                shift = -scale * coordinates[0] % q
                normalized = [scale * r % q for r in selectors] + [
                    (scale * origin + shift) % q for origin in resets
                ]
                models.add(witness_key(normalized,
                                       {g: (scale * pos + shift) % q for g, pos in chart.items()}))
                for targets, window, segment, reset in zip(predictions, windows, traces, resets):
                    for target, position in zip(targets, segment[reset][len(window["seen"]):]):
                        target.add(names.get(position))
    consensus = [[next(iter(cell)) if len(cell) == 1 else None for cell in row] for row in predictions]
    return models, consensus


def verify_tiny():
    checks = []
    for packet in load(GENERATED / "tiny.public.json"):
        for side, indices in MODELS.items():
            model = Problem(packet, indices)
            route_a = {witness_key(w["selectors_and_resets"], dict(w["partial_chart"]))
                       for w in model.census()}
            route_b, predictions = tiny_brute(packet, indices)
            assert route_a == route_b, (packet_id(packet), side)
            verdict = model.solve()
            assert (verdict["status"] == "SAT") == bool(route_b)
            if route_b:
                assert predictions == verdict["forecasts"], (packet_id(packet), side)
            checks.append({"packet": packet_id(packet), "model": side, "assignments": len(route_b)})
    return checks


def census_input(packets):
    lines = []
    for packet in packets:
        lines.append(" ".join(map(str, (packet["q"], *packet["slopes"]))))
        for window in packet["windows"]:
            actions, seen = window["actions"], window["seen"]
            lines.append(" ".join(map(str, (len(actions), len(seen), *actions, *seen))))
    return "\n".join(lines) + "\n"


def verify():
    path = GENERATED / "base.public.json"
    forecast = GENERATED / "base.forecasts.json"
    sealed = verify_seal("base", path, forecast)
    public = load(path)
    forecasts = load(forecast)["packets"]
    started = perf_counter()
    tiny = verify_tiny()
    child = subprocess.run([GENERATED / "physical_census"], input=census_input(public),
                           text=True, capture_output=True, check=True)
    census = child.stdout.splitlines()
    assert len(census) == len(public) * len(MODELS)
    rows = {}
    audited_witnesses, audited_emissions = 0, 0
    for i, packet in enumerate(public):
        ident = packet_id(packet)
        rows[ident] = {}
        for side_index, (side, indices) in enumerate(MODELS.items()):
            verdict = forecasts[ident]["models"][side]
            row = census[len(MODELS) * i + side_index]
            if row == "CAP" or verdict["status"] == "CAP":
                rows[ident][side] = {"status": "CAP", "independent_output": row}
                continue
            count, *rest = map(int, row.split())
            assert bool(count) == (verdict["status"] == "SAT"), (ident, side, row)
            expected = [name if name >= 0 else None for name in rest]
            if count:
                assert expected == sum(verdict["forecasts"], []), (ident, side, row, verdict)
                for model in verdict["witnesses"]:
                    audited_emissions += check_witness(packet, indices, model)
                    audited_witnesses += 1
            else:
                assert not expected
            rows[ident][side] = {"status": verdict["status"], "assignments": count}
    audit = {
        "seal": sealed, "census": rows, "tiny": tiny, "witnesses": audited_witnesses,
        "emissions_replayed": audited_emissions, "wall_seconds": perf_counter() - started,
    }
    dump(GENERATED / "base.audit.json", audit)
    print(f"Verified {len(census)} F83 and {len(tiny)} F5 model comparisons and "
          f"{audited_witnesses} physical witnesses in {audit['wall_seconds']:.3f} wall seconds.")


def count_forecasts(predictions, expected, local_names):
    assert len(predictions) == len(expected)
    assert all(len(a) == len(b) for a, b in zip(predictions, expected))
    total = sum(name is not None for window in predictions for name in window)
    errors = sum(name is not None and name != true for window, actual in zip(predictions, expected)
                 for name, true in zip(window, actual))
    cross = sum(name is not None and name not in named
                for window, named in zip(predictions, local_names) for name in window)
    return {"forecasts": total, "errors": errors, "cross_window": cross}


def assess_plant(packet, actual, model_outputs):
    q, slopes = packet["q"], packet["slopes"]
    for i, window in enumerate(packet["windows"]):
        physical = physical_replay(q, slopes, actual["selectors"], actual["chart"], window["actions"],
                                   actual["resets"][i], actual["multipliers"][i])
        assert physical == actual["emissions"][i]
        assert physical[:len(window["seen"])] == window["seen"]
    if any(model["status"] != "SAT" for model in model_outputs.values()):
        return None
    separate = [model_outputs[side]["forecasts"][0] for side in ("left", "right")]
    joined = model_outputs["joint"]["forecasts"]
    assert all(a is None or a == b for local, joint in zip(separate, joined) for a, b in zip(local, joint))
    local_names = [set(window["seen"]) for window in packet["windows"]]
    union = local_names[0] | local_names[1]
    expected = [labels[len(window["seen"]):] for labels, window in zip(actual["emissions"], packet["windows"])]
    stats = count_forecasts(joined, expected, local_names)
    stats["local"] = count_forecasts(separate, expected, local_names)["forecasts"]
    stats["oracle_local"] = sum(name in allowed for truth, allowed in zip(expected, local_names) for name in truth)
    stats["oracle_pooled"] = sum(name in union for truth in expected for name in truth)
    stats["oracle_cross"] = sum(name in union - allowed
                                for truth, allowed in zip(expected, local_names) for name in truth)
    stats["oracle_full"] = sum(map(len, expected))
    stats["shared_names"] = len(local_names[0] & local_names[1])
    stats["forecasts_by_window"] = joined
    stats["local_by_window"] = separate
    stats["held_out"] = expected
    return stats


def grade():
    path = GENERATED / "base.public.json"
    forecast = GENERATED / "base.forecasts.json"
    sealed = verify_seal("base", path, forecast)
    audit = load(GENERATED / "base.audit.json")
    assert audit["seal"] == sealed
    public = load(path)
    forecasts = load(forecast)
    answers_path = GENERATED / "base.answers.json"
    answers = load(answers_path)
    rows = {}
    for packet in public:
        ident = packet_id(packet)
        answer = answers[packet["case"]]
        models = forecasts["packets"][ident]["models"]
        row = rows[ident] = {
            "models": {
                side: {**audit["census"][ident][side], **{
                    key: model[key] for key in ("rank", "dimension", "names", "reason",
                                               "counterexample_queries") if key in model
                }}
                for side, model in models.items()
            },
            "cpu_seconds": forecasts["packets"][ident]["cpu_seconds"],
        }
        if packet["arm"] == "plant":
            row["forecast_result"] = assess_plant(packet, answer, models)
            row["source"] = [{k: v for k, v in source.items() if k != "actions"}
                             for source in answer["sources"]]
        else:
            details = answer["controls"][packet["arm"]]
            row["control"] = {k: v for k, v in details.items() if k != "emissions"}
            q, slopes = packet["q"], packet["slopes"]
            if packet["arm"] == "mixed":
                chart, selectors = answer["chart"], details["right_selectors"]
            elif packet["arm"] == "alias":
                chart, selectors = list(answer["chart"]), answer["selectors"]
                g, h = details["swapped_labels"]
                chart[g], chart[h] = chart[h], chart[g]
            else:
                continue
            right = packet["windows"][1]
            assert physical_replay(q, slopes, selectors, chart, right["actions"], answer["resets"][1]) == details["emissions"][1]
    dump(RESULTS / "base.json", {
        **sealed, "answers_sha256": digest(answers_path), "rows": rows,
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audit["wall_seconds"],
        "audited_witnesses": audit["witnesses"], "audited_emissions": audit["emissions_replayed"],
        "tiny_census": audit["tiny"],
    })
    print(f"Graded {len(public)} packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("solve", "verify", "grade"))
    stage = parser.parse_args().stage
    {"solve": solve, "verify": verify, "grade": grade}[stage]()
