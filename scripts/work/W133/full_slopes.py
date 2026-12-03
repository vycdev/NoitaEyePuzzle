"""Price the complete slope menu with determinant-certified rank pruning."""

import argparse
from itertools import islice, product
import resource
import signal
import subprocess
from time import perf_counter, process_time

from crib import later_sources
from exact import Problem
from inverse_alias import source_history
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, encrypt, load, make_plant, mixed_selectors, packet, rng_for
from phase import independent
from run import CAP_SECONDS, PacketTimeout, census_input, check_witness, count_forecasts
from run import packet_id, physical_replay, seal, timer_expired, tiny_brute, verify_seal


PUBLIC = GENERATED / "full_slopes.public.json"
ANSWERS = GENERATED / "full_slopes.answers.json"
FORECASTS = GENERATED / "full_slopes.forecasts.json"
AUDIT = GENERATED / "full_slopes.audit.json"
PREFIX_SLICES = ((1, 1), (2, 3), (82, 82))
RANK_SECONDS = 55
MAX_RETAINED = 20_000


def generate():
    q = FIELD
    earlier = [*source_history(), load(RESULTS / "inverse_alias.json"), load(RESULTS / "slopes.json")]
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(islice(later_sources(edition, "full-slopes", earlier), 8))
        for i in range(4):
            name = f"{edition}{i}"
            rng = rng_for("full-slopes", edition, i, "key")
            chart = rng.sample(range(q), q)
            slopes = rng.sample(range(1, q), 4)
            selectors = rng.sample(range(1, q), 4)
            resets = [rng.randrange(q) for _ in range(2)]
            origins = sources[2 * i:2 * i + 2]
            actions = [item["actions"] for item in origins]
            actual = make_plant(q, slopes, chart, selectors, resets, actions)
            public.append(packet(name, "plant", q, [0] * 4, actions, actual["emissions"], PREFIX))
            mixed = mixed_selectors(q, selectors, rng_for("full-slopes", edition, i, "mixed"))
            right = encrypt(actions[1], slopes, mixed, chart, q, resets[1])
            public.append(packet(name, "mixed", q, [0] * 4, actions, [actual["emissions"][0], right], PREFIX))
            answers[name] = {**actual, "slopes": slopes, "sources": origins,
                             "mixed_selectors": mixed, "mixed_right": right}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def rank_scan(packet, prefix=(0, 0), budget=RANK_SECONDS):
    a, b = prefix
    lines = census_input([packet]).splitlines()
    lines[0] = f"{packet['q']} {a} {b} {budget} {MAX_RETAINED}"
    before = child_cpu()
    runner = subprocess.run([GENERATED / "full_rank"], capture_output=True, check=True,
                            text=True, input="\n".join(lines) + "\n")
    cpu = child_cpu() - before
    rows = runner.stdout.splitlines()
    status, visited, retained = rows[-1].split()
    choices = [tuple(map(int, row.split())) for row in rows[:-1]]
    assert len(choices) == int(retained) <= int(visited)
    return choices, {"rank_status": status, "visited": int(visited), "retained": int(retained),
                     "rank_cpu_seconds": cpu}


def solve_branches(packet, choices, budget):
    branches = {}
    processed = 0
    if budget <= 0:
        return "CPU_CAP", branches, processed
    signal.setitimer(signal.ITIMER_PROF, budget)
    try:
        for slopes in choices:
            trial = Problem({**packet, "slopes": list(slopes)}, (0, 1))
            verdict = trial.solve()
            if verdict["status"] == "SAT":
                branches[",".join(map(str, slopes))] = {
                    **verdict, "assignments": sum(1 for _ in trial.space.points())
                }
            processed += 1
        return "COMPLETE", branches, processed
    except PacketTimeout:
        return "CPU_CAP", branches, processed
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)


def consensus(branches):
    if not branches:
        return []
    flattened = [sum(branch["forecasts"], []) for branch in branches.values()]
    values = [names[0] if all(name == names[0] for name in names) else None for names in zip(*flattened)]
    width = len(next(iter(branches.values()))["forecasts"][0])
    return [values[:width], values[width:]]


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    rows = {}
    for packet in load(PUBLIC):
        begin = process_time()
        choices, partial = rank_scan(packet)
        remaining = CAP_SECONDS - partial["rank_cpu_seconds"] - (process_time() - begin)
        stage, branches, done = solve_branches(packet, choices, remaining)
        complete = stage == partial["rank_status"] == "COMPLETE"
        status = ("SAT" if branches else "UNSAT") if complete else "CAP"
        ident = packet_id(packet)
        rows[ident] = {
            **partial, "status": status, "chart_status": stage, "chart_processed": done,
            "branches": branches, "forecasts": consensus(branches) if complete else [],
            "cpu_seconds": process_time() - begin + partial["rank_cpu_seconds"],
        }
        # Report progress without reading answers or printing forecast labels.
        print(f"{ident} {status} visited={partial['visited']} retained={partial['retained']}", flush=True)
    dump(FORECASTS, {"rows": rows, "wall_seconds": perf_counter() - started})
    seal("full_slopes", PUBLIC, FORECASTS)


