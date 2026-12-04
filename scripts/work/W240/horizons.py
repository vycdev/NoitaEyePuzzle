#!/usr/bin/env python3
"""Extend the confirmed training ambiguities without using held source letters."""

import argparse
import json
import signal
import subprocess
import sys
import time
from collections import Counter

from source import ROOT, model
from engine import BULK, RESULT, action_menu, encode
from exact import Continuation, NodeCap
from run import file_pin, load, save
from stress import bounded, budget_used
from study import CAP, CpuCap, packet_path, pin_note

import oracle


HORIZONS = (32, 40, 64, "full")
LIMIT = 5_000


def prepare_input(path):
    prefix = load(path / "prefix.json.gz")
    score = load(path / "score.json")
    # This evaluator extracts glyphs; they are the only withheld cells in the solver file.
    wire = load(path / "answers.json.gz")["wire"]
    exact = load(path / "exact.sealed.json.gz")
    old_wrong = load(path / "exact.library.json.gz")
    truth = score["truth_index"]
    planted = score["planted_index"]
    cribs = prefix["bank"][truth]
    plant_record = next(row for row in exact["memberships"] if row["member"] == truth and row["index"] == planted)
    control = {
        "cribs": cribs, "schedules": {str(planted): plant_record["state"]},
        "keys": ({str(planted): plant_record["physical_witness"]["deck"]}
                 if plant_record["state"] == "feasible" else {}),
    }
    candidates = [control]
    for row in old_wrong:
        panel, boundary, tail = row["panel"], row["boundary"], row["tail"]
        rows = cribs.copy()
        rows[panel] = rows[panel][:boundary] + tail
        witness = row.get("witness")
        candidates.append({
            "cribs": rows, "schedules": row["schedule_states"],
            "keys": {str(witness["index"]): witness["deck"]} if witness else {},
        })
    candidates = sorted(enumerate(candidates), key=lambda item: tuple(item[1]["cribs"]))
    input_path = path / "horizons.cipher-only.json.gz"
    save(input_path, {"wire": wire, "candidates": [candidate for _, candidate in candidates]})
    return next(i for i, (original, _) in enumerate(candidates) if original == 0), input_path


def direct_key(instance, key):
    if key is None:
        return None
    decoded = [
        oracle.decode_toy(row, extra, instance.schedule, key, instance.n)
        for row, extra in zip(instance.cribs, instance.following)
    ]
    if any(len(row) != len(extra) for row, extra in zip(decoded, instance.following)):
        return None
    bindings = {glyph: slot for slot, glyph in enumerate(key)}
    return instance.replay((bindings, decoded), None)


def probe(instance, previous):
    warm = direct_key(instance, previous)
    if warm is not None:
        return "feasible", warm
    try:
        witness = instance.positions(None, LIMIT)
        if witness is not None:
            return "feasible", instance.replay(witness, None)
    except NodeCap:
        primary_exhausted = False
    else:
        primary_exhausted = True
    try:
        audited = instance.physical(None, LIMIT)
    except NodeCap:
        return "unknown", None
    if audited is not None:
        assert not primary_exhausted
        return "feasible", instance.replay(audited, None)
    return ("infeasible" if primary_exhausted else "unknown"), None


def solve(path, inventory, begin):
    observed = load(path)
    alphabet, menu = model.ALPHABETS[inventory], action_menu(inventory)
    wire = observed["wire"]
    prefix = [row[:model.CRIB] for row in wire]
    size, n = model.SIZE, len(alphabet)
    records = []
    for candidate in observed["candidates"]:
        codes = encode(candidate["cribs"], alphabet)
        memberships = []
        for index_string, initial in candidate["schedules"].items():
            index = int(index_string)
            settings = {32: initial}
            witness = None
            previous = candidate["keys"].get(index_string)
            stats = Counter()
            rejected = initial == "infeasible"
            for horizon in HORIZONS[1:]:
                if rejected:
                    settings[horizon] = "infeasible"
                    continue
                if time.process_time() - begin >= 10:
                    settings[horizon] = "unknown"
                    continue
                end = len(max(wire, key=len)) if horizon == "full" else horizon
                following = [row[model.CRIB:end] for row in wire]
                instance = Continuation(codes, prefix, following, menu[index], size, n)
                state, trial = probe(instance, previous)
                stats.update(instance.stats)
                settings[horizon] = state
                if state == "feasible":
                    assert trial is not None
                    for earlier in HORIZONS[:HORIZONS.index(horizon)]:
                        assert settings[earlier] != "infeasible"
                        settings[earlier] = "feasible"
                    witness = {"horizon": horizon, **trial}
                    previous = trial["deck"]
                rejected = state == "infeasible"
            memberships.append({"index": index, "states": {str(k): v for k, v in settings.items()},
                                "latest_witness": witness, "stats": stats})
        records.append(memberships)
    return records


