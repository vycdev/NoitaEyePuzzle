"""Single-threaded workers for the practice puzzle."""
from collections import Counter
import ctypes
from hashlib import sha256
import os
from pathlib import Path
import random
import struct
import sys
from time import process_time

from ft1578_runtime import ROOT, awake, read, write


def preflight(packet, root, answer, dest):
    from sc1409_replay_sat import FALSE
    from wt1694_solver import solver_for, stock

    class DigestSink:
        def __init__(self, downstream=None):
            self.hash = sha256()
            self.downstream = downstream

        def add_clause(self, clause):
            self.hash.update(struct.pack(f"<{len(clause) + 1}i", *clause, 0))
            if self.downstream is not None:
                self.downstream.add_clause(clause)

    case = stock.load_case(packet)
    data = read(root)
    variant = "stock" if case.n == 43 else "compact"
    first = DigestSink()
    started = process_time()
    initial = stock.build(first, case, data, variant)
    counts = initial.formula.counts()
    digest = first.hash.hexdigest()
    del initial
    with solver_for(variant) as solver:
        original = solver.add_clause
        second = DigestSink()
        def counted(clause):
            second.add_clause(clause)
            return original(clause)
        solver.add_clause = counted
        model = stock.build(solver, case, data, variant)
        assert model.formula.counts() == counts
        assert second.hash.hexdigest() == digest
        solver.add_clause = original
        out = dict(counts=counts, cnf_sha256=digest, repeat_hash_exact=True,
                   no_copy_ties="copy_ties" not in model.formula.family_counts())
        assert out["no_copy_ties"]
        if answer != "-":
            truth = read(answer)
            assert len(stock.replay(case.packet(), truth)) == 1027
            given = stock.assumptions(model, truth)
            assert FALSE not in given and solver.solve(assumptions=given)
            witness, _ = stock.extract(model, solver, "eager")
            assert witness == truth
            out.update(planted="SAT", messages=9, positions=1027)
    write(dest, dict(out, formula_rebuild_and_replay_cpu_seconds=process_time() - started))


def suffix(packet, null, output):
    from wt1694_solver import archived_functions, stock

    old = ROOT / "results/wholetext57_1694_20261123"
    freeze = read(old / "FREEZE.json")["regenerate_suffix"]
    prior = read(old / "STAGE0.json")["suffix"]
    scope = dict(random=random, Counter=Counter, FRACTIONS={"7_8": (7, 8)})
    archived_functions("cr1413_common.py", {"prefix_lengths"}, scope)
    archived_functions("cr1413_prepare.py", {"matched_null"}, scope)
    source, control = map(stock.load_case, (packet, null))
    cuts = scope["prefix_lengths"](list(map(len, source.crib)), "7_8")
    geometry = read(ROOT / prior["geometry"]["path"])
    protected = {tuple(cell) for pair in geometry["S3"]["fixed_background"] for cell in pair}
    assert cuts == freeze["cuts"] and sum(cuts) == 899
    assert len(protected) == freeze["protected"]
    expected_crib = [row[:cut] + [None] * (len(row) - cut)
                     for row, cut in zip(source.crib, cuts, strict=True)]
    assert control.crib == expected_crib and source.readers == control.readers
    masked = [[-1 if x is None else x for x in row] for row in control.crib]
    ciphertext, details = scope["matched_null"](source.ciphertext, masked, protected, freeze["seed"])
    assert ciphertext == control.ciphertext and details == prior["shuffle_by_message"]
    write(output, dict(seed=freeze["seed"], cuts=cuts, supplied=899, protected=len(protected),
                       changed=sum(row["changed"] for row in details), recipe_replay="EXACT"))


def allowed(*paths):
    from wt1694_solver import limit_search_reads

    normalized = [Path(path) for path in paths]
    limit_search_reads([*normalized, *(p.with_suffix(p.suffix + ".tmp") for p in normalized)])


def audit(output):
    from rr1697_audit import audit as compare

    allowed(output)
    write(output, compare())


def smooth(packet, soft, output):
    from wt1694_solver import smooth as fit, stock

    allowed(packet, soft, output)
    started = awake()
    info = fit(stock.load_case(packet), soft)
    write(output, dict(awake_seconds=awake() - started, **info))


