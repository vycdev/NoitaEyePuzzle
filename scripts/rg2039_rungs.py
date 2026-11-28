"""Fixed body and horizon rungs, exact bank fits, and legal four-flip controls."""

from itertools import pairwise
from math import log2
from random import Random
import sys
from time import process_time

from cz1759_model import prefix_lengths
from rg2039_run import (DEADLINE, ROOT, TAGS, WORK, archive, bank_replay, build, check, read,
                       receipt, run, seed, wire, affine_distance, OUT, SPACE)
from sp2027_model import MAX_WORD, Schedule, edges, ends_for, prefix_edges

RUNGS = ("B1", "B2", "B3", "B5", "B9", "H25", "H50", "H75")
CAP = 60
BIT_LIMIT = 120
TRIM = ROOT / "results/windowimply_2013_20261128/FREEZE.json"


def layout(glyphs, windows, rung):
    ends = ends_for(glyphs, windows)
    forks = prefix_lengths(glyphs)
    order = sorted(range(len(ends)), key=lambda b: (-ends[b], b))
    if rung.startswith("B"):
        included = set(order[:int(rung[1:])])
        opening = [max((depth for i, j, depth in forks if b in (i, j)), default=0)
                   for b in range(len(ends))]
        cut = [max(opening[b], end if b in included else 0) for b, end in enumerate(ends)]
    else:
        cut = [end * int(rung[1:]) // 100 for end in ends]
    return ends, order, cut


def bits_to_flags(model, bits, glyphs):
    return [[bits[model.at[i, t]] if (i, t) in model.at else -1 for t in range(len(row))]
            for i, row in enumerate(glyphs)]


def control(model, truth, label):
    rng = Random(seed(label))
    size = len(truth)
    for tries in range(1, 10001):
        flips = sorted(rng.sample(range(size), 4))
        flags = truth[:]
        for i in flips:
            flags[i] ^= 1
        if model.legal(flags):
            return flags, flips, tries
    # Older texts can fall outside the word bound. Prove the availability of
    # a one-rung, exact four-change legal repair if sampling does not find one.
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver

    active = list(range(1, size + 1))
    rng.shuffle(active)
    signed_changes = [(-x if truth[x - 1] else x) for x in active]
    constraints = CardEnc.equals(lits=signed_changes, bound=4, top_id=size,
                                 encoding=EncType.seqcounter).clauses
    for path in model.paths:
        constraints.extend([-a - 1, -b - 1] for a, b in pairwise(path))
        constraints.extend(sorted({v + 1 for v in path[t:t + MAX_WORD + 1]})
                           for t in range(len(path) - MAX_WORD))
    with Solver(name="g4", bootstrap_with=constraints) as solver:
        if not solver.solve():
            return None, [], 10000
        model_values = {abs(lit): int(lit > 0) for lit in solver.get_model()}
        flags = [model_values[v] for v in range(1, size + 1)]
    assert model.legal(flags)
    flips = [i for i in range(size) if flags[i] != truth[i]]
    assert len(flips) == 4
    return flags, flips, "SAT fallback"


def fit(glyphs, move, truth, flags, name):
    assert len(glyphs) == len(flags) and all(len(a) == len(b) for a, b in zip(glyphs, flags))
    data = wire([[CAP, DEADLINE], [len(glyphs), 0], *([len(row), *row] for row in glyphs),
                 *flags, move])
    lines, timing = run(name, [WORK / "build/rg2039-deck"], data)
    if not lines:
        assert timing["stopped"]
        return dict(status="CAPPED", solver_cpu_s=timing["cpu_s"], witness_count=0,
                    exact=False, unique=None, swaps=None, **timing)
    native_cpu, cap, nodes = lines[0].split()
    decks = [list(map(int, row.split())) for row in lines[1:]]
    assert len(decks) <= 2
    for deck in decks:
        assert sorted(deck) == list(range(83))
        assert bank_replay(glyphs, deck, move, 0, flags)
    if len(decks) == 2:
        assert decks[0] != decks[1]
    capped = bool(int(cap))
    exact = bool(decks and decks[0] == truth)
    return dict(status="FIT" if decks else "CAPPED" if capped else "NO_DECK",
                solver_cpu_s=float(native_cpu), capped=capped, nodes=int(nodes),
                witness_count=len(decks), exact=exact,
                unique=False if len(decks) == 2 else True if decks and not capped else None,
                swaps=affine_distance(decks[0], truth)["transpositions"] if decks else None,
                **timing)


def plan():
    stage0 = read(OUT / "STAGE0.json")
    assert stage0 and stage0["status"] == "PASS"
    receipt("STAGE1_START", status="STARTED", free_bytes=check(), rungs=RUNGS,
            cap_cpu_s_per_fit=CAP, legal_bit_limit=BIT_LIMIT,
            body_order="Descending raw pre-window cell count, then ascending zero-based index",
            body_cut="All shared prefix cells plus each selected body's full pre-window prefix",
            horizon_cut="Floor(fraction * pre-window end), independently for every body",
            space_rules="2027 opening and fact 166 equalities, no adjacent spaces, <=20 letters",
            deck_rule="Full physical replay and legal separated reader bank; normalized advance 1 and space site 0; first fit selected, distinct second witness or exhaust",
            gate_rule="At least three sheets each satisfy upper bits <=120, unique exact deck and proved no deck on the paired four-flip control")
    started = process_time()
    copies = edges(read(TRIM)["layout"]["windows"])
    rows = {}
    for tag in TAGS:
        check()
        packet, key, plain = archive(tag)
        glyphs = packet["ciphertext"]
        opening = prefix_edges(prefix_lengths(glyphs))
        fits = {}
        for rung in RUNGS:
            check()
            ends, order, cut = layout(glyphs, packet["windows"], rung)
            model = Schedule(glyphs, cut, opening, copies)
            planted = model.truth(plain)
            lower, upper, audit = model.count()
            assert 0 < lower <= upper
            flipped, indexes, tries = control(model, planted, f"four-flip/{tag}/{rung}")
            flags = bits_to_flags(model, planted, glyphs)
            assert bank_replay(glyphs, key["physical"], key["row"], 0, flags)
            fits[rung] = dict(cut=cut, raw_cells=len(model.cells),
                             opening_classes=len(Schedule(glyphs, cut, opening, ()).groups),
                             window_classes=len(model.groups),
                             legal_bits=[log2(lower), log2(upper)], legal_counts=[lower, upper],
                             count_audit=audit, truth_word_legal=model.legal(planted),
                             true_space_classes=sum(planted), flip_indexes=indexes,
                             flip_cells=[model.groups[i] for i in indexes], flip_draws=tries,
                             control_available=flipped is not None)
        rows[tag] = dict(pre_window_ends=ends, body_order_zero_based=order, rungs=fits)
    return receipt("RUNG_PLAN", status="READY", rows=rows, repaired_pairs=len(copies),
                   cpu_s=round(process_time() - started, 6))


def audit_layout():
    check()
    history = read(ROOT / "results/schedprice_2027_20261128/STAGE1.json")["sheets"]
    fixed = read(OUT / "RUNG_PLAN.json")["rows"]
    audit = {}
    for tag in TAGS:
        row = fixed[tag]
        old = history["archived-" + tag]
        assert row["pre_window_ends"] == old["ends"]
        assert row["rungs"]["B9"]["legal_counts"] == old["legal_count_integer_bounds"]
        packet, _, plain = archive(tag)
        census = {}
        for name in RUNGS:
            planned = row["rungs"][name]
            cuts = planned["cut"]
            glyphs = {g for body, cut in zip(packet["ciphertext"], cuts, strict=True)
                      for g in body[:cut]}
            prefixes = [body[:cut] for body, cut in zip(plain, cuts, strict=True)]
            double = [(b, t) for b, prefix in enumerate(prefixes)
                      for t, (a, z) in enumerate(pairwise(prefix)) if a == z == SPACE]
            longest = max(len(run) for prefix in prefixes
                          for run in "".join(" " if x == SPACE else "a" for x in prefix).split(" "))
            assert planned["truth_word_legal"] == (not double and longest <= MAX_WORD)
            census[name] = dict(decided_glyphs=len(glyphs), unseen_glyphs=83-len(glyphs),
                                true_adjacent_spaces=double, longest_true_letter_run=longest)
        audit[tag] = census
    receipt("LAYOUT_AUDIT", status="PASS", archived_2027_full_count_bounds_matched=4,
            per_rung=audit)


def run_rungs():
    fixed = read(OUT / "RUNG_PLAN.json") or plan()
    check()
    binaries = build("rg2039_deck.cpp", "rg2039-deck")
    started = process_time()
    previous = read(OUT / "STAGE1_PROGRESS.json")
    rows = previous["rows"] if previous else {}
    cases = {tag: archive(tag) for tag in TAGS}
    copies = edges(read(TRIM)["layout"]["windows"])
    by_size = sorted(RUNGS, key=lambda r: max(
        row["rungs"][r]["legal_bits"][1] for row in fixed["rows"].values()), reverse=True)
    for rung in by_size:
        arm = rows.setdefault(rung, {})
        for tag, (packet, key, plain) in cases.items():
            if tag in arm:
                continue
            check()
            info = fixed["rows"][tag]["rungs"][rung]
            glyphs = packet["ciphertext"]
            model = Schedule(glyphs, info["cut"], prefix_edges(prefix_lengths(glyphs)), copies)
            planted = model.truth(plain)
            planted_flags = bits_to_flags(model, planted, glyphs)
            result = fit(glyphs, key["row"], key["physical"], planted_flags, f"{tag}-{rung}-truth")
            assert result["status"] != "NO_DECK", f"lost true deck {tag}/{rung}"
            if result["witness_count"] and not result["exact"]:
                # The planted permutation is an independent second witness.
                assert result["unique"] is not True
                result["unique"] = False
            flipped = planted[:]
            for i in info["flip_indexes"]:
                flipped[i] ^= 1
            if info["control_available"]:
                assert model.legal(flipped)
                control_result = fit(glyphs, key["row"], key["physical"],
                                     bits_to_flags(model, flipped, glyphs), f"{tag}-{rung}-flip")
            else:
                control_result = dict(status="NO_LEGAL_FOUR_FLIP", cpu_s=0)
            arm[tag] = dict(truth=result, control=control_result,
                            legal_bits=info["legal_bits"], truth_word_legal=info["truth_word_legal"])
            receipt("STAGE1_PROGRESS", status="RUNNING", rows=rows)
            print(rung, tag, result["status"], result["exact"], result["unique"],
                  control_result["status"], flush=True)
    scores = {}
    for rung, row in rows.items():
        qualified = [tag for tag, x in row.items()
                     if x["legal_bits"][1] <= BIT_LIMIT and x["truth"]["exact"]
                     and x["truth"]["unique"] is True and x["control"]["status"] == "NO_DECK"]
        scores[rung] = dict(eligible_tags=qualified, exact=sum(x["truth"]["exact"] for x in row.values()),
                            unique=sum(x["truth"]["unique"] is True for x in row.values()),
                            multiple=sum(x["truth"]["unique"] is False for x in row.values()),
                            exact_unique=sum(x["truth"]["exact"] and x["truth"]["unique"] is True
                                             for x in row.values()),
                            controls_fit=sum(x["control"]["status"] == "FIT" for x in row.values()),
                            controls_no_deck=sum(x["control"]["status"] == "NO_DECK" for x in row.values()),
                            max_bits=max(x["legal_bits"][1] for x in row.values()),
                            min_bits=min(x["legal_bits"][0] for x in row.values()),
                            cpu_s=sum(x["truth"]["cpu_s"] + x["control"]["cpu_s"] for x in row.values()))
    ordered = sorted(RUNGS, key=lambda r: (scores[r]["max_bits"], RUNGS.index(r)))
    passed = next((r for r in ordered if len(scores[r]["eligible_tags"]) >= 3), None)
    smallest_exact = next((r for r in ordered if scores[r]["exact"] >= 3), None)
    smallest_unique = next((r for r in ordered if scores[r]["exact_unique"] >= 3), None)
    return receipt("STAGE1", status="PASS" if passed else "FAIL", gate="R", passed_rung=passed,
                   smallest_three_exact=smallest_exact, smallest_three_unique=smallest_unique,
                   score_order="Smallest maximum legal bit upper bound across the four archives",
                   scores=scores, rows=rows, builds=binaries,
                   cpu_s=sum(x["cpu_s"] for x in scores.values()),
                   controller_cpu_s=round(process_time() - started, 6))


if __name__ == "__main__":
    if sys.argv[1:] == ["audit-layout"]:
        audit_layout()
    elif not sys.argv[1:]:
        run_rungs()
    else:
        raise SystemExit("usage: rg2039_rungs.py [audit-layout]")