def check_tiny():
    tiny = load(GENERATED / "tiny.public.json")
    results = []
    for index in (3, 11, 19, 27):
        entry = tiny[index]
        kept, price = rank_scan(entry)
        assert price["rank_status"] == "COMPLETE" and price["visited"] == 256
        status, branches, _ = solve_branches(entry, kept, CAP_SECONDS - price["rank_cpu_seconds"])
        if status != "COMPLETE":
            results.append({"case": entry["case"], "status": status})
            continue
        matches = {}
        signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
        try:
            for slopes in product(range(1, 5), repeat=4):
                trial = {**entry, "slopes": slopes}
                models, forecasts = tiny_brute(trial, (0, 1))
                if models:
                    name = ",".join(map(str, slopes))
                    matches[name] = (len(models), forecasts)
        except PacketTimeout:
            results.append({"case": entry["case"], "status": "CPU_CAP"})
            continue
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
        assert matches == {name: (branch["assignments"], branch["forecasts"])
                           for name, branch in branches.items()}, entry["case"]
        results.append({"case": entry["case"], "status": "COMPLETE", "branches": len(branches),
                        "physical_models": sum(count for count, _ in matches.values())})
    return results


def verify_slice(packet, prefix, full):
    choices, price = rank_scan(packet, prefix)
    reference = independent("slope_census", [{**packet, "slopes": [*prefix, 0, 0]}])[0]
    if price["rank_status"] != "COMPLETE" or reference == "CAP":
        return False
    stage, branches, _ = solve_branches(packet, choices, CAP_SECONDS - price["rank_cpu_seconds"])
    if stage != "COMPLETE":
        return False
    total, branch_count, *rest = map(int, reference.split())
    supports = {",".join(map(str, (*prefix, a, b))): n
                for a, b, n in zip(rest[:3 * branch_count:3], rest[1:3 * branch_count:3],
                                   rest[2:3 * branch_count:3])}
    assert total == sum(supports.values())
    names = [name if name >= 0 else None for name in rest[3 * branch_count:]]
    assert supports == {name: branch["assignments"] for name, branch in branches.items()}
    assert names == sum(consensus(branches), [])
    matching = {name: branch for name, branch in full["branches"].items()
                if tuple(map(int, name.split(",")[:2])) == prefix}
    if full["status"] != "CAP":
        assert branches == matching
    else:
        assert all(branches[name] == branch for name, branch in matching.items())
    return True


def audit():
    started = perf_counter()
    commitment = verify_seal("full_slopes", PUBLIC, FORECASTS)
    public = load(PUBLIC)
    data = load(FORECASTS)["rows"]
    signal.signal(signal.SIGPROF, timer_expired)
    tiny = check_tiny()
    witnesses, emissions = 0, 0
    rows = {}
    for packet in public:
        ident = packet_id(packet)
        row = data[ident]
        prefixes = set(PREFIX_SLICES)
        for name, branch in row["branches"].items():
            slopes = list(map(int, name.split(",")))
            prefixes.add(tuple(slopes[:2]))
            for witness in branch["witnesses"]:
                emissions += check_witness({**packet, "slopes": slopes}, (0, 1), witness)
                witnesses += 1
        rows[ident] = [[*prefix, verify_slice(packet, prefix, row)] for prefix in sorted(prefixes)]
    dump(AUDIT, {
        "seal": commitment, "rows": rows, "tiny": tiny, "witnesses": witnesses, "emissions": emissions,
        "wall_seconds": perf_counter() - started,
    })
    print(f"Audited {len(rows)} full menus and {witnesses} physical witnesses.")


def grade():
    commitment = verify_seal("full_slopes", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    public, forecasts, answer = load(PUBLIC), load(FORECASTS), load(ANSWERS)
    rows = {}
    for packet in public:
        ident = packet_id(packet)
        forecast = forecasts["rows"][ident]
        key = answer[packet["case"]]
        slope_key = ",".join(map(str, key["slopes"]))
        row = rows[ident] = {k: v for k, v in forecast.items() if k != "branches"}
        row["branches"] = {name: branch["assignments"] for name, branch in forecast["branches"].items()}
        row["slices"] = audited["rows"][ident]
        expected = [key["emissions"][0], key["mixed_right"] if packet["arm"] == "mixed" else key["emissions"][1]]
        for i, labels in enumerate(expected):
            vector = key["mixed_selectors"] if i == 1 and packet["arm"] == "mixed" else key["selectors"]
            replay = physical_replay(packet["q"], key["slopes"], vector, key["chart"],
                                     packet["windows"][i]["actions"], key["resets"][i])
            assert replay == labels
        if packet["arm"] == "plant":
            row["source"] = [{k: v for k, v in source.items() if k != "actions"} for source in key["sources"]]
            row["true_slopes"] = key["slopes"]
            row["planted_branch_seen"] = slope_key in row["branches"]
            if forecast["status"] != "CAP":
                assert forecast["status"] == "SAT" and row["planted_branch_seen"]
                row["forecast_result"] = count_forecasts(forecast["forecasts"],
                                                         [labels[PREFIX:] for labels in expected],
                                                         [set(window["seen"]) for window in packet["windows"]])
    dump(RESULTS / "full_slopes.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows, "tiny": audited["tiny"],
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(public)} full menus.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
