"""Measure the veto with a full synthetic anchor and reserved CPU."""

import argparse
import hashlib
import importlib.util
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fixtures313 import BULK, POSITIONS, RESULT, ROOT, WIDTH, encode, menu
from grade import audit_proof, audit_veto, metrics
from proofs import Proof, cells_of, census, cpu, dense, expire_at, replay, sparse, take, veto
from run import file_pin, load, save

module = importlib.util.spec_from_file_location("w313_stress", Path(__file__).with_name("stress.py"))
conditional = importlib.util.module_from_spec(module)
module.loader.exec_module(conditional)
DIRECTORY, SEEDS, probe = conditional.DIRECTORY, conditional.SEEDS, conditional.probe

OUTPUT = BULK / "supplied"
NOTE = ROOT / "notes/work/WORK_W313.md"


def freeze():
    tail = NOTE.read_text().split("### Follow-up — Supply full witnesses to isolate the veto\n", 1)[1]
    section = tail.strip().split("\n\n", 1)[0]
    save(RESULT / "supplied_protocol.json", {"fixed_sha256": hashlib.sha256(section.encode()).hexdigest(),
         "code": file_pin(Path(__file__)), "bank_seconds": 35, "total_seconds": 75, "max_pairs": 8})


def work(stem):
    packet = load(DIRECTORY / f"{stem}.input.json.gz")
    seed, arm = stem.split("-")
    answer = load(DIRECTORY / "evaluator" / f"{seed}.json.gz")
    label = answer["arms"][arm]
    planted_index = answer["index"]
    supplied_setting = answer["schedule"]
    key = answer["deck"] if label == "correct" else answer["alternative_deck"]
    bank = [tuple(tuple(row) for row in opener) for opener in packet["bank"]]
    crib, wire = bank[planted_index], packet["wire"]

    began = cpu()
    expire_at(began + 34.9)
    fits = census(bank, take(wire, WIDTH))
    if [i for i, ranks in enumerate(fits) if ranks] != [planted_index]:
        save(OUTPUT / f"{stem}.sealed.json.gz", {"state": "not sole", "fits": fits,
             "bank_cpu_seconds": cpu() - began, "total_cpu_seconds": cpu() - began})
        return
    setting = menu()[supplied_setting]
    assert supplied_setting in fits[planted_index]
    decoded = replay(crib, wire, key, setting)
    reference = {cell: p for cell, p in cells_of(decoded, WIDTH).items() if cell[1] < 48}
    target, records = dict(reference), []
    for rank in [supplied_setting, *[r for r in fits[planted_index] if r != supplied_setting]]:
        proof = Proof(crib, wire, menu()[rank], began + 34.9)
        projection = proof.project() if proof.is_open() else None
        if rank == supplied_setting:
            assert projection not in {"rank", "hall"}
            proof.key = key
        membership = ("feasible" if proof.key is not None else
                      "infeasible" if projection in {"rank", "hall"} else "unknown")
        proof.record["membership"] = membership
        if proof.key is not None:
            proof.record["key"] = proof.key
        agreed, _, _ = proof.classify(target)
        target = {cell: target[cell] for cell in agreed}
        records.append({"schedule": rank, "proof": proof.record})
    bank_cpu = cpu() - began
    expire_at(began + 73)
    counts, matches = probe(crib, wire, setting, key, target, min(cpu() + 2, began + 73))
    near = veto(crib, wire, target, began + 73, hint=key)
    shortcut = {(i, j) for row in matches for i, j, p in row["conflicts"]}
    untouched = {cell: p for cell, p in dense(near["forecast"]).items() if cell not in shortcut}
    save(OUTPUT / f"{stem}.sealed.json.gz", {"state": "legal", "reference": sparse(reference), "bank": sparse(target),
         "veto": near, "surviving": sparse(untouched), "probe_counts": counts, "probe_pairs": matches,
         "bank_cpu_seconds": bank_cpu, "total_cpu_seconds": cpu() - began, "records": records})
    assert cpu() - began < 75


def run():
    OUTPUT.mkdir(exist_ok=True)
    viable = [seed for seed in SEEDS if not (DIRECTORY / f"{seed}.unavailable.json").exists()][:8]
    stems = [f"{seed}-{arm}" for seed in viable for arm in "ab"]
    for stem in stems:
        assert (DIRECTORY / f"{stem}.veto.sealed.json.gz").exists()

    def call(stem):
        if not (OUTPUT / f"{stem}.sealed.json.gz").exists():
            subprocess.run([sys.executable, "-B", __file__, "worker", "--stem", stem], check=True)
        print(f"{stem} supplied-key diagnostic sealed", flush=True)

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(call, stems))


def score():
    expire_at(0)
    stems = sorted(OUTPUT.glob("*.sealed.json.gz"))
    rows = []
    for path in stems:
        result = load(path)
        stem = path.name.split(".", 1)[0]
        seed, arm = stem.split("-")
        answer = load(DIRECTORY / "evaluator" / f"{seed}.json.gz")
        label = answer["arms"][arm]
        row = {"stem": stem, "role": label, "state": result["state"], "seal": file_pin(path),
               "bank_cpu_seconds": result["bank_cpu_seconds"], "total_cpu_seconds": result["total_cpu_seconds"]}
        if result["state"] == "legal":
            packet = load(DIRECTORY / f"{stem}.input.json.gz")
            crib = tuple(tuple(body) for body in packet["bank"][answer["index"]])
            body, wire = encode(answer["bodies"]), packet["wire"]
            counts, targets = Counter(), dense(result["reference"])
            for record in result["records"]:
                proof = record["proof"]
                audit_proof(crib, wire, menu()[record["schedule"]], proof, counts)
                if proof["membership"] != "infeasible":
                    assert set(dense(proof["agree"])) | set(dense(proof["conflicts"])) | set(dense(proof["unresolved"])) == set(targets)
                    targets = dense(proof["agree"])
            assert targets == dense(result["bank"])
            audit_veto(crib, wire, result["veto"], targets, counts, POSITIONS)
            key = answer["deck"] if label == "correct" else answer["alternative_deck"]
            pcounts, all_matches = probe(crib, wire, menu()[answer["schedule"]], key, targets, float("inf"))
            assert all_matches == result["probe_pairs"] and pcounts == result["probe_counts"]
            shortcut = {(i, j) for match in all_matches for i, j, _ in match["conflicts"]}
            witnessed, open_cells, survivors = (dense(result["veto"][k]) for k in ("witness", "unclosed", "forecast"))
            assert dense(result["surviving"]) == {cell: p for cell, p in survivors.items() if cell not in shortcut}
            assert not (shortcut & set(survivors))
            row.update(bank=metrics(result["bank"], body), veto=metrics(result["surviving"], body),
                       witness=metrics(sparse(witnessed), body),
                       probe_witness=metrics(sparse({cell: targets[cell] for cell in shortcut}), body),
                       probe_added_checks=len(shortcut & set(open_cells)),
                       unclosed=metrics(sparse({cell: p for cell, p in open_cells.items() if cell not in shortcut}), body),
                       audit=counts)
            assert row["veto"]["wrong"] == 0
        rows.append(row)
    save(RESULT / "supplied.json", {"rows": rows})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "run", "score", "worker"))
    parser.add_argument("--stem")
    args = parser.parse_args()
    if args.stage == "worker":
        work(args.stem)
    else:
        {"freeze": freeze, "run": run, "score": score}[args.stage]()


if __name__ == "__main__":
    main()
