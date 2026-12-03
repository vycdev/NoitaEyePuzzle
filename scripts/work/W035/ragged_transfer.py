"""Run W035's separate disclosures and sealed synthetic holdout check."""

import argparse
from hashlib import sha256
from itertools import cycle, permutations
import json
from pathlib import Path
from random import Random
import signal
import sys
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W035"
RESULT = ROOT / "results/work/W035/result.json"
NOTE = ROOT / "notes/work/WORK_W035.md"
W020_SCRIPT = ROOT / "scripts/work/W020/screen.py"
sys.path.insert(0, str(W020_SCRIPT.parent))
import screen as w020


MENUS = ("all_links", "non_wrap", "even_non_wrap")
METRICS = ("pass", "links", "cut_offsets", "signed_cuts")
ORDERS_PER_MENU = 20_640
CAP_SECONDS = 60


def training_path(menu):
    return GENERATED / f"training_{menu}.json"


def prediction_path(menu):
    return GENERATED / f"predictions_{menu}.json"


def seal_path(menu):
    return GENERATED / f"seal_{menu}.json"


def protocol_pins():
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n## What was run\n", 1)[0].strip().encode("utf-8")
    return {
        "note_protocol": {"bytes": len(protocol), "sha256": sha256(protocol).hexdigest()},
        "w035_script": w020.pin(Path(__file__)),
        "w020_script": w020.pin(W020_SCRIPT),
    }


def packet_digest(packet):
    payload = (json.dumps(packet, indent=2) + "\n").encode("utf-8")
    return {"bytes": len(payload), "sha256": sha256(payload).hexdigest()}


def build_packets():
    disclosures = {menu: [] for menu in MENUS}
    holdouts = []
    for case, width in enumerate(w020.WIDTHS, start=1):
        lengths = [4 * width + remainder for remainder in (1, 2, 3)]
        suffix_length = 2 * width + 1
        prefix_lengths = [length - suffix_length for length in lengths]
        order = Random(20261203103500 + case).sample(range(width), width)
        permuted = Random(20261203103600 + case).sample(range(width), width)
        tags = Random(20261203103700 + case).sample(
            range(83), sum(prefix_lengths) + suffix_length
        )
        sources = []
        prefix_start = 0
        for size in prefix_lengths:
            source_tags = tags[prefix_start:prefix_start + size] + tags[-suffix_length:]
            sources.append(list(zip(source_tags, cycle((1, -1)))))
            prefix_start += size

        first, second = [w020.flatten(w020.literal_columns(source, order)) for source in sources[:2]]
        links = w020.tag_links(first, second)
        source_indices = w020.flatten(w020.literal_columns(range(lengths[0]), order))
        links_by_source = sorted(links, key=lambda pair: source_indices[pair[0]])
        non_wrap = [pair for pair in links_by_source if source_indices[pair[0]] % width != width - 1]
        assert len(links) == suffix_length and len(non_wrap) == suffix_length - 2
        for menu, kept in zip(MENUS, (links, non_wrap, non_wrap[::2])):
            disclosures[menu].append({
                "case": case, "width": width, "lengths": lengths[:2], "links": sorted(kept),
            })

        flipped = [(tag, -role) for tag, role in sources[2]]
        observations = {}
        for name, source, read_order in zip(
            w020.ARMS, (sources[2], sources[2], flipped), (order, permuted, order)
        ):
            tape, cuts = w020.literal_observation(w020.literal_columns(source, read_order))
            pairs = w020.tag_links(first, tape)
            assert len(pairs) == suffix_length and len(cuts) == width - 1
            observations[name] = {"tape": tape, "links": pairs, "cuts": cuts}
        holdouts.append({
            "case": case, "planted_order": order, "permuted_order": permuted, "arms": observations,
        })
    return disclosures, holdouts


def generate():
    frozen = protocol_pins()
    disclosures, holdouts = build_packets()
    for menu in MENUS:
        w020.write(training_path(menu), disclosures[menu])
    w020.write(GENERATED / "commitment.json", {
        "frozen": frozen,
        "training": {menu: w020.pin(training_path(menu)) for menu in MENUS},
        "holdouts": packet_digest(holdouts),
    })


def train(menu):
    started = perf_counter()
    path = training_path(menu)
    predictions = []
    for entry in w020.read(path):
        scanned = 0
        survivors = []
        for order in permutations(range(entry["width"])):
            scanned += 1
            if w020.supports_training(order, entry["lengths"], entry["links"]):
                survivors.append(w020.predict_holdout(order, entry["lengths"][0]))
        predictions.append({"case": entry["case"], "scanned": scanned, "survivors": survivors})
    training_pin = w020.pin(path)
    w020.write(prediction_path(menu), {"training": training_pin, "cases": predictions})
    w020.write(seal_path(menu), {
        "training": training_pin,
        "predictions": w020.pin(prediction_path(menu)),
        "seconds": perf_counter() - started,
    })


def literal_prediction(order, first_length):
    first = w020.flatten(w020.literal_columns(range(first_length), order))
    third_columns = w020.literal_columns(range(first_length + 2), order)
    third_indices = w020.flatten(third_columns)
    third_offsets = {source: offset for offset, source in enumerate(third_indices)}
    suffix_start = first_length - (2 * len(order) + 1)
    links = [(offset, third_offsets[index + 2]) for offset, index in enumerate(first)
             if index >= suffix_start]
    signed_columns = [[(index, 1 if index % 2 == 0 else -1) for index in col]
                      for col in third_columns]
    _, cuts = w020.literal_observation(signed_columns)
    return {"order": order, "links": links, "cuts": cuts}


