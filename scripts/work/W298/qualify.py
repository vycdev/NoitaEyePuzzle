"""Exhaust tiny chart/phase/cut cases and exercise scoped RUP replay."""

from collections import Counter
import gzip
from itertools import pairwise, product
from random import Random

from audit import (
    binary, cut_options, direct_negative, emitted_segment, frames, full, physical_rules, replay_proof,
)
from benchmark import solve
from fixtures import GENERATED, MENU, PHASES, RESULTS, digest, dump, init, negative_word, prior, utc, w252
from models import branch_menu, branch_name, branch_rules, projection, projection_witness
from nonroot_proof import body as random_body
from proof_audit import root_unit_conflict
from split_reset import formula_hash
from time import process_time

TINY_LABELS = tuple(range(5))
TINY_PHASES = ((0,), PHASES, PHASES)


def tiny_packet(seed, plant):
    rng = Random(seed)
    generator = prior.w049()
    if not plant:
        return [random_body(rng) for _ in TINY_PHASES]
    chart = {0: 0, 1: 0, 2: 1, 3: 1, 4: 2}
    groups = [tuple(g for g in chart if chart[g] == c) for c in PHASES]
    phases = (0, rng.randrange(3), rng.randrange(3))
    bodies = []
    for phase in phases:
        # Distinct states from independently started traces can be joined by a real cut.
        for _ in range(1000):
            prefix = rng.choices(PHASES, k=phase)
            trace = generator.plant_trace(9, 0, rng) + generator.plant_trace(12, 0, rng)
            colors = prefix + trace
            if (2, 2) not in pairwise(colors):
                bodies.append(generator.draw_labels(colors, groups, rng))
                break
        else:
            raise ValueError("could not draw tiny no-double positive")
    return bodies


def support(tapes, chart, method, branch):
    for i, panel in enumerate(tapes):
        allowed = False
        for phase, triples in panel:
            if method == "baseline" and i == 1 and phase != branch.phase:
                continue
            if method == "two_phase" and i and phase != branch[i - 1]:
                continue
            if set(chart.values()) <= {0, -1}:
                counts = [sum(chart[g] == 0 for g in triple) for triple in triples]
                options = cut_options(counts)
            else:
                options = w252.literal_cut_options(triples, chart, 3)
            if method == "baseline" and i == 1:
                cut_half = [None] if branch.kind == "none" else [
                    cut for cut in range(1, len(triples))
                    if (2 * cut <= len(triples)) == (branch.kind == "early")]
                options = set(options).intersection(cut_half)
            allowed |= bool(options)
        if not allowed:
            return False
    return True


def qualify_cases(totals):
    binary_charts = [dict(enumerate((0, *tail))) for tail in product((0, -1), repeat=4)]
    full_charts = [dict(enumerate((0, *tail))) for tail in product(PHASES, repeat=4)
                   if set(tail) >= {1, 2}]
    for index in range(12):
        tapes = frames(tiny_packet(298001 + index, plant=index % 2 == 0), TINY_PHASES, trim=0)
        exact = prior.assemble(tapes, TINY_LABELS, classes=3, anchor=0)
        for method in MENU:
            model = projection(tapes, method, TINY_LABELS, 0)
            for branch in branch_menu(method):
                rules = branch_rules(model, method, branch)
                if rules != physical_rules(model, method, branch):
                    raise ValueError("tiny branch formula mismatch")
                with w252.Glucose42(bootstrap_with=[*model.clauses, *rules]) as kernel:
                    for chart in binary_charts:
                        expect = support(tapes, chart, method, branch)
                        if kernel.solve(assumptions=model.assumptions(chart)) != expect:
                            raise ValueError("projected tiny chart and exhaustive cuts disagree")
                        totals["binary_supplied_chart_checks"] += 1
                    expected = any(support(tapes, chart, method, branch) for chart in binary_charts)
                    if kernel.solve() != expected:
                        raise ValueError("projected tiny free chart and exhaustive cuts disagree")
                    totals["binary_free_chart_checks"] += 1
                    if expected:
                        binary(projection_witness(model, kernel.get_model(), method, branch, tapes),
                               tapes, method, branch, TINY_LABELS, 0)
                        totals["binary_literal_witnesses"] += 1

                with w252.Glucose42(bootstrap_with=[*exact.clauses, *branch_rules(exact, method, branch)]) as kernel:
                    expected = any(support(tapes, chart, method, branch) for chart in full_charts)
                    if kernel.solve() != expected:
                        raise ValueError("full tiny joint feasibility and exhaustive cuts disagree")
                    totals["full_free_chart_checks"] += 1
                    if expected:
                        full(exact.witness(kernel.get_model()), tapes, method, branch, TINY_LABELS, 0)
                        totals["full_literal_witnesses"] += 1


