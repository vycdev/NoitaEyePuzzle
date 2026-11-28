"""Run the frozen Noita common-advance practice gate and gated Eye comparison."""

import argparse
from hashlib import sha256
from importlib.metadata import version
from math import ceil
from pathlib import Path
import os
from statistics import median
import sys
from time import process_time

from sc2042_runtime import (
    BOOK_FILE, EYE_PACKET, EYE_RECEIPT, LAYOUT_CHECK, LAYOUT_FILE, N, OUT, ROOT, WORK,
    check_disk, checkpoint, digest, pin, read, seed, tick, verify, write,
)

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[name] = "1"

from wl2011_runtime import seed as source_seed

from sc2042_geometry import arrows, direct_recount, geometry
from sc2042_practice import CONTROLS, LANGS, PLANTS, Practice
from sc2042_score import OPT_SEED, RESTARTS, SWAPS, measure, satisfied, toy_checks

PLANT_COUNTS = {"SEP6": 10, "SEP16": 20, "SEP32": 10}
CONTROLS_PER_LANGUAGE = 20


def stage_start(name):
    tick(reserve=120)
    checkpoint(f"{name}_START", status="STARTED", free_bytes=check_disk())


def check_oracles(batch):
    start = process_time()
    toys = toy_checks(batch)
    inputs = read(LAYOUT_FILE)["layout"]
    practice = Practice(inputs, read(BOOK_FILE)["books"], "oracle")
    coords = geometry(inputs)
    rows = []
    for language in LANGS:
        for index in (1, 2) if batch == "primary" else (3, 4):
            tick(reserve=120)
            bodies, truth, info = practice.sheet("SEP16", language, index)
            votes = arrows(bodies, coords)
            count = direct_recount(bodies, inputs["windows"], truth)
            assert count == sum(satisfied(row, [truth.index(g) for g in range(N)]) for row in votes)
            result = measure(votes)
            assert result["S"] >= count, (language, index, result["S"], count)
            rows.append(dict(language=language, index=index, true_order_S=count, **result, checks=info))
    checkpoint("STAGE1", status="PASS", batch=batch, toys=toys, known_separator16=rows,
               eye_glyph_reads=0, cpu_s=process_time() - start)


def cases(phase):
    if phase == "development":
        counts = dict.fromkeys(CONTROLS, CONTROLS_PER_LANGUAGE)
    else:
        counts = PLANT_COUNTS | dict.fromkeys(CONTROLS, CONTROLS_PER_LANGUAGE)
    return [(arm, lang, n) for lang in LANGS for n in range(1, max(counts.values()) + 1)
            for arm, count in counts.items() if n <= count]


def source_pins():
    scripts = ROOT / "scripts"
    module_paths = {os.path.realpath(module.__file__) for module in tuple(sys.modules.values())
                    if getattr(module, "__file__", None)}
    local_scripts = {Path(p) for p in module_paths if Path(p).is_relative_to(scripts)}
    local_scripts.update(scripts / name for name in ("sc2042_run.py", "sc2042_native.cpp"))
    return [pin(p) for p in sorted(local_scripts)]


