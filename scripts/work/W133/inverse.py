"""Infer held-out action IDs from paired emissions under a learned chart."""

import argparse
from itertools import islice
import signal
import subprocess
from time import perf_counter, process_time

from crib import later_sources
from exact import Problem
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, load, make_plant, mixed_selectors, rng_for
from phase import independent
from run import CAP_SECONDS, MODELS, PacketTimeout, census_input, packet_id
from run import physical_replay, seal, timer_expired, verify_seal


PUBLIC = GENERATED / "inverse.public.json"
ANSWERS = GENERATED / "inverse.answers.json"
FORECASTS = GENERATED / "inverse.forecasts.json"
AUDIT = GENERATED / "inverse.audit.json"


def switched_labels(actions, slopes, selectors, alternate, chart, reset, q, physical=False):
    if physical:
        deck = [None] * q
        for label, coordinate in enumerate(chart):
            deck[(coordinate - reset) % q] = label
        emissions = []
        for t, action in enumerate(actions):
            slope = slopes[action]
            r = (selectors if t < PREFIX else alternate)[action]
            updated = [None] * q
            for position, label in enumerate(deck):
                updated[slope * (position - r) % q] = label
            deck = updated
            emissions.append(deck[0])
        return emissions

    by_coordinate = {position: label for label, position in enumerate(chart)}
    u, v = 1, reset
    emissions = []
    for t, action in enumerate(actions):
        r = (selectors if t < PREFIX else alternate)[action]
        v = (v + u * r) % q
        u = u * pow(slopes[action], -1, q) % q
        emissions.append(by_coordinate[v])
    return emissions


