"""Seal and evaluate the band-one power test on the synthetic pilot packets."""

import argparse
from hashlib import sha256
from random import Random

from cz1759_model import prefix_lengths
from dr2012_model import CELLS, N, SPACE, make_key, replay
from ft1578_runtime import ROOT, environment, pin, read, verify, write
from ra1941_practice import shuffle_match
from sb2080_build import HISTORY, OUT, RESTART, WORK, begin, check, checkpoint, cpu, load
from sb2080_v1 import (BANDS, FORCER_CAP, RANK_HIGH, RANK_LOW, READ_BUDGET, bootstrap,
                        repair_and_read, self_test)

ARMS = ("e8", "glyph-shuffle", "random-deck")
LABELS = tuple(f"{age}-{tag}-e8" for age in ("archived", "fresh")
               for tag in ("en1", "en2", "fi1", "fi2"))
FIELDS = ("advance", "glyphs", "deck", "space", "naming_seed")
SEED = "sb2080-v1/2026-11-29/gate-B"
NEEDED = 6
CONTROL_MAX = 2


def pilot_index():
    return read(HISTORY / "STAGE1_INPUTS.json")["jobs"]


def rng(label, arm):
    return Random(int.from_bytes(sha256(f"{SEED}/{label}/{arm}".encode()).digest(), "big"))


def make_controls(packet, label):
    glyphs = packet["glyphs"]
    pattern = prefix_lengths(glyphs)
    shuffled, _ = shuffle_match(glyphs, (), pattern, rng(label, "glyph-shuffle").getrandbits(64))
    assert shuffled != glyphs and prefix_lengths(shuffled) == pattern
    wrong = rng(label, "random-deck").sample(range(N), N)
    assert wrong != packet["deck"]
    return {"e8": packet, "glyph-shuffle": dict(packet, glyphs=shuffled),
            "random-deck": dict(packet, deck=wrong)}


def plan():
    begin("B_DESIGN")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    started = cpu()
    toy = self_test()
    entry = pilot_index()["archived-en1-e8"]
    original, answer = load(entry["solver"]), load(entry["evaluator"])["case"]
    packet = {field: original[field] for field in FIELDS}
    planted = answer["key"]
    physical = [planted["physical"][i * planted["advance"] % N] for i in range(N)]
    key = make_key(physical, 1, planted["sites"], planted["row"])
    known = WORK / "known" / "repair-path"
    known.mkdir(exist_ok=True)
    solution = repair_and_read(dict(packet, deck=physical), [key["row"]], known, budget=45)
    assert solution["selected"]["score"] == solution["selected"]["edits"] == 0
    named = solution["named"]
    named_correct = None
    if named:
        assert sum(replay(named["key"], named["plain"], packet["glyphs"])) == CELLS
        named_correct = sum(a == b for x, y in zip(named["plain"], answer["plain"], strict=True)
                            for a, b in zip(x, y, strict=True))
    artifact = known / "repair-and-naming.json"
    write(artifact, solution)
    checkpoint("B_DESIGN", status="PASS", toy=toy, known_repair=dict(
        score=0, edits=0, named_chars_correct=named_correct, output=pin(artifact)),
        cpu_s=round(cpu() - started, 6))
    checkpoint("B_PLAN", status="FROZEN_BEFORE_PILOT_GRADING", labels=LABELS, arms=ARMS,
               known_letters=0, band_end_exclusive=BANDS, budget_cpu_s=READ_BUDGET,
               supplied=FIELDS, initial_move_edges=0, seed=SEED,
               provenance=("The archived-en1-e8 answer was used for the separate known-key "
                           "round trip and repair-path check. It is excluded from solver inputs."),
               eligibility=("Track one reset origin per position through known pulls and both "
                            "branches of prior abstentions. Abstain wherever the space origin "
                            "is uncertain. The supplied card name is an estimate."),
               score=("For the band, (missed assessed true spaces + inserted spaces) / confident "
                      "positive space claims. Zero confident positive claims cannot pass. "
                      "Abstained true spaces are also counted and reported separately."),
               continuation=dict(clock_sheets_min=NEEDED, edge_sheets_min=NEEDED,
                                 edge_rule="One or more correctly forced nonidentity edges and no wrong edge",
                                 controls_edge_sheets_max=CONTROL_MAX),
               forcer=dict(cpu_s=FORCER_CAP, support_menu=[RANK_LOW, RANK_HIGH],
                           acceptance="Only vote on hit-count differences certified under the partial row"),
               sources=[pin(ROOT / "scripts" / name) for name in
                        ("sb2080_build.py", "sb2080_gate.py", "sb2080_v1.py", "sc2071_force.cpp",
                         "sc2071_force.py", "sc2071_est.py", "sr2070_loop.py", "dr2012_model.py",
                         "md2062_model.py", "ra1941_practice.py")],
               build_receipt=pin(OUT / "STAGE0.json"), pilot_index=pin(HISTORY / "STAGE1_INPUTS.json"))


def run_band():
    begin("B")
    locked = read(OUT / "B_PLAN.json")
    for item in [*locked["sources"], locked["build_receipt"], locked["pilot_index"]]:
        verify(item)
    for item in read(OUT / "STAGE0.json")["builds"].values():
        verify(item["local"])
    index = pilot_index()
    results = {}
    started = cpu()
    for label in LABELS:
        original = load(index[label]["solver"])
        for arm, packet in make_controls({name: original[name] for name in FIELDS}, label).items():
            check()
            directory = WORK / "band1" / label / arm
            directory.mkdir(parents=True, exist_ok=True)
            inp, out = directory / "sheet.json", directory / "trace.json"
            write(inp, packet)
            run_started = cpu()
            result = bootstrap(packet, band_one_only=True)
            assert len(result["bands"]) == 1
            result["cpu_s"] = round(cpu() - run_started, 6)
            write(out, result)
            results.setdefault(label, {})[arm] = dict(input=pin(inp), output=pin(out))
            print(label, arm, result["bands"][0]["shared_claims"], flush=True)
    checkpoint("B_SEAL", status="SEALED_BEFORE_GRADING", jobs=results, cpu_s=round(cpu() - started, 6))