def qualify_gadgets(totals):
    for name, count in (("two_glyph", 2), ("four_glyph", 4)):
        word = negative_word(name, list(range(count)))
        tape = [word[i:i + 3] for i in range(0, len(word), 3)]
        bound = direct_negative(tape)
        if bound is None or bound["local_charts"] != 2**count:
            raise ValueError("negative gadget did not close every local binary chart")
        for values in product(PHASES, repeat=count):
            chart = dict(enumerate(values))
            if w252.literal_cut_options(tape, chart, 3):
                raise ValueError("negative gadget has a three-class continuation")
            totals["full_gadget_charts"] += 1
        totals["binary_gadget_charts"] += 2**count
    # A missing class of 2 must cross the neutral triple unchanged.
    word = [(0, 0, 1), (0, 1, 2), (2, 1, 2)]
    result = emitted_segment(word, dict(enumerate(PHASES)))
    if result["neutral"] != 1 or result["emitted"] != 9:
        raise ValueError("neutral bridge did not carry")


def qualify_nonroot():
    for seed in range(298101, 298165):
        tapes = frames(tiny_packet(seed, plant=False), TINY_PHASES, trim=0)
        method = "two_phase"
        formula = projection(tapes, method, TINY_LABELS, 0)
        for branch in branch_menu(method):
            clauses = [*formula.clauses, *branch_rules(formula, method, branch)]
            if root_unit_conflict(clauses):
                continue
            path = GENERATED / "proofs" / "qualification_nonroot.cnfproof.gz"
            row, _ = solve(clauses, process_time() + 2, save=path)
            if row["status"] != "UNSAT_CANDIDATE":
                continue
            row["formula_sha256"] = formula_hash(clauses)
            check = replay_proof([*formula.clauses, *physical_rules(formula, method, branch)],
                                 formula.size, row)
            if check["status"] != "UNSAT" or check.get("verified_additions", 0) < 2:
                raise ValueError("non-root negative did not yield learned RUP")
            with gzip.open(path, "rt", encoding="ascii") as handle:
                lines = [line for line in handle if line.strip() != "0"]
            truncated = path.with_name("qualification_truncated.cnfproof.gz")
            truncated.write_bytes(gzip.compress("".join(lines).encode("ascii"), mtime=0))
            shortened = dict(row, proof={"file": truncated.name, "sha256": digest(truncated),
                                         "bytes": truncated.stat().st_size})
            bad = replay_proof(clauses, formula.size, shortened)
            if bad["status"] != "UNKNOWN":
                raise ValueError("truncating a non-root proof still received decision credit")
            for tail in product((0, -1), repeat=4):
                if support(tapes, dict(enumerate((0, *tail))), method, branch):
                    raise ValueError("non-root proof contradicted the exhaustive chart oracle")
            return {"seed": seed, "branch": branch_name(branch), "proof": row, "checked": check,
                    "truncated_status": bad["status"]}
    raise ValueError("fixed non-root menu yielded no qualification control")


def main():
    init()
    began = process_time()
    totals = Counter()
    qualify_gadgets(totals)
    qualify_cases(totals)
    nonroot = qualify_nonroot()
    receipt = {"status": "PASS", "utc": utc(), "totals": totals, "nonroot": nonroot,
               "cpu_seconds": process_time() - began}
    dump(RESULTS / "qualification.json", receipt)
    print(receipt, flush=True)


if __name__ == "__main__":
    main()
