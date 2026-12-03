"""Use locally legal splits and fusions as matched inverse-continuation controls."""

import argparse
import signal
import subprocess
from time import perf_counter

from crib import later_sources
from inverse import census_protocol, full_oracle, replay_witness, solve_packet, training_packet
from packets import BOOKS, FIELD, GENERATED, PREFIX, RESULTS
from packets import digest, dump, load, make_plant, rng_for
from phase import independent
from run import MODELS, packet_id, physical_replay, seal, timer_expired, verify_seal


PUBLIC = GENERATED / "inverse_alias.public.json"
ANSWERS = GENERATED / "inverse_alias.answers.json"
FORECASTS = GENERATED / "inverse_alias.forecasts.json"
AUDIT = GENERATED / "inverse_alias.audit.json"


def source_history():
    earlier = [load(RESULTS / f"{name}.json") for name in ("base", "phase", "inverse")]
    crib_sources = {"rows": {f"{edition}/plant": {"source": [
        {"rune": row["rune"], "index": row["index"]}
        for row in later_sources(edition, "crib", earlier[:2])
    ]} for edition in BOOKS}}
    overlap = load(RESULTS / "overlap.json")
    overlap_sources = {"rows": {name.replace("/zero", "/plant"): {"source": row["source"]}
                                for name, row in overlap["rows"].items() if name.endswith("/zero")}}
    return [*earlier, crib_sources, overlap_sources]


def public_packet(name, arm, q, slopes, actions, emissions):
    return {
        "case": name, "arm": arm, "q": q, "slopes": slopes, "windows": [
            {"actions": sequence[:PREFIX], "seen": labels}
            for sequence, labels in zip(actions, emissions)
        ],
    }


def generate():
    q = FIELD
    earlier = source_history()
    public = []
    answers = {}
    for edition in BOOKS:
        sources = list(later_sources(edition, "inverse-alias", earlier))
        for i in range(8):
            name = f"{edition}{i}"
            rng = rng_for("inverse-alias", edition, i, "key")
            origins = sources[2 * i:2 * i + 2]
            actions = [item["actions"] for item in origins]
            for attempt in range(1, 129):
                chart = rng.sample(range(q), q)
                slopes = rng.sample(range(1, q), 4)
                selectors = rng.sample(range(1, q), 4)
                resets = [rng.randrange(q) for _ in range(2)]
                actual = make_plant(q, slopes, chart, selectors, resets, actions)
                left, right = actual["emissions"]
                observed = set(left[:PREFIX]).union(right[:PREFIX])
                left_new = set(left[PREFIX:]) - observed
                right_new = set(right[PREFIX:]) - observed
                common = left_new & right_new
                left_private, right_private = left_new - right_new, right_new - left_new
                unused = set(range(q)).difference(left, right)
                if all((common, left_private, right_private, unused)):
                    break
            else:
                answers[name] = {"unavailable": True, "sources": origins}
                continue
            right_order = list(dict.fromkeys(right[PREFIX:]))
            split_source = [label for label in right_order if label in common][-1]
            fuse_source = [label for label in right_order if label in right_private][-1]
            variants = {"split": (split_source, min(unused)), "fuse": (fuse_source, min(left_private))}
            public.append(public_packet(name, "plant", q, slopes, actions, actual["emissions"]))
            for arm, (a, b) in variants.items():
                renamed = [{a: b, b: a}.get(label, label) for label in right]
                public.append(public_packet(name, arm, q, slopes, actions, [left, renamed]))
            answers[name] = {**actual, "sources": origins, "variants": variants, "draws": attempt}
    dump(PUBLIC, public)
    dump(ANSWERS, answers)


def solve():
    started = perf_counter()
    signal.signal(signal.SIGPROF, timer_expired)
    results = {packet_id(packet): solve_packet(packet) for packet in load(PUBLIC)}
    dump(FORECASTS, {"rows": results, "wall_seconds": perf_counter() - started})
    seal("inverse_alias", PUBLIC, FORECASTS)
    print(f"Sealed {len(results)} split, fusion and positive packets.")