def grade_row(result, reference):
    band = result["bands"][0]
    scope = band["states"]
    rows = []
    for states, plain in zip(scope, reference["plain"], strict=True):
        assert len(states) == min(band["stop"], len(plain))
        rows.append(dict(
            assessed=sum(flag is not None for flag in states),
            claims=states.count(1),
            missed=sum(flag == 0 and symbol == SPACE for flag, symbol in zip(states, plain)),
            inserted=sum(flag == 1 and symbol != SPACE for flag, symbol in zip(states, plain)),
            abstained_true=sum(flag is None and symbol == SPACE for flag, symbol in zip(states, plain)),
            band_true=plain[:len(states)].count(SPACE),
            cells=len(states),
        ))
    totals = {key: sum(row[key] for row in rows) for key in rows[0]}
    assert totals["band_true"] == (totals["claims"] - totals["inserted"] + totals["missed"]
                                   + totals["abstained_true"])
    truth = reference["key"]["row"]
    forced = band["force"]["new_edges"]
    correct = sum(i != p and truth[i] == p for i, p in forced)
    wrong = sum(truth[i] != p for i, p in forced)
    numerator = totals["missed"] + totals["inserted"]
    return dict(**totals, errors=numerator, error_rate=(numerator / totals["claims"]
                if totals["claims"] else None),
                all_assessed_error_rate=numerator / totals["assessed"],
                classified_fraction=totals["assessed"] / totals["cells"],
                true_spaces_seen=totals["claims"] - totals["inserted"],
                clock_pass=totals["claims"] > 0 and numerator * 10 <= totals["claims"],
                correct_edges=correct, wrong_edges=wrong, edge_pass=correct > 0 and wrong == 0,
                shared_in_scope=band["shared_in_scope"], shared_claims=band["shared_claims"],
                tied_hits=band["force"]["tied_hits"], cpu_s=result["cpu_s"], bodies=rows)


def grade():
    begin("B_GRADE")
    jobs = read(OUT / "B_SEAL.json")["jobs"]
    index, rows = pilot_index(), {}
    ideal_coverage = {}
    for label in LABELS:
        check()
        reference = load(index[label]["evaluator"])["case"]
        packet = load(jobs[label]["e8"]["input"])
        key = reference["key"]
        assert packet["glyphs"] == reference["glyphs"] and packet["space"] == key["sites"][SPACE]
        initial = [key["physical"][i * key["advance"] % N] for i in range(N)]
        assert sum(a != b for a, b in zip(initial, packet["deck"], strict=True)) == 8
        replay(key, reference["plain"], packet["glyphs"])
        true_first = [next((t for t, symbol in enumerate(body[:BANDS[0]]) if symbol == SPACE), None)
                      for body in reference["plain"]]
        ideal_coverage[label] = dict(body_first_spaces=true_first, positive_count=sum(t is not None for t in true_first),
                                     edge_dependent_claims=0)
        rows[label] = {}
        for arm, job in jobs[label].items():
            verify(job["input"])
            rows[label][arm] = grade_row(load(job["output"]), reference)
    fields = ("errors", "missed", "inserted", "claims", "true_spaces_seen", "band_true", "abstained_true",
              "assessed", "cells", "clock_pass", "correct_edges", "wrong_edges", "edge_pass", "cpu_s")
    totals = {arm: {field: sum(row[arm][field] for row in rows.values()) for field in fields} for arm in ARMS}
    totals["e8"]["edge_gain_over_controls"] = totals["e8"]["correct_edges"] - max(
        totals[arm]["correct_edges"] for arm in ARMS[1:])
    passed = (totals["e8"]["clock_pass"] >= NEEDED and totals["e8"]["edge_pass"] >= NEEDED
              and all(totals[arm]["edge_pass"] <= CONTROL_MAX for arm in ARMS[1:]))
    s2065 = read(ROOT / "results/scoutdescent_2065_20261129/STAGE1.json")["by_errors"]["8"]
    s2070 = read(HISTORY / "STAGE1.json")
    s2076 = read(RESTART / "STAGE2.json")
    baseline = {step: dict(reads=record["reads"], cpu_s=record[field]) for step, record, field in
                ((2065, s2065, "cpu_s"), (2070, s2070, "total_cpu_s"), (2076, s2076, "total_cpu_s"))}
    checkpoint("B", status="PASS" if passed else "FAIL", bands_run=1, totals=totals, rows=rows,
               oracle_first_space_bound=ideal_coverage, baseline=baseline,
               shuffle_clock_reference="Original parent clocks, reported as alignment only.")
    if not passed:
        checkpoint("LATER_STAGES", status="CLOSED_BY_GATE_B", pilot=dict(tested=0, reads=0, cpu_s=0),
                   p23=dict(generated=0, tested=0, reads=0, cpu_s=0, controls_run=0), e16=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plan", "run_band", "grade"))
    args = parser.parse_args()
    environment(WORK / "tmp")
    globals()[args.stage]()


if __name__ == "__main__":
    main()
