"""Separated fresh clocked-deletion fixtures, parallel workers, seal and evaluation."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import random
import secrets
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LENGTHS = [115, 115] + [114] * 6


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def literal_encode(order, ranks, seed):
    out = [seed]
    for time, q in enumerate(ranks):
        pool = order[:]
        pool.remove(out[-1])
        out.append(pool[(q + time) % 82])
    return out


def literal_decode(order, body):
    ranks = []
    for time, emitted in enumerate(body[1:]):
        pool = order[:]
        pool.remove(body[time])
        if emitted not in pool:
            return None
        ranks.append((pool.index(emitted) - time) % 82)
    return ranks


def fixture(seed):
    rng = random.Random(seed)
    order = list(range(83))
    rng.shuffle(order)
    book = sorted(rng.sample(range(82), 27))
    reset = rng.randrange(83)
    header = [rng.choice(book) for _ in range(8)]
    plains = [header + [rng.choice(book) for _ in range(length - 1 - len(header))]
              for length in LENGTHS]
    held = header + [rng.choice(book) for _ in range(113 - len(header))]
    return {"seed": seed, "key": {"order": order, "rank_set": book},
            "plaintext_ranks": plains,
            "bodies": [literal_encode(order, p, reset) for p in plains],
            "withheld_ranks": held, "withheld": literal_encode(order, held, reset)}


def prepare(base, frozen_path, seeds):
    if base == ROOT or ROOT in base.parents:
        raise ValueError("Exchange must be outside repository")
    freeze = json.loads(frozen_path.read_bytes())
    for path, sha in freeze["source_sha256"].items():
        if digest(ROOT / path) != sha:
            raise ValueError("Frozen source changed: " + path)
    controls = json.loads((ROOT / "results/clocked_deletion_gate_v1/CONTROLS.json").read_bytes())
    if controls["status"] != "PASS_EXACT_TINY_CONTROLS":
        raise ValueError("Controls did not pass")
    base.mkdir(parents=True, exist_ok=False)
    public, private = base / "solver", base / "evaluator"
    public.mkdir()
    private.mkdir()
    shutil.copyfile(ROOT / "scripts/clocked_deletion.py", public / "worker.py")
    if seeds is None:
        seeds = [secrets.randbits(64) for _ in range(4)]
    if len(seeds) != 4 or len(set(seeds)) != 4:
        raise ValueError("Four distinct fresh seeds required")
    answers, inputs = {}, {}
    for i, seed in enumerate(seeds):
        name = f"p{i}"
        truth = fixture(seed)
        answers[name] = truth
        packet = {"schema": "synthetic-clocked-deletion-v1", "case": name,
                  "n": 83, "k": 27, "bodies": truth["bodies"]}
        path = public / (name + ".json")
        save(path, packet)
        inputs[path.name] = digest(path)
    save(private / "truth.json", answers)
    receipt = {"status": "PREPARED", "freeze_sha256": digest(frozen_path),
               "worker_sha256": digest(public / "worker.py"),
               "inputs_sha256": inputs, "truth_sha256": digest(private / "truth.json"),
               "isolation": "Minimal solver folder and separate evaluator folder outside repo; no historical answers exported. No OS permission barrier or technical blinding claim."}
    save(base / "PREPARED.json", receipt)
    print(json.dumps({"status": "PREPARED", "exchange": str(base), "inputs_sha256": inputs}))


def run_workers(base, deps):
    public = base / "solver"
    prepared = json.loads((base / "PREPARED.json").read_bytes())
    if digest(public / "worker.py") != prepared["worker_sha256"]:
        raise ValueError("Worker changed")
    if any((public / f"p{i}.result.json").exists() for i in range(4)):
        raise ValueError("Existing outputs; refusing restart")

    def run_one(i):
        name = f"p{i}"
        packet, target = public / (name + ".json"), public / (name + ".result.json")
        if digest(packet) != prepared["inputs_sha256"][packet.name]:
            raise ValueError("Packet changed")
        try:
            process = subprocess.run(
                [sys.executable, "worker.py", "solve", "--deps", str(deps.resolve()),
                 "--input", packet.name, "--output", target.name], cwd=public,
                capture_output=True, text=True, timeout=120,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            (public / (name + ".log")).write_text(process.stdout + process.stderr, encoding="utf-8")
            if process.returncode:
                raise RuntimeError("Worker nonzero exit")
        except (subprocess.TimeoutExpired, RuntimeError) as exc:
            if target.exists():
                raise RuntimeError("Failed worker left output; preserve for audit") from exc
            save(target, {"case": name, "input_sha256": digest(packet),
                          "status": "PROCESS_CAP_OR_ERROR", "key": None,
                          "uniqueness_status": "NOT_RUN", "unique": False,
                          "error_type": type(exc).__name__})
        result = json.loads(target.read_bytes())
        return {"case": name, "status": result["status"],
                "uniqueness_status": result["uniqueness_status"]}

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_one, i) for i in range(4)]
        print("FOUR_WORKERS_STARTED", flush=True)
        for future in as_completed(futures):
            print(json.dumps(future.result()), flush=True)


def seal(base):
    prepared = json.loads((base / "PREPARED.json").read_bytes())
    public = base / "solver"
    if digest(public / "worker.py") != prepared["worker_sha256"]:
        raise ValueError("Worker changed")
    for name, sha in prepared["inputs_sha256"].items():
        if digest(public / name) != sha:
            raise ValueError("Packet changed")
    outputs = {f"p{i}.result.json": digest(public / f"p{i}.result.json") for i in range(4)}
    save(base / "SEALED.json", {"status": "SEALED_BEFORE_ANSWER_READ", "outputs_sha256": outputs})
    print(json.dumps({"status": "SEALED", "outputs_sha256": outputs}))


def evaluate(base, output):
    # Do not load answers until every chosen output has matched the complete seal.
    sealed = json.loads((base / "SEALED.json").read_bytes())
    if set(sealed["outputs_sha256"]) != {f"p{i}.result.json" for i in range(4)}:
        raise ValueError("Incomplete seal")
    for name, sha in sealed["outputs_sha256"].items():
        if digest(base / "solver" / name) != sha:
            raise ValueError("Selected output changed")
    prepared = json.loads((base / "PREPARED.json").read_bytes())
    if digest(base / "evaluator/truth.json") != prepared["truth_sha256"]:
        raise ValueError("Truth changed")
    truth = json.loads((base / "evaluator/truth.json").read_bytes())
    rows = []
    for i in range(4):
        name = f"p{i}"
        target = truth[name]
        chosen = json.loads((base / "solver" / (name + ".result.json")).read_bytes())
        if chosen["input_sha256"] != prepared["inputs_sha256"][name + ".json"]:
            raise ValueError("Wrong input binding")
        key = chosen["key"]
        valid = False
        exact = key == target["key"]
        plain_exact = False
        correct = held_correct = 0
        if key is not None:
            order, book = key["order"], key["rank_set"]
            valid = sorted(order) == list(range(83)) and book == sorted(set(book)) and len(book) == 27 and set(book) <= set(range(82))
            if valid:
                decoded = [literal_decode(order, b) for b in target["bodies"]]
                valid = all(p is not None and set(p) <= set(book) for p in decoded)
                if valid:
                    valid = all(literal_encode(order, p, b[0]) == b for p, b in zip(decoded, target["bodies"]))
                    plain_exact = decoded == target["plaintext_ranks"]
                    correct = sum(a == b for p, q in zip(decoded, target["plaintext_ranks"]) for a, b in zip(p, q))
                    predicted = literal_encode(order, target["withheld_ranks"], target["withheld"][0])
                    held_correct = sum(a == b for a, b in zip(predicted[1:], target["withheld"][1:]))
        passed = (valid and exact and plain_exact and held_correct == 113
                  and chosen["status"] in ("OPTIMAL", "FEASIBLE")
                  and chosen["uniqueness_status"] == "INFEASIBLE" and chosen["unique"])
        rows.append({"case": name, "status": chosen["status"],
                     "uniqueness_status": chosen["uniqueness_status"], "valid_replay": valid,
                     "exact_key": exact, "numeric_plaintext_exact": plain_exact,
                     "correct_numeric_units": correct, "numeric_units": 906,
                     "withheld_correct": held_correct, "withheld_outputs": 113,
                     "passed": bool(passed),
                     "observed_labels": len(set(c for b in target["bodies"] for c in b)),
                     "observed_plaintext_ranks": len(set(q for p in target["plaintext_ranks"] for q in p))})
    passed = sum(r["passed"] for r in rows)
    result = {"status": "PASS_RECOVERY_GATE" if passed >= 3 else "FAIL_RECOVERY_GATE",
              "exact_unique_recoveries": passed, "cases": rows,
              "reproduction_seeds": [truth[f"p{i}"]["seed"] for i in range(4)],
              "inputs_sha256": prepared["inputs_sha256"],
              "outputs_sha256": sealed["outputs_sha256"], "truth_sha256": prepared["truth_sha256"],
              "decision": "Independent matched-null and prediction gate required; no automatic Eye run." if passed >= 3 else "Stop this solver version. No Eye run, new seeds, increased budget or tuning on this suite.",
              "limits": "Synthetic recovery of an order and rank-set, with only action-name renaming quotiented. Numeric units are not language. Mod101, markers and actual Eye content remain unexplained."}
    save(output, result)
    print(json.dumps({"status": result["status"], "exact_unique_recoveries": passed}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["prepare", "run", "seal", "evaluate"])
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--freeze", type=Path)
    parser.add_argument("--deps", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--seeds", type=int, nargs=4)
    args = parser.parse_args()
    base = args.base.resolve()
    if args.mode == "prepare":
        prepare(base, args.freeze, args.seeds)
    elif args.mode == "run":
        run_workers(base, args.deps)
    elif args.mode == "seal":
        seal(base)
    else:
        evaluate(base, args.output)


if __name__ == "__main__":
    main()