def generate():
    q = FIELD
    earlier = [load(RESULTS / f"{name}.json") for name in ("base", "phase")]
    # Reconstruct only Follow-up 2's source addresses while its grading is pending.
    crib_sources = {"rows": {f"{edition}/plant": {"source": [
        {"rune": row["rune"], "index": row["index"]}
        for row in later_sources(edition, "crib", earlier)
    ]} for edition in BOOKS}}
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "inverse", [*earlier, crib_sources]))
        for i in range(8):
            name = f"{edition}{i}"
            rng = rng_for("inverse", edition, i, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            origins = sources[2 * i:2 * i + 2]
            actions = [item["actions"] for item in origins]
            actual = make_plant(q, slopes, chart, selectors, resets, actions)
            mixed = mixed_selectors(q, selectors, rng_for("inverse", edition, i, "mixed"))
            right = switched_labels(actions[1], slopes, selectors, mixed, chart, resets[1], q)
            assert right[:PREFIX] == actual["emissions"][1][:PREFIX]
            assert all(a != b for a, b in zip(right, right[1:]))
            for arm, emissions in (("plant", actual["emissions"]), ("mixed_tail", [actual["emissions"][0], right])):
                public.append({
                    "case": name, "arm": arm, "q": q, "slopes": slopes, "windows": [
                        {"actions": sequence[:PREFIX], "seen": labels}
                        for sequence, labels in zip(actions, emissions)
                    ],
                })
            answers[name] = {**actual, "sources": origins, "mixed_selectors": mixed}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def training_packet(packet):
    return {**packet, "windows": [{**window, "seen": window["seen"][:PREFIX]}
                                  for window in packet["windows"]]}


def search(packet, indices, training):
    q, slopes = packet["q"], packet["slopes"]
    selectors = training["selectors_and_resets"][:4]
    resets = training["selectors_and_resets"][4:]
    actions_by_step = {r: action for action, r in enumerate(selectors)}
    inverse_slopes = [pow(a, -1, q) for a in slopes]
    inverses = {u: pow(u, -1, q) for u in range(1, q)}
    chart = dict(training["partial_chart"])
    occupied = set(chart.values())
    windows = [packet["windows"][i] for i in indices]
    states = []
    for i, window in zip(indices, windows):
        u, v = 1, resets[i]
        for p in window["actions"]:
            v = (v + u * selectors[p]) % q
            u = u * inverse_slopes[p] % q
        states.append((u, v))
    tails = [window["seen"][PREFIX:] for window in windows]
    paths = [[] for _ in windows]
    masks = [[0] * len(tail) for tail in tails]
    count, nodes = 0, 0
    witness = None

    def options(name, u, v):
        if name in chart:
            target = chart[name]
            action = actions_by_step.get((target - v) * inverses[u] % q)
            return [] if action is None else [(action, target)]
        return [(p, target) for p, r in enumerate(selectors)
                for target in [(v + u * r) % q] if target not in occupied]

    def visit():
        nonlocal count, nodes, witness
        nodes += 1
        remaining = []
        for i, tail in enumerate(tails):
            position = len(paths[i])
            if position == len(tail):
                continue
            name = tail[position]
            possible = options(name, *states[i])
            if not possible:
                return
            remaining.append((len(possible), i, name, possible))
        if not remaining:
            count += 1
            if witness is None:
                witness = {"chart": sorted(chart.items()), "paths": [list(path) for path in paths]}
            for support, path in zip(masks, paths):
                for t, action in enumerate(path):
                    support[t] |= 1 << action
            return
        _, i, name, possible = min(remaining)
        saved = states[i]
        known = name in chart
        for action, target in possible:
            if not known:
                chart[name] = target
                occupied.add(target)
            states[i] = saved[0] * inverse_slopes[action] % q, target
            paths[i].append(action)
            visit()
            paths[i].pop()
            if not known:
                del chart[name]
                occupied.remove(target)
        states[i] = saved

    visit()
    return {
        "status": "SAT" if count else "UNSAT", "assignments": count, "nodes": nodes, "masks": masks,
        "witness": witness, "forced": [[mask.bit_length() - 1 if mask and mask & (mask - 1) == 0 else None
                                       for mask in row] for row in masks],
    }


def solve_packet(packet):
    started = process_time()
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        prefix = Problem(training_packet(packet), (0, 1))
        trainings = list(islice(prefix.census(), 2))
        if len(trainings) != 1:
            return {"status": "TRAIN_AMBIGUOUS" if trainings else "TRAIN_UNSAT",
                    "cpu_seconds": process_time() - started}
        key = trainings[0]
        models = {side: search(packet, indices, key) for side, indices in MODELS.items()}
        return {"status": models["joint"]["status"], "training": key, "models": models,
                "cpu_seconds": process_time() - started}
    except PacketTimeout:
        return {"status": "CAP", "cpu_seconds": process_time() - started}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("inverse", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} continuation packets.", flush=True)


def census_protocol(public, outcomes):
    lines = []
    for packet in public:
        key = outcomes[packet_id(packet)]["training"]
        lines.append(" ".join(map(str, (packet["q"], *packet["slopes"], *key["selectors_and_resets"][:4]))))
        names = key["partial_chart"]
        lines.append(" ".join(map(str, (len(names), *(value for row in names for value in row)))))
        for reset, window in zip(key["selectors_and_resets"][4:], packet["windows"]):
            lines.append(" ".join(map(str, (reset, *window["actions"], *window["seen"]))))
    return "\n".join(lines) + "\n"


def replay_witness(packet, key, model, indices):
    q = packet["q"]
    chart = dict(model["witness"]["chart"])
    assert len(chart) == len(set(chart.values()))
    assert all(chart[name] == coordinate for name, coordinate in key["partial_chart"])
    chart.update(zip(sorted(set(range(q)) - chart.keys()), sorted(set(range(q)) - set(chart.values()))))
    full_chart = [chart[name] for name in range(q)]
    emissions = 0
    for i, path in zip(indices, model["witness"]["paths"]):
        window = packet["windows"][i]
        actions = window["actions"] + path
        recovered = physical_replay(q, packet["slopes"], key["selectors_and_resets"][:4], full_chart,
                                    actions, key["selectors_and_resets"][4 + i])
        assert recovered == window["seen"]
        emissions += len(recovered)
    return emissions


def audit():
    started = perf_counter()
    committed = verify_seal("inverse", PUBLIC, FORECASTS)
    public = load(PUBLIC)
    solved = load(FORECASTS)["rows"]
    plant_packets = [training_packet(packet) for packet in public if packet["arm"] == "plant"]
    independent_training = independent("physical_census", plant_packets)
    assert len(independent_training) == 3 * len(plant_packets)
    training = {packet["case"]: line.split()[0] for packet, line in zip(plant_packets, independent_training[2::3])}
    eligible = [packet for packet in public if "training" in solved[packet_id(packet)]]
    path_output = subprocess.run([GENERATED / "inverse_census"], capture_output=True, check=True,
                                 text=True, input=census_protocol(eligible, solved)).stdout.splitlines()
    assert len(path_output) == 3 * len(eligible)
    by_id = {packet_id(packet): path_output[3 * i:3 * i + 3] for i, packet in enumerate(eligible)}
    rows = {}
    witness_count, emissions = 0, 0
    for packet in public:
        ident = packet_id(packet)
        outcome = solved[ident]
        prefix_count = training[packet["case"]]
        if "CAP" in [prefix_count, outcome["status"], *by_id.get(ident, [])]:
            rows[ident] = {"status": "CAP"}
            continue
        prefix_count = int(prefix_count)
        row = rows[ident] = {"status": outcome["status"], "training_assignments": prefix_count}
        if prefix_count != 1:
            assert outcome["status"] == ("TRAIN_AMBIGUOUS" if prefix_count else "TRAIN_UNSAT"), ident
            continue
        row["counts"] = {}
        for (side, indices), line in zip(MODELS.items(), by_id[ident]):
            count, *rest = map(int, line.split())
            verdict = outcome["models"][side]
            assert count == verdict["assignments"], (ident, side, count)
            assert rest == sum(verdict["masks"], []), (ident, side, rest)
            if count:
                emissions += replay_witness(packet, outcome["training"], verdict, indices)
                witness_count += 1
            row["counts"][side] = count
    dump(AUDIT, {
        "seal": committed, "rows": rows, "witnesses": witness_count, "emissions": emissions,
        "wall_seconds": perf_counter() - started,
    })
    print(f"Independently checked {len(rows)} continuation packets and {witness_count} physical witnesses.")


def full_oracle(packet, actual):
    actions = []
    q = packet["q"]
    selector_lookup = {r: p for p, r in enumerate(actual["selectors"])}
    for i, window in enumerate(packet["windows"]):
        u, v = 1, actual["resets"][i]
        path = []
        for glyph in window["seen"]:
            target = actual["chart"][glyph]
            r = (target - v) * pow(u, -1, q) % q
            if r not in selector_lookup:
                return None
            p = selector_lookup[r]
            path.append(p)
            u = u * pow(packet["slopes"][p], -1, q) % q
            v = target
        actions.append(path)
    return actions


def grade():
    committed = verify_seal("inverse", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == committed
    public = load(PUBLIC)
    forecasts = load(FORECASTS)
    actuals = load(ANSWERS)
    rows = {}
    for packet in public:
        ident = packet_id(packet)
        actual = actuals[packet["case"]]
        outcome = forecasts["rows"][ident]
        row = rows[ident] = {**audited["rows"][ident], "cpu_seconds": outcome["cpu_seconds"]}
        truth = [list(source["actions"]) for source in actual["sources"]]
        oracle = full_oracle(packet, actual)
        row["true_full_chart_feasible"] = oracle is not None
        if packet["arm"] == "plant":
            assert oracle == truth
            row["source"] = [{k: v for k, v in source.items() if k != "actions"}
                             for source in actual["sources"]]
        else:
            assert switched_labels(truth[1], packet["slopes"], actual["selectors"], actual["mixed_selectors"],
                                   actual["chart"], actual["resets"][1], packet["q"], physical=True) == packet["windows"][1]["seen"]
        if outcome["status"] not in ("SAT", "UNSAT") or row["status"] == "CAP":
            continue
        models = outcome["models"]
        row["nodes"] = {side: verdict["nodes"] for side, verdict in models.items()}
        if outcome["status"] != "SAT":
            continue
        joined = models["joint"]["forced"]
        local = [models["left"]["forced"][0], models["right"]["forced"][0]]
        expected = [path[PREFIX:] for path in truth]
        assert all(a is None or a == b for lane, merged in zip(local, joined) for a, b in zip(lane, merged))
        row["forced"] = joined
        row["local_forced"] = local
        row["held_out"] = expected
        row["forced_count"] = sum(action is not None for path in joined for action in path)
        row["local_count"] = sum(action is not None for path in local for action in path)
        row["errors"] = sum(action is not None and action != wanted
                            for path, target in zip(joined, expected) for action, wanted in zip(path, target))
    dump(RESULTS / "inverse.json", {
        **committed, "answers_sha256": digest(ANSWERS), "rows": rows,
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(public)} continuation packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