def freeze(compiler):
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "STAGE1.json")["status"] == "PASS"
    books = read(BOOK_FILE)["books"]
    for spec in books.values():
        verify(spec["raw"])
    layout = read(LAYOUT_FILE)["layout"]
    eye = read(EYE_RECEIPT)["packet"] | {"path": str(EYE_PACKET.relative_to(ROOT))}
    checkpoint("FREEZE", status="FROZEN", sources=source_pins(), books=books,
               input_pins=[pin(path) for path in (LAYOUT_FILE, LAYOUT_CHECK, BOOK_FILE, EYE_RECEIPT)],
               eye_packet_prior_commitment=eye, layout=layout, geometry_sha256=digest(geometry(layout)),
               versions={name: version(name) for name in ("numpy", "python-sat")},
               python=sys.version, compiler=compiler,
               compiler_command="clang++ -O3 -Wall -Wextra -std=c++17 -dynamiclib", workers=1,
               native_binary=pin(WORK / "sc2042_fit.dylib"),
               budget=dict(forest_or_perturbation_restarts=RESTARTS, swap_passes_per_restart=SWAPS,
                           optimizer_seed=OPT_SEED, optimizer="Best weighted arrow witness, first tie kept. "
                           "Of four sequential starts, two weight-prioritized forests, one unweighted "
                           "forest and one perturbed current best. Steepest positive label swaps. "
                           "Fix glyph 0 at site 0 after the search. No global optimum claim."),
               seeds={
                   phase: [{"arm": arm, "language": lang, "index": n, "label": f"{phase}/{lang}/{n:02}",
                            "bank": seed(f"{phase}/{lang}/{n:02}/bank"),
                            "reset": seed(f"{phase}/{lang}/{n:02}/reset"),
                            "source_seed": source_seed(f"source/SHAREDCYCLE2042/v1/{phase}/{lang}/{n:02}"),
                            "fork_seed": source_seed(f"source/fork-colors/SHAREDCYCLE2042/v1/{phase}/{lang}/{n:02}"),
                            "move_seeds": [seed(f"{phase}/{lang}/{n:02}/"
                                                f"{'SEP16' if arm == 'SHUFFLE' else arm}/move/{a}")
                                           for a in range(27)],
                            "shuffle_seed": seed(f"{phase}/{lang}/{n:02}/shuffle") if arm == "SHUFFLE" else None}
                           for arm, lang, n in cases(phase)] for phase in ("development", "pilot")
               },
               source_law="Pinned step 2034 books and step 2011 copy/opening projection. First quarter "
                          "for correctness, second for development and third for validation. Draw tags "
                          "SHAREDCYCLE2042/v1/{phase}/{language}/{index:02}; the step 2011 source and fork "
                          "color seed derivation is preserved. Sources, reset and bank paired by tag. "
                          "All sheets have 1027 glyphs, all 83 glyph labels, the same 18 copy lengths, "
                          "opening fork geometry and zero adjacent equalities.",
               key_laws={
                   "Separator": "Common reset and +1 step per token, space alone adds exact m-card derangement.",
                   "FREE16": "Exact 16-card derangement for each token and independently drawn token steps.",
                   "L1249": "Step 1774 even sparse-move proposal (token 0 identity, others identity, "
                            "3-cycle or two swaps) with independently drawn token steps.",
                   "shuffle": "SEP16 parent per body. Freeze original opening, random capacity-matched "
                              "injective remap of copy-window labels, then shuffle the remaining per-body "
                              "glyph multiset until there are no doubles. Exact full per-body histograms "
                              "and all chart equality patterns carry across the shuffle.",
                   "no_double": "Condition each token's step and move on all next reads, at most 4096 draws.",
                   "coverage": "Retry key with /coverage/{attempt} appended to the label for attempts "
                               "1 through 63 if an emitted label is absent. Keep the source fixed."
               },
               scores={
                   "S": "One vote per unique aligned coordinate pair. Include repeated glyph arrows "
                        "at distinct coordinate pairs; subtract no overlap twice. Max witnessed value.",
                   "cycles": "Step 1854 mixed-window zero-sum simple glyph triangles and squares, "
                             "distinct directed (glyph,glyph,offset mod 83) triples, first support "
                             "for window attribution. Use all repaired clocks and no depth cutoff."
               },
               flag_rule="S strictly greater than pooled development control nearest-rank 95th percentile "
                         "(rank ceil(.95*n), one-based). Cycle count descriptive only.",
               gate_p="SEP16 >=16/20 in each of EN/FI and each validation control <=2/20 in each language. "
                      "SEP6 and SEP32 are 10/arm/language, descriptive only.",
               deck_rule="Directed true successor edges shared with fitted order, including the wrap, "
                         "computed after each fitted order is chosen. Summarize flagged plants.",
               eye_rule="Single read of archived step 2011 public Eye packet after Gate P PASS. Score "
                        "the 246 repaired aligned positions only with the same budget; no plaintext or "
                        "move fitting. Report <= percentile and >= tail by pilot control; report every "
                        "window with overlap repeated for the per-window fractions only.")


def verified_freeze():
    record = read(OUT / "FREEZE.json")
    assert record["status"] == "FROZEN"
    for spec in record["sources"] + record["input_pins"] + [record["native_binary"]]:
        verify(spec)
    assert digest(geometry(record["layout"])) == record["geometry_sha256"]
    assert (OPT_SEED, RESTARTS, SWAPS) == (
        record["budget"]["optimizer_seed"], record["budget"]["forest_or_perturbation_restarts"],
        record["budget"]["swap_passes_per_restart"])
    return record


def adjacencies(order):
    return set(zip(order, order[1:] + order[:1], strict=True))


def draw_scores(frozen, phase):
    start = process_time()
    practice = Practice(frozen["layout"], frozen["books"], phase)
    coords = geometry(frozen["layout"])
    rows = []
    for arm, lang, n in cases(phase):
        tick(reserve=120)
        begin = process_time()
        bodies, truth, checks = practice.sheet(arm, lang, n)
        result = measure(arrows(bodies, coords))
        order = result.pop("order")
        rows.append(dict(arm=arm, language=lang, index=n, **result, **checks,
                         order_sha256=digest(order),
                         true_adjacencies=len(adjacencies(order) & adjacencies(truth)) if truth else None,
                         cpu_s=round(process_time() - begin, 6)))
        write(WORK / f"{phase}_checkpoint.json", rows, compact=True)
        if len(rows) % 10 == 0 or len(rows) == len(cases(phase)):
            print(phase, len(rows), f"{process_time() - start:.3f} CPU s", flush=True)
    return rows, process_time() - start


def limits(values):
    return dict(min=min(values), median=median(values), max=max(values)) if values else None


def summaries(rows, cutoff):
    arms = dict.fromkeys(row["arm"] for row in rows)
    out = {}
    for arm in arms:
        out[arm] = {}
        for lang in LANGS:
            group = [row for row in rows if row["arm"] == arm and row["language"] == lang]
            winners = [row for row in group if row["S"] > cutoff]
            out[arm][lang] = dict(n=len(group), flags=len(winners), score=limits([r["S"] for r in group]),
                                  cycles=limits([r["cycles"] for r in group]),
                                  flagged_adjacencies=limits([r["true_adjacencies"] for r in winners
                                                              if r["true_adjacencies"] is not None]))
    return out