def sound(packet, soft, output, shard):
    import numpy as np
    from rr1697_rank import FilteredRanking
    from rr1697_windows import SOUND_ROW_SECONDS, sound_row
    from wt1694_solver import stock

    allowed(packet, soft, output)
    case = stock.load_case(packet)
    with np.load(soft, allow_pickle=False) as data:
        probabilities = data["moves"].copy()
    ranker = FilteredRanking()
    results = {}
    for x in [x for x in range(case.a) if x not in case.moves][int(shard)::2]:
        results[x] = sound_row(case, x, probabilities[x], ranker, awake() + SOUND_ROW_SECONDS)
        write(output, dict(status="CHECKING", rows=results))
    write(output, dict(status="DONE", rows=results))


def release(packet, sound_path, output, shard):
    from rr1697_windows import RELEASE_ROW_SECONDS, release_row
    from wt1694_solver import stock

    allowed(packet, sound_path, output)
    case, sound_results = stock.load_case(packet), read(sound_path)
    rankings = [sound_results[str(x)]["ranking"] if x not in case.moves else [case.moves[x]]
                for x in range(case.a)]
    results = {}
    for x in [x for x in range(case.a) if x not in case.moves][int(shard)::2]:
        results[x] = release_row(case, x, sound_results[str(x)]["windows"], rankings,
                                 awake() + RELEASE_ROW_SECONDS)
        write(output, dict(status="CHECKING", rows=results))
    write(output, dict(status="DONE", rows=results))


def grade(packet, soft, filtered, answer, output):
    import numpy as np
    from rr1697_rank import FilteredRanking
    from rr1697_windows import contains_pattern, prefix_replay
    from wt1694_solver import stock

    allowed(packet, soft, filtered, *([] if answer == "-" else [answer]), output)
    case = stock.load_case(packet)
    result = read(filtered)
    sound_rows, releases = result["sound"], result["release"]
    with np.load(soft, allow_pickle=False) as data:
        q, probs = data["q"].tolist(), data["moves"].copy()
    original = [sound_rows[str(x)]["old_first"] if x not in case.moves else case.moves[x]
                for x in range(case.a)]
    first = [sound_rows[str(x)]["ranking"][0] if x not in case.moves else case.moves[x]
             for x in range(case.a)] if all(row["ranking"] for row in sound_rows.values()) else None
    details = dict(old_first=prefix_replay(case, q, original),
                   filtered_first=prefix_replay(case, q, first) if first is not None else None)
    if answer != "-":
        truth = read(answer)
        native = FilteredRanking()
        grades = {}
        for x, row in sound_rows.items():
            letter = int(x)
            target = truth["T"][letter]
            old, _ = native.row(case, letter, probs[letter], [], 1, target=target)
            new, survivors = native.row(case, letter, probs[letter], row["patterns"], 1, target=target)
            assert row["survivors"] == survivors
            ban = contains_pattern(target, row["patterns"])
            assert ban == (new == 0)
            assert old > 0
            level = releases[x]["level"]
            grades[x] = dict(original_rank=old, filtered_rank=new, refuted=ban, start_level=level,
                             reachable=new > 0 and (level is None or new <= level))
        details["plant"] = grades
        details["refuted_planted_rows"] = [int(x) for x, row in grades.items() if row["refuted"]]
    write(output, details)


def search(packet, root, soft, filtered, output, deadline, parent):
    from rr1697_search import search as with_prechecks
    from wt1694_solver import stock

    allowed(packet, root, soft, filtered, output)
    case = stock.load_case(packet)
    with_prechecks(case, read(root), "stock" if case.n == 43 else "compact",
                   soft, read(filtered), Path(output), float(deadline), int(parent))


def main():
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    action, *args = sys.argv[1:]
    if action == "compile":
        os.execvp("clang++", ["clang++", "-O3", "-std=c++17", "-dynamiclib", *args])
    dispatch = dict(preflight=preflight, suffix=suffix, audit=audit, smooth=smooth,
                    sound=sound, release=release, grade=grade, search=search)
    dispatch[action](*args)


if __name__ == "__main__":
    main()