def audit():
    started = perf_counter()
    commitment = verify_seal("inverse_alias", PUBLIC, FORECASTS)
    public = load(PUBLIC)
    solved = load(FORECASTS)["rows"]
    prefixes = [training_packet(packet) for packet in public if packet["arm"] == "plant"]
    training = independent("physical_census", prefixes)
    assert len(training) == 3 * len(prefixes)
    training_counts = {packet["case"]: line.split()[0] for packet, line in zip(prefixes, training[2::3])}
    eligible = [packet for packet in public if "training" in solved[packet_id(packet)]]
    lines = subprocess.run([GENERATED / "inverse_census"], capture_output=True, check=True, text=True,
                           input=census_protocol(eligible, solved)).stdout.splitlines()
    assert len(lines) == 3 * len(eligible)
    independent_paths = {packet_id(packet): lines[3 * i:3 * i + 3] for i, packet in enumerate(eligible)}
    compared = {}
    witness_count, emissions = 0, 0
    for packet in public:
        ident = packet_id(packet)
        row = solved[ident]
        prefix_count = training_counts[packet["case"]]
        census = independent_paths.get(ident, [])
        if "CAP" in [prefix_count, row["status"], *census]:
            compared[ident] = {"status": "CAP"}
            continue
        prefix_count = int(prefix_count)
        result = compared[ident] = {"status": row["status"], "training_assignments": prefix_count}
        if prefix_count != 1:
            assert row["status"] == ("TRAIN_AMBIGUOUS" if prefix_count else "TRAIN_UNSAT"), ident
            continue
        result["counts"] = {}
        for (side, indices), line in zip(MODELS.items(), census):
            count, *rest = map(int, line.split())
            verdict = row["models"][side]
            assert count == verdict["assignments"] and rest == sum(verdict["masks"], []), (ident, side)
            if count:
                emissions += replay_witness(packet, row["training"], verdict, indices)
                witness_count += 1
            result["counts"][side] = count
    dump(AUDIT, {
        "seal": commitment, "rows": compared, "witnesses": witness_count, "emissions": emissions,
        "wall_seconds": perf_counter() - started,
    })
    print(f"Independently checked {len(compared)} alias packets and {witness_count} physical witnesses.")


def conflicts_at_true_positions(packet, actual):
    binding, reverse = {}, {}
    for i, window in enumerate(packet["windows"]):
        for time, (name, old_name) in enumerate(zip(window["seen"], actual["emissions"][i])):
            coordinate = actual["chart"][old_name]
            if binding.get(name, coordinate) != coordinate or reverse.get(coordinate, name) != name:
                return [i, time, name, coordinate]
            binding[name] = coordinate
            reverse[coordinate] = name
    return None


def grade():
    commitment = verify_seal("inverse_alias", PUBLIC, FORECASTS)
    audited = load(AUDIT)
    assert audited["seal"] == commitment
    forecasts = load(FORECASTS)
    actuals = load(ANSWERS)
    rows = {}
    for packet in load(PUBLIC):
        ident = packet_id(packet)
        row = forecasts["rows"][ident]
        actual = actuals[packet["case"]]
        result = rows[ident] = {**audited["rows"][ident], "cpu_seconds": row["cpu_seconds"]}
        truth = [list(source["actions"]) for source in actual["sources"]]
        arm = packet["arm"]
        if arm == "plant":
            assert full_oracle(packet, actual) == truth
            assert conflicts_at_true_positions(packet, actual) is None
            result["draws"] = actual["draws"]
            result["source"] = [{k: v for k, v in source.items() if k != "actions"}
                                for source in actual["sources"]]
        else:
            a, b = actual["variants"][arm]
            chart = list(actual["chart"])
            chart[a], chart[b] = chart[b], chart[a]
            right = physical_replay(packet["q"], packet["slopes"], actual["selectors"], chart,
                                    truth[1], actual["resets"][1])
            assert right == packet["windows"][1]["seen"]
            conflict = conflicts_at_true_positions(packet, actual)
            assert conflict is not None
            result["true_crib_conflict"] = conflict
            result["swap"] = [a, b]
        if result["status"] != "SAT":
            continue
        names = row["models"]["joint"]["forced"]
        result["forecasts"] = names
        result["mismatches"] = [[i, PREFIX + t, action, truth[i][PREFIX + t]]
                                for i, actions in enumerate(names) for t, action in enumerate(actions)
                                if action is not None and action != truth[i][PREFIX + t]]
    dump(RESULTS / "inverse_alias.json", {
        **commitment, "answers_sha256": digest(ANSWERS), "rows": rows,
        "unavailable": [case for case, answer in actuals.items() if answer.get("unavailable")],
        "forecast_wall_seconds": forecasts["wall_seconds"], "audit_wall_seconds": audited["wall_seconds"],
        "witnesses": audited["witnesses"], "emissions": audited["emissions"],
    })
    print(f"Graded {len(rows)} alias packets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "solve", "audit", "grade"))
    {"generate": generate, "solve": solve, "audit": audit, "grade": grade}[parser.parse_args().stage]()