def development():
    frozen = verified_freeze()
    rows, cpu = draw_scores(frozen, "development")
    scores = sorted(row["S"] for row in rows)
    cutoff = scores[ceil(.95 * len(scores)) - 1]
    checkpoint("DEVELOPMENT", status="COMPLETE", cutoff=cutoff, rows=rows,
               summary=summaries(rows, cutoff), eye_glyph_reads=0, cpu_s=cpu)


def pilot():
    frozen = verified_freeze()
    cutoff = read(OUT / "DEVELOPMENT.json")["cutoff"]
    rows, cpu = draw_scores(frozen, "pilot")
    summary = summaries(rows, cutoff)
    passes = (all(summary["SEP16"][lang]["flags"] >= 16 for lang in LANGS)
              and all(summary[arm][lang]["flags"] <= 2 for arm in CONTROLS for lang in LANGS))
    deck = {arm: limits([row["true_adjacencies"] for row in rows
                        if row["arm"] == arm and row["S"] > cutoff]) for arm in PLANTS}
    checkpoint("STAGE2", status="P_PASS" if passes else "P_FAIL", cutoff=cutoff, rows=rows,
               summary=summary, flagged_adjacencies_pooled=deck, eye_glyph_reads=0, cpu_s=cpu)


def control_tails(eye, pilot_rows):
    controls = [row for row in pilot_rows if row["arm"] in CONTROLS]
    groups = {"pooled": controls}
    groups.update({arm: [row for row in controls if row["arm"] == arm] for arm in CONTROLS})
    return {arm: {key: dict(n=len(rows), at_or_below=sum(r[key] <= eye[key] for r in rows),
                            at_or_above=sum(r[key] >= eye[key] for r in rows),
                            percentile_at_or_below=100 * sum(r[key] <= eye[key] for r in rows) / len(rows))
                  for key in ("S", "cycles")} for arm, rows in groups.items()}


def eye_read():
    pilot_record = read(OUT / "STAGE2.json")
    if pilot_record["status"] == "P_FAIL":
        checkpoint("STAGE3", status="SKIPPED_GATE_P_FAILED", eye_glyph_reads=0, cpu_s=0)
        return
    assert pilot_record["status"] == "P_PASS" and not (OUT / "EYE_READ_START.json").exists()
    frozen = verified_freeze()
    stage_start("EYE_READ")
    start = process_time()
    commitment = frozen["eye_packet_prior_commitment"]
    payload = EYE_PACKET.read_bytes()
    assert len(payload) == commitment["bytes"] and sha256(payload).hexdigest() == commitment["sha256"]
    import json
    packet = json.loads(payload)
    layout = frozen["layout"]
    assert all(packet[key] == layout[key] for key in ("n", "lengths", "opening_pairs"))
    coords = geometry(layout)
    votes = arrows(packet["glyphs"], coords)
    result = measure(votes)
    pos = [result["order"].index(g) for g in range(N)]
    checked = [dict(coordinates=coords[k][0], support_windows=[w + 1 for w in windows],
                    glyph_a=a, glyph_b=b, offset=d, fitted_difference=(pos[b] - pos[a]) % N,
                    satisfied=satisfied(votes[k], pos)) for k, (a, b, d, windows) in enumerate(votes)]
    shares = []
    for w in range(1, 19):
        group = [row["satisfied"] for row in checked if w in row["support_windows"]]
        shares.append(dict(window=w, satisfied=sum(group), total=len(group), share=sum(group) / len(group)))
    assert result["S"] == sum(row["satisfied"] for row in checked)
    cutoff = pilot_record["cutoff"]
    checkpoint("EYE_CYCLE", status="EXPLORATORY", **result, cutoff=cutoff, flag=result["S"] > cutoff,
               control_tails=control_tails(result, pilot_record["rows"]), windows=shares,
               satisfied_arrows=[row for row in checked if row["satisfied"]],
               violated_arrows=[row for row in checked if not row["satisfied"]],
               eye_input=commitment, eye_glyph_reads=1, cpu_s=process_time() - start)
    checkpoint("STAGE3", status="COMPLETE", eye_glyph_reads=1, receipt=pin(OUT / "EYE_CYCLE.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("oracle", "oracle-retry", "freeze", "development", "pilot", "eye"))
    parser.add_argument("--compiler", default=None)
    args = parser.parse_args()
    tick(reserve=90)
    if args.stage == "oracle":
        stage_start("STAGE1")
        check_oracles("primary")
    elif args.stage == "oracle-retry":
        stage_start("STAGE1_RETRY")
        check_oracles("retry")
    elif args.stage == "freeze":
        assert args.compiler
        freeze(args.compiler)
    elif args.stage == "development":
        stage_start("DEVELOPMENT")
        development()
    elif args.stage == "pilot":
        stage_start("PILOT")
        pilot()
    else:
        stage_start("STAGE3")
        eye_read()


if __name__ == "__main__":
    main()
