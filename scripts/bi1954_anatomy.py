"""Summarize where the unlabelled Separator reader search spent its budget."""

from collections import Counter
import json
from statistics import median

from bi1954_run import (
    DEV, HISTORY, KINDS, OUT, ROOT, WORK, clock, environment, name_alignment, pin,
    read, verify, write,
)
from ra1941_practice import witness


def describe(snapshot):
    if snapshot is None:
        return dict(available=False)
    sizes = snapshot["reset_sizes_by_glyph"]
    return dict(
        node=snapshot["search_node"],
        connected_cells=snapshot["connected_prefix_cells"],
        last_connected_clock=snapshot["last_connected_clock_0_based"],
        forced_actions=snapshot["forced_actions"],
        forced_spaces=snapshot["forced_spaces"],
        reset_domain_min=min(sizes), reset_domain_median=median(sizes),
        reset_domain_max=max(sizes), reset_domain_total=sum(sizes),
        reset_singletons=sizes.count(1), reset_size_histogram=dict(Counter(sizes)),
        bound_read_sites=snapshot["bound_read_sites"],
        required_sites=snapshot["required_reader_sites"],
        possible_sites=snapshot["possible_reader_sites"],
        remaining_bank_membership_count=snapshot["banks_consistent_with_membership_bounds"],
    )


def replay_aligned(grade, planted):
    keys_pin = grade["pins"]["keys"]
    if grade["independently_replayed_witnesses"] == 0:
        assert keys_pin["bytes"] == 0
        return None
    verify(keys_pin)
    input_pin = grade["pins"]["input"]
    case = read(ROOT / verify(input_pin)["path"])
    with (ROOT / keys_pin["path"]).open() as source:
        found = json.loads(next(source))
    agreement, mapping = name_alignment(found["plaintext"], planted["plaintext"], case["a"])
    assert agreement == grade["selected_correct_up_to_naming"]
    aligned = dict(found, sites=found["sites"].copy())
    for name, p in enumerate(found["sites"]):
        aligned["sites"][mapping[name]] = p
    aligned["plaintext"] = [[mapping[name] for name in line] for line in found["plaintext"]]
    characters = witness(case, aligned)
    return dict(messages=len(aligned["plaintext"]), characters=characters, aligned_correct=agreement,
                differences=characters - agreement, name_bijection=mapping)


def main():
    environment(WORK)
    start = clock()
    a2 = read(OUT / "A2.json")
    assert a2["status"] in ("PASS", "FAIL", "AWAKE_LIMIT")
    records = {}
    for tag, row in a2["cases"].items():
        solver = row["solver"]
        records[tag] = dict(
            status=solver["status"], cpu_seconds=solver["cpu_seconds"], nodes=solver["nodes"],
            decision_counts=dict(zip(
                ("space_site", "bank_membership", "move", "trigger", "reset"),
                solver["decision_counts"], strict=True)),
            max_depth=solver["max_depth"],
            mechanical_keys=solver["mechanical_keys"],
            reader_propagation_conflicts=solver["reader_propagation_conflicts"],
            reader_values_removed=solver["reader_values_removed"],
            peak_bound_read_sites_including_rejected_partial_states=solver["peak_bound_read_sites"],
            snapshots={key: describe(solver[key]) for key in
                       ("root", "deepest_prefix", "most_forced_actions", "tightest_reset")},
            progress=pin(WORK / "A2" / tag / "progress.jsonl"),
        )
    prior = read(HISTORY / "STAGE0.json")
    inputs = {
        label: dict(answer=prior["plants"][label]["answer"],
                    packets={k: prior["plants"][label]["packets"][k] for k in KINDS},
                    seeds=prior["plants"][label]["seeds"],
                    laws=prior["plants"][label]["laws"],
                    shuffle_attempts=prior["plants"][label]["shuffle_attempts"])
        for label in DEV
    }
    a1 = read(OUT / "A1.json")
    aligned_replays = {}
    for label in DEV:
        planted = read(ROOT / verify(inputs[label]["answer"])["path"])
        tag = f"{label}-plant"
        aligned_replays[label] = {
            name: replay_aligned(rung["cases"][tag], planted)
            for name, rung in (("A1", a1), ("A2", a2)) if tag in rung["cases"]
        }
    write(OUT / "ANATOMY.json", dict(
        start=start, finish=clock(), a2_status=a2["status"],
        branch_stage="Eligible" if a2["status"] == "PASS" else "Gated by A2",
        scope="Opened synthetic decks only",
        snapshot_limit="Each snapshot is a separate visited state. The raw peak includes partial "
                       "states that can later violate the reader constraints.",
        cases=records, historic_inputs=inputs, aligned_replays=aligned_replays,
        dependencies=[pin(path) for path in (
            ROOT / "scripts/sh1950_v1.cpp", ROOT / "scripts/sh1950_run.py",
            ROOT / "scripts/ra1941_practice.py", ROOT / "scripts/ra1941_model.py")],
    ))


if __name__ == "__main__":
    main()
