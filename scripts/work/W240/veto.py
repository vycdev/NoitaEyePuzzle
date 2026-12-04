#!/usr/bin/env python3
"""Use withheld glyphs to veto fresh bank members with no legal extension."""

import argparse
import json
import signal
import subprocess
import sys
import time
from collections import Counter

from source import ROOT, model
from engine import BULK, RESULT, action_menu, encode
from closest import ARMS, SEEDS
from exact import Continuation
from horizons import probe
from run import file_pin, load, save
from stress import bounded
from study import CpuCap, packet_path, pin_note


def train_states(prefix, answer, fits):
    truth = answer["truth_index"]
    indicators = {}
    for arm, members in prefix["groups"].items():
        legal = [i for i in members if fits[i]]
        assert truth in legal
        indicators[arm] = {
            "sole_true": legal == [truth], "absent_count": len(legal) - 1,
            "sole_impostor": len(legal) == 2,
        }
    return indicators


def capped_training(path, inventory, seed):
    prefix, answer, frozen = (
        load(path / file) for file in ("prefix.json.gz", "answers.json.gz", "fitted.sealed.json.gz")
    )
    return {
        "seed": seed, "inventory": inventory, "state": "fresh paired continuation cap",
        "training": train_states(prefix, answer, frozen["fits"]["shared"]),
        "training_seal": file_pin(path / "fitted.sealed.json.gz"),
    }


def run_packet(path, inventory, seed):
    began = time.process_time()
    prefix_path = path / "prefix.json.gz"
    fit_path = path / "fitted.sealed.json.gz"
    hold_path = path / "hold-cipher.json.gz"
    prefix, frozen, hold = (load(file) for file in (prefix_path, fit_path, hold_path))
    assert frozen["prefix"] == file_pin(prefix_path)
    fits = frozen["fits"]["shared"]
    menu, alphabet = action_menu(inventory), model.ALPHABETS[inventory]
    stats = Counter()
    tested = []
    for i, member in enumerate(prefix["bank"]):
        codes = encode(member, alphabet)
        settings = []
        for index in fits[i]:
            if time.process_time() - began >= 8:
                status, witness = "unknown", None
            else:
                candidate = Continuation(
                    codes, prefix["wire"], hold["wire"], menu[index], model.SIZE, len(alphabet)
                )
                status, witness = probe(candidate, None)
                stats.update(candidate.stats)
            settings.append({"index": index, "status": status, "witness": witness})
        tested.append(settings)
    sealed = path / "veto.sealed.json.gz"
    save(sealed, {"training": file_pin(fit_path), "hold": file_pin(hold_path), "tested": tested})

    answer = load(path / "answers.json.gz")
    truth = answer["truth_index"]
    states = []
    for settings in tested:
        statuses = {row["status"] for row in settings}
        state = "absent"
        if "feasible" in statuses:
            state = "feasible"
        elif "unknown" in statuses:
            state = "unknown"
        states.append(state)
    assert states[truth] != "absent"
    results = {}
    for arm in ARMS:
        group = prefix["groups"][arm]
        verified = [i for i in group if states[i] == "feasible"]
        uncertainty = [i for i in group if states[i] == "unknown"]
        valid_impostors = [i for i in verified if i != truth]
        unknown_impostors = [i for i in uncertainty if i != truth]
        pre = [i for i in group if i != truth and fits[i]]
        results[arm] = {
            "sole_true_verified": verified == [truth] and not uncertainty,
            "truth_present_verified": truth in verified,
            "absent_empty_proved": not valid_impostors and not unknown_impostors,
            "sole_impostor_verified": len(valid_impostors) == 1 and not unknown_impostors,
            "verified_impostors": len(valid_impostors), "unknown_impostors": len(unknown_impostors),
            "training_singleton_state": states[pre[0]] if len(pre) == 1 else None,
        }
    return {
        "seed": seed, "inventory": inventory, "training": train_states(prefix, answer, fits),
        "paired_arms": results, "states": Counter(row["status"] for fits in tested for row in fits),
        "stats": stats, "seal": file_pin(sealed),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", nargs=2)
    args = parser.parse_args()
    directory = BULK / "closest"
    if args.packet:
        inventory, seed = args.packet[0], int(args.packet[1])
        path = packet_path(directory, inventory, seed)
        try:
            bounded(path, "veto", lambda: run_packet(path, inventory, seed), 10)
        except CpuCap:
            sys.exit(124)
    else:
        rows = []
        for inventory, seeds in SEEDS.items():
            for seed in seeds:
                path = packet_path(directory, inventory, seed)
                if (path / "cap.json").exists():
                    row = capped_training(path, inventory, seed)
                else:
                    command = [sys.executable, "-B", __file__, "--packet", inventory, str(seed)]
                    completed = subprocess.run(command)
                    if completed.returncode in (124, -signal.SIGXCPU):
                        row = {**capped_training(path, inventory, seed), "state": "veto CPU cap"}
                    else:
                        completed.check_returncode()
                        row = load(path / "veto.score.json")
                rows.append(row)
                print(seed, row.get("paired_arms", row.get("state")), flush=True)
        save(RESULT / "veto.json", {
            "packets": rows,
            "fixed_test_sha256": pin_note(
                "### Follow-up 8 — Veto fresh bank members with the next eight glyphs\n",
                "\n<!-- End of Follow-up 8 protocol. -->",
            ),
            "code": file_pin(ROOT / "scripts/work/W240/veto.py"),
        })
        print(json.dumps({"completed": sum("state" not in row for row in rows)}))


if __name__ == "__main__":
    main()
