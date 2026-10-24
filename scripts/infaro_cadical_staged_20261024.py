"""Independent industrial CDCL backend for the staged necessary-condition test.

Z3 is used only as a Boolean circuit compiler, NOT as the deciding solver.
The original immutable encoder is reused with the newly authorized deadline,
named stage geometry and a CNF compiler. CaDiCaL makes the feasibility decision.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import itertools
from pathlib import Path
import subprocess
import sys
import threading
import time

import infaro_sat_staged_20261024 as cp
import infaro_joint_test_20261024 as old
from pysat.formula import CNF
from pysat.solvers import Solver

ROOT, OUT, GEN = cp.ROOT, cp.OUT, cp.GEN


def compile_cnf(values, spans, tag, n=83, capacity=30, words=None, deck=None):
    cp.guard(30)
    old.DEADLINE = cp.DEADLINE
    old.START = time.monotonic()
    old.LOCAL = max(1, (cp.DEADLINE-datetime.now(timezone.utc)).total_seconds()-5)
    z3 = old.z3_api()
    t = time.monotonic()
    built = old.build(values, n=n, alphabet=capacity, spans=spans,
                      words=words, fixed_deck=deck)
    goal = z3.Goal()
    goal.add(*built[0].assertions())
    compiled = z3.Then(z3.With("simplify", blast_distinct=True), "propagate-values",
                       "card2bv", "bit-blast", "tseitin-cnf")(goal)
    assert len(compiled) == 1
    dimacs = compiled[0].dimacs()
    formula = CNF(from_string=dimacs)
    path = GEN / f"{tag}.cnf"
    path.write_text(dimacs, encoding="utf-8", newline="\n")
    return formula, {"frontend": built[4], "compile_seconds": time.monotonic()-t,
        "variables": formula.nv, "clauses": len(formula.clauses),
        "formula": {"path": path.relative_to(ROOT).as_posix(), **cp.digest(path)}}


def solve(formula, seconds, backend="cadical195", proof=False):
    cp.guard(seconds+5)
    t = time.monotonic()
    # Both solver interrupt and an outer process timeout are required. Timer is
    # best effort; only the parent process supplies the hard native-code cap.
    with Solver(name=backend, bootstrap_with=formula.clauses, with_proof=proof) as s:
        timer = threading.Timer(seconds, s.interrupt)
        timer.daemon = True
        timer.start()
        try:
            status = s.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        verdict = "TIMEOUT" if status is None else "SAT" if status else "UNSAT"
        row = {"verdict": verdict, "solver": backend, "solver_limit_seconds": seconds,
               "solve_wall_seconds": time.monotonic()-t, "statistics": s.accum_stats()}
        if status:
            # Verify a pure CNF witness, never translate its bits to an Eye key,
            # reset deck, plaintext letters or complete action history.
            model = set(s.get_model())
            assert all(any(x in model for x in clause) for clause in formula.clauses)
            row["all_cnf_clauses_witness_checked"] = True
        if status is False and proof:
            p = s.get_proof()
            row["proof_lines"] = len(p)
        return row


def tiny(tag, seconds):
    # Independent physical enumeration, one three-output word, five slots,
    # every two-cut bank with distinct read sites, all decks and all words.
    n = 5
    h = old.faro(n)
    possible = set()
    for cuts in itertools.combinations(range(n), 2):
        if old.action(h, cuts[0])[0] == old.action(h, cuts[1])[0]:
            continue
        if any(old.action(h, q)[0] == 0 for q in cuts):
            continue  # same premise as historical fixed-in encoder
        for deck in itertools.permutations(range(n)):
            for word in itertools.product(cuts, repeat=3):
                d, out = deck, []
                for q in word:
                    d = old.comp(d, old.action(h, q))
                    out.append(d[0])
                possible.add(tuple(out))
    results = []
    for seq in itertools.product(range(n), repeat=3):
        vals = {"toy": list(seq)}
        f, enc = compile_cnf(vals, [], f"{tag}_toy", n=5, capacity=2)
        sat = solve(f, seconds)
        assert (sat["verdict"] == "SAT") == (seq in possible)
        built = cp.build(vals, [], n=5, capacity=2)
        row, s = cp.solve(built, seconds, f"{tag}_cp_toy", workers=1)
        assert row["verdict"] == sat["verdict"]
        if row["verdict"] == "SAT":
            cp.replay_public(vals, built, s, n=5)
        results.append({"outputs": seq, "verdict": row["verdict"]})
    cp.put(tag+".json", {"status": "PASS", "physical_possible": len(possible),
        "packets": len(results), "every_physical_deck_bank_word_enumerated": True,
        "both_CP_and_CaDiCaL_agree_with_oracle": True, "results": results})


def run(args):
    if args.mode == "tiny":
        tiny(args.tag, args.seconds)
        return
    spans = cp.spans_for(args.stage)
    if args.mode == "public":
        values, words, deck, _ = cp.public_data(2026102451)
        vals = cp.truncate(values, spans)
    else:
        vals, words, deck = cp.target_values(args.stage), None, None
    if not args.words:
        words = None
    if not args.deck:
        deck = None
    formula, enc = compile_cnf(vals, spans, args.tag, words=words, deck=deck)
    # Write compilation receipt before entering any native solve.
    cp.put(args.tag+"_COMPILED.json", {"utc": cp.utc(), **enc})
    result = solve(formula, args.seconds, args.backend)
    result.update(encoding=enc, stage=args.stage, maps=cp.STAGES[args.stage],
                  source=cp.digest(__file__), public=args.mode == "public",
                  public_words_supplied=args.words, public_deck_supplied=args.deck,
                  original_key_gate="unchanged", no_semantic_target_key_extraction=True)
    cp.put(args.tag+".json", result)
    print(json.dumps({"tag": args.tag, "verdict": result["verdict"],
                      "compile_seconds": enc["compile_seconds"],
                      "solve_seconds": result["solve_wall_seconds"]}), flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["tiny", "public", "target"])
    ap.add_argument("--tag", required=True)
    ap.add_argument("--stage", choices=list(cp.STAGES), default="all")
    ap.add_argument("--seconds", type=float, default=60)
    ap.add_argument("--outer", type=float, default=180)
    ap.add_argument("--backend", default="cadical195")
    ap.add_argument("--words", action="store_true")
    ap.add_argument("--deck", action="store_true")
    ap.add_argument("--child", action="store_true")
    args = ap.parse_args()
    cp.guard(5)
    if args.mode == "target" and (args.words or args.deck):
        raise ValueError("No target supplied-word or fixed-deck mode")
    if not args.child:
        started, t = cp.utc(), time.monotonic()
        cap = min(args.outer, (cp.DEADLINE-datetime.now(timezone.utc)).total_seconds()-5)
        command = [sys.executable, str(Path(__file__).resolve()), *sys.argv[1:], "--child"]
        cp.put(args.tag+"_START.json", {"utc": started, "source": cp.digest(__file__),
            "cp_helper_source": cp.digest(cp.__file__), "old_encoder_source": cp.digest(old.__file__),
            "command": command, "outer_seconds": cap, "solver_seconds": args.seconds})
        try:
            code = subprocess.run(command, cwd=ROOT, timeout=cap, check=False).returncode
        except subprocess.TimeoutExpired:
            code = 124
        cp.put(args.tag+"_END.json", {"start": started, "end": cp.utc(),
            "wall_seconds": time.monotonic()-t, "exit_code": code,
            "verdict_if_missing_child_receipt": "TIMEOUT" if code == 124 else "ERROR"})
        raise SystemExit(code)
    run(args)


if __name__ == "__main__":
    main()
