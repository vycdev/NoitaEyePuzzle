"""Public controls for the optional unknown-H triangle; no target data fitting."""
import argparse
from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import time

import infaro_sat_staged_20261024 as cp
import infaro_joint_test_20261024 as old


def run(tag, seconds):
    # Independent exhaustive physical oracle for two branches sharing only their
    # second action. Four outputs over n=3 give 81 possible public packets.
    spans = [("toy", "a", 1, "b", 1, 2)]
    possible = set()
    physical = 0
    for h in itertools.permutations(range(3)):
        for deck in itertools.permutations(range(3)):
            for bank in itertools.combinations(range(3), 2):
                if old.action(h, bank[0])[0] == old.action(h, bank[1])[0]:
                    continue
                for q0, q1, tail in itertools.product(bank, repeat=3):
                    seqs = []
                    for first in (q0, q1):
                        d = deck
                        seq = []
                        for q in (first, tail):
                            d = old.comp(d, old.action(h, q))
                            seq.append(d[0])
                        seqs.append(tuple(seq))
                    possible.add(seqs[0]+seqs[1])
                    physical += 1
    # Include one-action banks (read-site injectivity is vacuous).
    for h in itertools.permutations(range(3)):
        for deck in itertools.permutations(range(3)):
            for q in range(3):
                d = old.comp(deck, old.action(h, q))
                d2 = old.comp(d, old.action(h, q))
                possible.add((d[0], d2[0], d[0], d2[0]))
                physical += 1
    rows = []
    for packet in itertools.product(range(3), repeat=4):
        vals = {"a": list(packet[:2]), "b": list(packet[2:])}
        built = cp.build(vals, spans, n=3, capacity=2, general=True)
        row, solver = cp.solve(built, min(2, seconds), tag+"_toy", workers=1)
        assert (row["verdict"] == "SAT") == (packet in possible), packet
        if row["verdict"] == "SAT":
            cp.replay_public(vals, built, solver, n=3, general=True)
        rows.append({"outputs": packet, "verdict": row["verdict"]})
    cp.put(tag+"_TOY.json", {"status": "PASS", "packets": len(rows),
        "physical_cases": physical, "possible": len(possible), "results": rows})
    # Full83 geometry: the shuffle and artificial action words are supplied;
    # the normalized reset deck remains unknown. This is semantic validation,
    # explicitly NOT practical unsupervised unknown-H recovery capability.
    rng = random.Random(2026102457)
    h = tuple(rng.sample(range(83), 83))
    values, words, deck, _ = old.public_packet(2026102458, alphabet=5, shuffle=h)
    vals = cp.truncate(values, cp.spans_for("triangle"))
    shift = min(q for name, seq in words.items() for q in seq[1:])
    normalized_h = old.action(h, shift)
    normalized_words = {name: [(q-shift) % 83 for q in seq] for name, seq in words.items()}
    built = cp.build(vals, cp.spans_for("triangle"), general=True,
                     shuffle=normalized_h, words=normalized_words)
    row, solver = cp.solve(built, seconds, tag+"_PUBLIC83")
    if row["verdict"] == "SAT":
        row.update(cp.replay_public(vals, built, solver, general=True))
    row.update(public_shuffle_supplied=True, public_words_supplied=True,
               public_reset_deck_supplied=False, public_seed=2026102458)
    cp.put(tag+"_PUBLIC83.json", row)
    cp.put(tag+".json", {"status": "PASS" if row["verdict"] == "SAT" else "INCOMPLETE",
        "tiny_oracle": "PASS", "public83": row["verdict"],
        "no_original_key_gate_credit": True})


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--seconds", type=float, default=60)
    ap.add_argument("--outer", type=float, default=240)
    ap.add_argument("--child", action="store_true")
    args = ap.parse_args()
    cp.guard(5)
    if not args.child:
        t, started = time.monotonic(), cp.utc()
        command = [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--child"]
        cp.put(args.tag+"_START.json", {"utc": started, "source": cp.digest(__file__),
            "cp_source": cp.digest(cp.__file__), "command": command,
            "outer_seconds": args.outer, "solver_seconds_each": args.seconds})
        try:
            code = subprocess.run(command, timeout=args.outer, cwd=cp.ROOT, check=False).returncode
        except subprocess.TimeoutExpired:
            code = 124
        cp.put(args.tag+"_END.json", {"start": started, "end": cp.utc(), "exit_code": code,
            "wall_seconds": time.monotonic()-t})
        raise SystemExit(code)
    run(args.tag, args.seconds)


if __name__ == "__main__":
    main()