def audit_disclosures(entries, order):
    first, second = [w020.flatten(w020.literal_columns(range(length), order))
                     for length in entries["all_links"]["lengths"]]
    width = len(order)
    all_links = [tuple(pair) for pair in entries["all_links"]["links"]]
    non_wrap = sorted(
        (pair for pair in all_links if first[pair[0]] // width == second[pair[1]] // width),
        key=lambda pair: first[pair[0]],
    )
    suffix_start = len(first) - (2 * width + 1)
    source_pairs = sorted((first[a], second[b]) for a, b in all_links)
    return (
        source_pairs == [(index, index + 1) for index in range(suffix_start, len(first))]
        and [tuple(pair) for pair in entries["non_wrap"]["links"]] == sorted(non_wrap)
        and [tuple(pair) for pair in entries["even_non_wrap"]["links"]] == sorted(non_wrap[::2])
    )


def grade_case(entry, fitted, held):
    assert entry["case"] == fitted["case"] == held["case"]
    survivors = fitted["survivors"]
    orders = [model["order"] for model in survivors]
    literal_orders = w020.literal_survivors(entry)
    replays = [literal_prediction(order, entry["lengths"][0]) for order in literal_orders]
    signatures = {json.dumps((model["links"], model["cuts"])) for model in survivors}
    return {
        "orders_scanned": fitted["scanned"],
        "surviving_orders": orders,
        "distinct_predictions": len(signatures),
        "training_links": len(entry["links"]),
        "literal_sieve_agrees": orders == literal_orders,
        "literal_predictions_agree": survivors == json.loads(json.dumps(replays)),
        "plant_survives": held["planted_order"] in orders,
        "scores": {name: w020.score(survivors, held["arms"][name]) for name in w020.ARMS},
    }


def grade():
    started = perf_counter()
    commitment_path = GENERATED / "commitment.json"
    commitment = w020.read(commitment_path)
    assert commitment["frozen"] == protocol_pins()
    disclosures, predictions, seals = {}, {}, {}
    for menu in MENUS:
        seal = w020.read(seal_path(menu))
        assert seal["training"] == commitment["training"][menu] == w020.pin(training_path(menu))
        assert seal["predictions"] == w020.pin(prediction_path(menu))
        disclosures[menu] = w020.read(training_path(menu))
        packet = w020.read(prediction_path(menu))
        assert packet["training"] == seal["training"]
        assert len(disclosures[menu]) == len(packet["cases"]) == len(w020.WIDTHS)
        predictions[menu] = packet["cases"]
        seals[menu] = seal

    regenerated, holdouts = build_packets()
    assert packet_digest(holdouts) == commitment["holdouts"]
    for menu in MENUS:
        assert packet_digest(regenerated[menu]) == commitment["training"][menu]
    holdout_path = GENERATED / "holdouts.json"
    w020.write(holdout_path, holdouts)
    assert w020.pin(holdout_path) == commitment["holdouts"]
    holdouts = w020.read(holdout_path)

    cases = []
    for index, held in enumerate(holdouts):
        entries = {menu: disclosures[menu][index] for menu in MENUS}
        width = entries["all_links"]["width"]
        order = held["planted_order"]
        positive = held["arms"]["positive"]
        cases.append({
            "case": held["case"], "width": width,
            "planted_order": order, "permuted_order": held["permuted_order"],
            "disclosure_audit_ok": audit_disclosures(entries, order),
            "positive_links": positive["links"], "positive_cuts": positive["cuts"],
            "menus": {menu: grade_case(entries[menu], predictions[menu][index], held)
                      for menu in MENUS},
        })

    counts = {
        menu: {arm: {metric: sum(case["menus"][menu]["scores"][arm][metric] for case in cases)
                     for metric in METRICS} for arm in w020.ARMS}
        for menu in MENUS
    }
    scanned = {menu: sum(case["menus"][menu]["orders_scanned"] for case in cases) for menu in MENUS}
    replay_ok = (
        all(total == ORDERS_PER_MENU for total in scanned.values())
        and all(case["disclosure_audit_ok"] for case in cases)
        and all(case["menus"][menu][check] for menu in MENUS for case in cases
                for check in ("literal_sieve_agrees", "literal_predictions_agree", "plant_survives"))
    )
    negatives_ok = {menu: all(counts[menu][arm]["pass"] <= 1 for arm in w020.ARMS[1:])
                    for menu in MENUS}
    all_link_control_ok = counts["all_links"]["positive"]["pass"] >= 6 and negatives_ok["all_links"]
    verdict = "UNCLEAR"
    if replay_ok and all_link_control_ok and negatives_ok["non_wrap"]:
        verdict = "SIGNAL" if counts["non_wrap"]["positive"]["pass"] >= 6 else "NOTHING"
    result = {
        "verdict": verdict,
        "literal_replay_ok": replay_ok,
        "all_link_control_ok": all_link_control_ok,
        "orders_scanned_per_sieve": scanned,
        "counts": counts,
        "cases": cases,
        "commitment": w020.pin(commitment_path),
        "pins": commitment,
        "prediction_seals": seals,
        "grade_seconds": perf_counter() - started,
    }
    w020.write(RESULT, result)
    print(json.dumps({"verdict": verdict, "counts": counts}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    stages.add_parser("generate")
    stages.add_parser("grade")
    training = stages.add_parser("train")
    training.add_argument("menu", choices=MENUS)
    args = parser.parse_args()

    GENERATED.mkdir(parents=True, exist_ok=True)
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    signal.alarm(CAP_SECONDS)
    if args.stage == "generate":
        generate()
    elif args.stage == "train":
        train(args.menu)
    else:
        grade()
    signal.alarm(0)
    print(f"{args.stage}: {perf_counter() - started:.6f} seconds")


if __name__ == "__main__":
    main()
