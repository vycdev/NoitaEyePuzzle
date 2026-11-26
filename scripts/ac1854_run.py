"""Development, frozen practice pilot and gated public Noita statistic."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import sqrt
import subprocess
import sys

from ac1854_setup import (LANGS, LAWS, N, OUT, clock, development_books, digest,
                          git, pin, practice, practice_model, read, rebuild, seed, tick, write)
from ac1854_sources import load_pilot, prepare
from ac1854_stat import (PERMUTATIONS, PERMUTATION_SEED, POTENTIAL_SEED, RESTARTS, SWAPS,
                         count_edges, cycle_scores, graph, permutation_reference, potential,
                         signatures, toy_controls)

DEPTHS = (48, 56, 64, 72, 83, 96, 112, None)
SCORES = ("cycles", "potential")
REFERENCE_PER_BOOK = 80
PILOT_SIZES = dict(L1249=20, free=20, W4=10, W6=10)
ALPHA_DENOMINATOR = 20
FILES = ("scripts/ac1854_setup.py", "scripts/ac1854_stat.py", "scripts/ac1854_sources.py",
         "scripts/ac1854_run.py", "scripts/ac1854_native.cpp")
DEPENDENCIES = (
    "scripts/en1840_measure.py", "scripts/el1774_model.py", "scripts/nj1775_model.py",
    "scripts/fm1577_common.py", "scripts/vd1852_setup.py", "scripts/vd1852_sources.py",
    "scripts/cz1759_packets.py", "scripts/cz1759_sources.py", "scripts/cz1760_packets.py",
    "scripts/eg1279_generator.py", "scripts/jp1746_model.py", "scripts/tq1283_common.py",
    "scripts/wd1259_model.py", "scripts/ls1748_data.py",
)


def setup():
    geometry = read(OUT / "STAGE0.json")["geometry"]
    windows = geometry["windows"]
    tuples = [tuple(w[k] for k in "isjtn") for w in windows]
    assert list(range(len(windows))) == [w["id"] for w in windows]
    return geometry, windows, tuples, [w["delta"] for w in windows]


def tail(score, controls):
    hits = sum(value >= score for value in controls)
    den = len(controls) + 1
    return dict(at_least=hits, draws=len(controls), numerator=hits + 1, denominator=den,
                p=(hits + 1) / den, flag=(hits + 1) * ALPHA_DENOMINATOR <= den)


def threshold(reference):
    return next(x for x in range(max(reference) + 2) if tail(x, reference)["flag"])


def measure(edges, offsets, name):
    if name == "cycles":
        rows, _ = signatures(edges)
        return int(cycle_scores(rows, [offsets]).sum())
    return potential(edges, offsets)[0]


def trial_scores(packet, truth, windows, offsets):
    rows = []
    for depth in DEPTHS:
        edges = graph(packet, windows, depth)
        cycles, _ = signatures(edges)
        triangle, square = cycle_scores(cycles, [offsets])[0].tolist()
        best, _ = potential(edges, offsets)
        rows.append(dict(depth=depth, cycles=triangle + square, triangles=triangle, squares=square,
                         potential=best, truth_edges=count_edges(edges, offsets, truth),
                         edges=len(edges), signatures=len(cycles)))
    return rows


def development():
    tick(reserve=120)
    geometry, windows, tuples, offsets = setup()
    bodies, books = development_books()
    model = practice_model(geometry, tuples, bodies)
    toys = toy_controls()
    write("TOYS.json", dict(cases=len(toys), cycle_comparisons=2 * len(toys), trials=toys,
                            potential_optima=len(toys), exhaustive=True, sizes=[5, 7]))
    records = []
    cohorts = (("calibration", "free", 24), ("selection", "free", 16),
               ("selection", "L1249", 16))
    for lang in LANGS:
        for cohort, law, size in cohorts:
            for i in range(size):
                tick(reserve=120)
                case = f"development/{cohort}/{lang}/{law}/{i}"
                book = books[f"{lang}{i % 2}"]["id"]
                packet, truth, row = practice(case, law, book, model)
                row.update(lang=lang, cohort=cohort, scores=trial_scores(packet, truth, windows, offsets))
                records.append(row)
        print("Development decks complete", lang, flush=True)

    candidates = []
    for index, score_name in product(range(len(DEPTHS)), SCORES):
        cut = DEPTHS[index]
        cells = {}
        validation = [r for r in records if r["cohort"] == "selection"]
        controls = [r["scores"][index][score_name] for r in records if r["cohort"] == "calibration"]
        cutoff = threshold(controls)
        for lang in LANGS:
            cells[lang] = {}
            for law in ("L1249", "free"):
                scores = [r["scores"][index][score_name] for r in validation if r["law"] == law and
                          r["lang"] == lang]
                cells[lang][law] = dict(flags=sum(s >= cutoff for s in scores), total=len(scores),
                                        scores=scores)
        l1249 = [cells[lang]["L1249"]["flags"] for lang in LANGS]
        free = [cells[lang]["free"]["flags"] for lang in LANGS]
        auc2 = sum(2 * (value > control) + (value == control) for lang in LANGS
                   for value in cells[lang]["L1249"]["scores"] for control in cells[lang]["free"]["scores"])
        result = dict(depth=cut, score=score_name, threshold=cutoff, cells=cells,
                      auc_paired_by_language=auc2 / (2 * 2 * 16**2))
        # Fix ties in the enumerated menu order.
        rank = [min(l1249), sum(l1249), -max(free), -sum(free), auc2]
        candidates.append(dict(result, rank=rank))
    selected = max(candidates, key=lambda c: c["rank"])
    write("DEVELOPMENT.json", dict(records=records, candidates=candidates, selected=selected,
                                   eye_scores_opened=0))
    clock("stage1_development_complete", decks=len(records), toy_cases=len(toys),
          score=selected["score"], depth=selected["depth"], cells={
              lang: {law: row["flags"] for law, row in cells.items()}
              for lang, cells in selected["cells"].items()})


def freeze():
    tick(reserve=180)
    geometry, windows, tuples, offsets = setup()
    selected = read(OUT / "DEVELOPMENT.json")["selected"]
    score, depth = selected["score"], selected["depth"]
    stage0 = read(OUT / "STAGE0.json")
    if not (OUT / "SOURCES.json").exists():
        prepare(stage0["ledger_revision"])
    sources = read(OUT / "SOURCES.json")
    assert all(len(ids) == 2 for ids in sources["selected_ids"].values())
    bodies, books = development_books()
    model = practice_model(geometry, tuples, bodies)
    records = []
    for lang, b in product(LANGS, range(2)):
        book = books[f"{lang}{b}"]["id"]
        for i in range(REFERENCE_PER_BOOK):
            tick(reserve=160)
            label = f"reference/{lang}/{b}/{i}"
            packet, _, row = practice(label, "free", book, model)
            edges = graph(packet, windows, depth)
            records.append(dict(row, score=measure(edges, offsets, score), edges=len(edges)))
    scores = [r["score"] for r in records]
    write("REFERENCE.json", dict(records=records, score=score, depth=depth, min=min(scores),
                                  max=max(scores), histogram=dict(Counter(scores)),
                                  flag_minimum=threshold(scores), eye_scores_opened=0))
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    pinned_receipts = ("START.json", "STAGE0.json", "TOYS.json", "DEVELOPMENT.json",
                       "REFERENCE.json", "SOURCES.json")
    protocol = dict(
        step=1854, pre_pilot=True, eye_scores_opened=0, primary_score=score, depth=depth,
        cut="Keep aligned pairs whose two zero-based body positions are both below the cutoff.",
        selection="On practice only, choose among the declared depths and two scores by "
                  "maximizing the smaller and then combined bilingual L1249 flag counts, "
                  "minimizing the larger and combined free flag counts, then AUC. Use menu "
                  "order for exact ties. Use disjoint free calibration and selection decks.",
        candidate_depths=DEPTHS, candidate_scores=SCORES,
        edges="Exclude zero offsets. Count each directed (A glyph,B glyph,delta mod 83) once. "
              "Retain all carrier windows; assign the lowest carrier ID as the fixed "
              "representative. Self-loops survive as edges but satisfy no nonzero offset.",
        cycle_stat="Count simple 3- and 4-vertex undirected edge cycles once, reversing "
                   "offset signs against directed edges. Include parallel edge choices "
                   "separately, and require at least two representative window IDs.",
        potential_stat=dict(restarts=RESTARTS, swap_passes=SWAPS, seed=POTENTIAL_SEED,
                            method="Seeded random-priority spanning forests with free-slot "
                                   "placement, then evaluate all transpositions exactly per "
                                   "pass. Steepest positive gain with glyph-order ties. "
                                   "Keep first best witness, rotate so pos[0]=0. "
                                   "Full-size score is a verified lower bound."),
        permuted_reference=dict(draws=PERMUTATIONS, seed=PERMUTATION_SEED,
                                method="Shuffle signed offsets across all 18 window IDs. "
                                       "Keep the edge graph and its representative assignments "
                                       "fixed, even when reassignments make two offsets equal. "
                                       "This conditional stress test also breaks geometry-induced "
                                       "equalities, so it is descriptive."),
        primary_reference=dict(decks=len(scores), law="free/C0nd",
                               tail="Inclusive upper (1 + count >= score) / (1 + reference n).",
                               flag_alpha="1/20", minimum=threshold(scores),
                               rule="Flag using the matched-practice tail. Report the additional "
                                    "window-permutation tail on any authorized Eye score."),
        gate=dict(pilot_sizes=PILOT_SIZES, L1249_min_each_language=16, free_max_each_language=1,
                  widths_descriptive="W4 and W6 flag fractions and Wilson 95% intervals.",
                  eye="One gated score with both tails plus witness. On a flag, report "
                      "carrier windows and all leave-one-window-out changes at the same cutoff, "
                      "calibrating each omission against the identically omitted reference decks."),
        synthetic=dict(laws=LAWS, known_roundtrip=True, reference_books=books,
                       pilot_books=sources["selected_ids"],
                       plaintext="P-style 1774/1840 opening tree, middle halves of normalized "
                                 "A27 prose. Plant literal copies by simultaneous projection "
                                 "at the exact 18 S3 geometries, including overlaps. No imposed "
                                 "edits, repeat masks, or copy rediscovery.",
                       key="Random reset, random non-adjacent bank, independent uniform "
                           "nonzero advance, inherited no-double L1249/W4/W6/C0nd move priors. "
                           "Coordinates conjugated to physical advance."),
        fresh_source_rule="Use the first two audited zero-hit editions per language in the "
                           "fixed candidate list, where zero hits means no prior usage or unclassified "
                          "match. Identified pre-plant candidate inventories and conservative "
                          "index entries remain recorded. Alternate books within each law; use the "
                          "first distinct set of 136-token source fragments, up to 64 seed draws.",
        seed="First unsigned 64 bits of SHA256('ADVCYCLE1854/' + case/purpose), big endian.",
        python=sys.version.split()[0], compiler=compiler, code=[pin(path) for path in FILES+DEPENDENCIES],
        receipts=[pin(OUT / name) for name in pinned_receipts], awake_cap=10800, workers=1,
    )
    write("PROTOCOL.json", protocol)
    clock("stage1_frozen_local", matched_reference=len(scores), score=score, depth=depth,
          threshold=threshold(scores))


def confirm(revision):
    protocol_path = OUT / "PROTOCOL.json"
    git("merge-base", "--is-ancestor", revision, "origin/main")
    assert protocol_path.read_bytes() == git("show", f"{revision}:{protocol_path}")
    protocol = read(protocol_path)
    for record in protocol["code"] + protocol["receipts"]:
        path = record["path"]
        assert pin(path) == record
        assert sha256(git("show", f"{revision}:{path}")).hexdigest() == record["sha256"], path
    return protocol


def wilson(flags, n):
    z = 1.959963984540054
    p = flags / n
    scale = 1 + z**2 / n
    middle = (p + z**2 / (2*n)) / scale
    radius = z * sqrt(p*(1-p)/n + z**2/(4*n*n)) / scale
    return [round(max(0, middle-radius), 6), round(min(1, middle+radius), 6)]


def pilot(revision):
    protocol = confirm(revision)
    clock("stage2_start", remote_freeze=revision)
    tick(reserve=120)
    geometry, windows, tuples, offsets = setup()
    receipt = read(OUT / "SOURCES.json")
    bodies, tokens = load_pilot(receipt)
    model = practice_model(geometry, tuples, bodies)
    reference = [r["score"] for r in read(OUT / "REFERENCE.json")["records"]]
    assert len(reference) == protocol["primary_reference"]["decks"]
    all_records, table, seen = [], {}, set()
    for lang in LANGS:
        table[lang] = {}
        for law in LAWS:
            records = []
            for i in range(PILOT_SIZES[law]):
                book = receipt["selected_ids"][lang][i % 2]
                for attempt in range(64):
                    tick(reserve=120)
                    case = f"pilot/{lang}/{law}/{i}/{attempt}"
                    packet, truth, row = practice(case, law, book, model)
                    fragments = [sha256(tokens[book][off:off+136].encode()).hexdigest()
                                 for off in row["source_offsets"]]
                    if len(set(fragments)) == len(fragments) and seen.isdisjoint(fragments):
                        seen.update(fragments)
                        break
                else:
                    raise RuntimeError(f"Exhausted unique prose draws for {case}")
                edges = graph(packet, windows, protocol["depth"])
                score = measure(edges, offsets, protocol["primary_score"])
                records.append(dict(row, score=score, edges=len(edges), lang=lang,
                                    planted_pos_edge_hits=count_edges(edges, offsets, truth),
                                    tail=tail(score, reference), source_attempt=attempt,
                                    fragments=fragments))
            count = sum(r["tail"]["flag"] for r in records)
            table[lang][law] = dict(flags=count, n=len(records), wilson95=wilson(count, len(records)),
                                    min_score=min(r["score"] for r in records),
                                    max_score=max(r["score"] for r in records))
            all_records.extend(records)
            print("Pilot", lang, law, table[lang][law], flush=True)
    assert len({r["plaintext_sha256"] for r in all_records}) == len(all_records)
    assert len({r["key_sha256"] for r in all_records}) == len(all_records)
    advance = all(table[lang]["L1249"]["flags"] >= 16 and table[lang]["free"]["flags"] <= 1
                  for lang in LANGS)
    write("PILOT.json", dict(freeze_revision=revision, table=table, records=all_records,
                             exact_replay_cells=sum(row["cells"] for row in all_records),
                             unique_source_fragments=len(seen), pass_gate=advance,
                             eye_scores_opened=0))
    clock("stage2_complete", decks=len(all_records), pass_gate=advance)


def fixed_witness(edges, offsets, primary):
    best, points = potential(edges, offsets)
    witness_edges = [[g, h, w, list(ids)] for g, h, w, ids in edges
                     if (points[h] - points[g] - offsets[w]) % N == 0]
    linked = {value for g, h, *_ in witness_edges for value in (g, h)}
    order = sorted(range(len(points)), key=points.__getitem__)
    supports = Counter(w for _, _, _, ids in witness_edges for w in ids)
    measure_details = {}
    if primary == "cycles":
        coeff, paths = signatures(edges, provenance=True)
        counts = cycle_scores(coeff, [offsets])[0].tolist()
        closed = [path for path in paths if sum((1 if term > 0 else -1) * offsets[abs(term)-1]
                                               for term in path[1]) % N == 0]
        assert len(closed) == sum(counts)
        cycle_supports = Counter(w for _, _, carriers in closed
                                 for w in {w for ids in carriers for w in ids})
        measure_details = dict(triangles=counts[0], squares=counts[1],
                               closed_cycles_by_carrier=dict(cycle_supports))
        score = sum(counts)
    else:
        score = best
    return score, dict(best_satisfied_edges=best, total_edges=len(edges),
                       pos_by_glyph=points, full_cycle=order,
                       placed_order=[dict(pos=points[g], glyph=g) for g in order if g in linked],
                       witnesses=witness_edges, potential_edges_by_carrier=dict(supports),
                       **measure_details)


def omissions(packet, windows, offsets, protocol, reference_records):
    geometry, _, tuples, _ = setup()
    bodies, _ = development_books()
    model = practice_model(geometry, tuples, bodies)
    depth, primary = protocol["depth"], protocol["primary_score"]
    masks = [w["id"] for w in windows]
    by_window = defaultdict(list)
    for record in reference_records:
        tick(reserve=120)
        control, _, replay = practice(record["case"], "free", record["book"], model)
        assert record["ciphertext_sha256"] == replay["ciphertext_sha256"]
        for w in masks:
            edges = graph(control, windows, depth, omitted=w)
            by_window[w].append(measure(edges, offsets, primary))
    return {w: dict(score=score, matched_tail=tail(score, by_window[w]))
            for w in masks
            for score in [measure(graph(packet, windows, depth, omitted=w), offsets, primary)]}


def eye(revision):
    protocol = confirm(revision)
    pilot_record = read(OUT / "PILOT.json")
    table = pilot_record["table"]
    assert pilot_record["freeze_revision"] == revision and pilot_record["pass_gate"]
    assert all(table[lang]["L1249"]["flags"] >= 16 and table[lang]["free"]["flags"] <= 1
               for lang in LANGS)
    history = (OUT / "CLOCK.jsonl").read_text().splitlines()
    assert not any('"stage3_start"' in line for line in history), "Single Eye opening already recorded"
    clock("stage3_start", remote_freeze=revision)
    tick(reserve=120)
    geometry, windows, _, offsets = setup()
    packet, _, _, _ = rebuild()
    assert digest(packet) == geometry["body_sha256"]
    edges = graph(packet, windows, protocol["depth"])
    score, witness = fixed_witness(edges, offsets, protocol["primary_score"])
    reference = read(OUT / "REFERENCE.json")["records"]
    perm = permutation_reference(edges, offsets, protocol["primary_score"])
    assert len(perm) == PERMUTATIONS
    matched_tail = tail(score, [r["score"] for r in reference])
    permutation_tail = tail(score, perm)
    result = dict(freeze_revision=revision, score=score, witness=witness, eye_scores_opened=1,
                  matched_tail=matched_tail, offset_permutation_tail=permutation_tail,
                  offset_permutation_histogram=dict(Counter(perm)), readable_eye_text=False)
    # Save the primary measurement before any conditional carrier checks.
    write("EYE.json", result)
    if matched_tail["flag"]:
        checked = omissions(packet, windows, offsets, protocol, reference)
        write("CARRIERS.json", dict(windows=checked, killed_flag=[w for w, row in checked.items()
                                                               if not row["matched_tail"]["flag"]]))
    clock("stage3_complete", score=score, flag=matched_tail["flag"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("development", "freeze", "pushed", "pilot", "eye"))
    parser.add_argument("revision", nargs="?")
    args = parser.parse_args()
    if args.stage in ("development", "freeze"):
        {"development": development, "freeze": freeze}[args.stage]()
    elif args.revision is None:
        parser.error("A pushed freeze revision is required")
    elif args.stage == "pushed":
        confirm(args.revision)
        clock("stage1_complete", remote_freeze=args.revision)
    else:
        {"pilot": pilot, "eye": eye}[args.stage](args.revision)


if __name__ == "__main__":
    main()