def packet(path, inventory, seed):
    begin = time.process_time()
    control, input_path = prepare_input(path)
    records = solve(input_path, inventory, begin)
    seal = path / "horizons.sealed.json.gz"
    save(seal, {"input": file_pin(input_path), "candidates": records})
    answers = load(path / "answers.json.gz")
    observed = load(input_path)
    menu, alphabet = action_menu(inventory), model.ALPHABETS[inventory]
    expected = encode(answers["bodies"], alphabet)
    assert all(
        oracle.trace(row, answers["deck"], answers["schedule"])[0] == wire
        for row, wire in zip(expected, observed["wire"])
    )
    totals = {str(horizon): Counter() for horizon in HORIZONS}
    for i, memberships in enumerate(records):
        labels = []
        for label in totals:
            possible = {item["states"][label] for item in memberships}
            verdict = "feasible" if "feasible" in possible else "unknown" if "unknown" in possible else "infeasible"
            labels.append(verdict)
            if i != control:
                totals[label][verdict] += 1
        if i == control:
            assert "infeasible" not in labels
        codes = encode(observed["candidates"][i]["cribs"], alphabet)
        for item in memberships:
            witness = item["latest_witness"]
            if witness and witness["horizon"] == "full":
                assert item["states"]["full"] == "feasible"
                item["full_letter_agreement"] = sum(
                    a == b for crib, following, actual in zip(codes, witness["plaintext"], expected)
                    for a, b in zip(list(crib) + following, actual)
                )
                assert i == control or item["full_letter_agreement"] < sum(model.LENGTHS)
                for crib, continuation, wire in zip(codes, witness["plaintext"], observed["wire"]):
                    assert oracle.trace(list(crib) + continuation, witness["deck"], menu[item["index"]])[0] == wire
    return {
        "seed": seed, "inventory": inventory, "wrong_openers": len(records) - 1,
        "by_horizon": totals, "control": records[control][0]["states"],
        "memberships": [[{
            "index": item["index"], "states": item["states"], "stats": item["stats"],
            "full_letter_agreement": item.get("full_letter_agreement"),
        } for item in memberships] for memberships in records],
        "control_index": control, "seal": file_pin(seal), "cipher_only_input": file_pin(input_path),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", nargs=2)
    args = parser.parse_args()
    directory = BULK / "primary"
    if args.packet:
        inventory, seed = args.packet[0], int(args.packet[1])
        path = packet_path(directory, inventory, seed)
        extra_budget = load(path / "two_branches.time.json")["cpu_seconds"]
        limit = min(12, CAP - budget_used(path) - extra_budget)
        try:
            bounded(path, "horizons", lambda: packet(path, inventory, seed), limit)
        except CpuCap:
            sys.exit(124)
    else:
        scopes = load(RESULT / "library.json")["packets"]
        targeted = [(r["inventory"], r["seed"]) for r in scopes if r["full_library_surviving_tails"]]
        assert len(targeted) == 4 and sum(r["full_library_surviving_tails"] for r in scopes) == 18
        summaries = []
        for inventory, seed in targeted:
            path = packet_path(directory, inventory, seed)
            command = [sys.executable, "-B", __file__, "--packet", inventory, str(seed)]
            report = subprocess.run(command)
            if report.returncode in (124, -signal.SIGXCPU):
                row = {"seed": seed, "inventory": inventory, "state": "CPU cap"}
            else:
                report.check_returncode()
                row = load(path / "horizons.score.json")
            summaries.append(row)
            print(seed, row.get("by_horizon", row.get("state")), flush=True)
        save(RESULT / "horizons.json", {
            "packets": summaries,
            "fixed_test_sha256": pin_note(
                "### Follow-up 6 — Extend feasible wrong openers using ciphertext alone\n",
                "\n<!-- End of Follow-up 6 protocol. -->",
            ),
            "code": file_pin(ROOT / "scripts/work/W240/horizons.py"),
        })
        print(json.dumps({"packets": len(summaries)}), flush=True)


if __name__ == "__main__":
    main()
