"""Hide two of four action slopes and enumerate the full remaining menu."""

import argparse
from itertools import product
import signal
from time import perf_counter, process_time

from crib import later_sources
from exact import Problem
from inverse_alias import source_history
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, encrypt, load, make_plant, mixed_selectors, packet, rng_for
from phase import independent
from run import CAP_SECONDS, MODELS, PacketTimeout, assess_plant, check_witness, count_forecasts
from run import packet_id, physical_replay, seal, timer_expired, verify_seal


PUBLIC = GENERATED / "slopes.public.json"
ANSWERS = GENERATED / "slopes.answers.json"
FORECASTS = GENERATED / "slopes.forecasts.json"
AUDIT = GENERATED / "slopes.audit.json"


def generate():
    q = FIELD
    earlier = [*source_history(), load(RESULTS / "inverse_alias.json")]
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "slopes", earlier))
        for i in range(8):
            name = f"{edition}{i}"
            rng = rng_for("slopes", edition, i, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            origins = sources[2 * i:2 * i + 2]
            actions = [item["actions"] for item in origins]
            actual = make_plant(q, slopes, chart, selectors, resets, actions)
            redacted = [*slopes[:2], 0, 0]
            public.append(packet(name, "plant", q, redacted, actions, actual["emissions"], PREFIX))
            mixed = mixed_selectors(q, selectors, rng_for("slopes", edition, i, "mixed"))
            right = encrypt(actions[1], slopes, mixed, chart, q, resets[1])
            public.append(packet(name, "mixed", q, redacted, actions, [actual["emissions"][0], right], PREFIX))
            answers[name] = {**actual, "slopes": slopes, "sources": origins,
                             "mixed_selectors": mixed, "mixed_right": right}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def solve_packet(packet):
    q = packet["q"]
    if packet["slopes"][2:] != [0, 0]:
        raise ValueError("two hidden slopes are required")
    started = process_time()
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        branches = {}
        consensus = None
        for a, b in product(range(1, q), repeat=2):
            trial = {**packet, "slopes": [*packet["slopes"][:2], a, b]}
            model = Problem(trial, (0, 1))
            result = model.solve()
            if result["status"] != "SAT":
                continue
            branches[f"{a},{b}"] = {**result, "assignments": sum(1 for _ in model.space.points())}
            found = result["forecasts"]
            if consensus is None:
                consensus = found
            else:
                consensus = [[left if left == right else None for left, right in zip(old, new)]
                             for old, new in zip(consensus, found)]
        return {
            "status": "SAT" if branches else "UNSAT", "branches": branches,
            "forecasts": consensus or [], "cpu_seconds": process_time() - started,
        }
    except PacketTimeout:
        return {"status": "CAP", "cpu_seconds": process_time() - started}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("slopes", PUBLIC, FORECASTS)
    print(f"Sealed {len(rows)} hidden-slope packets in {perf_counter() - started:.3f} wall seconds.")


def audit():
    started = perf_counter()
    commitment = verify_seal("slopes", PUBLIC, FORECASTS)
    public = load(PUBLIC)
    forecasts = load(FORECASTS)["rows"]
    census = independent("slope_census", public)
    assert len(census) == len(public)
    checked = {}
    witnesses, emissions = 0, 0
    for packet, line in zip(public, census):
        ident = packet_id(packet)
        row = forecasts[ident]
        if line == "CAP" or row["status"] == "CAP":
            checked[ident] = {"status": "CAP"}
            continue
        count, branch_count, *rest = map(int, line.split())
        branches = {f"{a},{b}": n
                    for a, b, n in zip(rest[:3 * branch_count:3], rest[1:3 * branch_count:3],
                                       rest[2:3 * branch_count:3])}
        assert count == sum(branches.values())
        assert branches == {key: branch["assignments"] for key, branch in row["branches"].items()}, ident
        assert [x if x >= 0 else None for x in rest[3 * branch_count:]] == sum(row["forecasts"], []), ident
        for name, branch in row["branches"].items():
            trial = {**packet, "slopes": [*packet["slopes"][:2], *map(int, name.split(","))]}
            for witness in branch["witnesses"]:
                emissions += check_witness(trial, (0, 1), witness)
                witnesses += 1
        checked[ident] = {"status": row["status"], "assignments": count, "branches": branches}
    dump(AUDIT, {
        "seal": commitment, "rows": checked, "witnesses": witnesses, "emissions": emissions,
        "wall_seconds": perf_counter() - started,
    })
    print(f"Independently checked {len(checked)} hidden-slope packets and {witnesses} physical witnesses.")


def grade():
    commitment = verify_seal("slopes", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    public, forecasts, answer = load(PUBLIC), load(FORECASTS), load(ANSWERS)
    rows = {}
    for packet in public:
        ident = packet_id(packet)
        forecast = forecasts["rows"][ident]
        key = answer[packet["case"]]
        row = rows[ident] = {**audited["rows"][ident], "cpu_seconds": forecast["cpu_seconds"]}
        q, slopes = packet["q"], key["slopes"]
        if packet["arm"] == "mixed":
            for i, expected in enumerate((key["emissions"][0], key["mixed_right"])):
                selectors = key["selectors"] if i == 0 else key["mixed_selectors"]
                result = physical_replay(q, slopes, selectors, key["chart"], packet["windows"][i]["actions"],
                                         key["resets"][i])
                assert result == expected
            continue

        row["true_hidden_slopes"] = slopes[2:]
        row["source"] = [{k: v for k, v in source.items() if k != "actions"} for source in key["sources"]]
        if row["status"] == "CAP":
            continue
        assert row["status"] == "SAT"
        assert ",".join(map(str, slopes[2:])) in row["branches"]
        known_packet = {**packet, "slopes": slopes}
        known_models = {name: Problem(known_packet, indices).solve() for name, indices in MODELS.items()}
        row["known_slopes"] = assess_plant(known_packet, key, known_models)
        expected = [labels[PREFIX:] for labels in key["emissions"]]
        local_names = [set(window["seen"]) for window in packet["windows"]]
        row["forecasts"] = forecast["forecasts"]
        row["forecast_result"] = count_forecasts(forecast["forecasts"], expected, local_names)
    dump(RESULTS / "slopes.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows,
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(public)} hidden-slope packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
