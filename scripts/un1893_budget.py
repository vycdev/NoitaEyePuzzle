"""Translate the frozen formula to the letter-free Eye geometry."""

from collections import defaultdict
from itertools import combinations, permutations, product
from math import ceil, comb, factorial, fsum, log2, perm
from random import Random
from statistics import mean
from time import process_time

from un1893_core import (IDFLOOR, OUT, ROOT, clock, emit, eye_geometry, guard_counts,
                         independent_decrypt, independent_encrypt, independent_legal,
                         partition, pin, read, receipt, shapes, start_stage, verify)
from un1893_source import LetterModel, SOURCES, book, generator

N, A = 83, 27
FAMILIES = ("L1249", "W4", "W6", "W8", "free")
ORDERS = (2, 3, 4, 5)
CRIBS = (50, 330)
SAMPLES = 64


def bank_runs(n, a):
    """Circular subsets grouped by the number of distinct runs of reading sites."""
    result = {}
    for runs in range(1, min(a, n - a) + 1):
        count, rest = divmod(n * comb(a - 1, runs - 1) * comb(n - a - 1, runs - 1), runs)
        assert rest == 0
        result[runs] = count
    assert sum(result.values()) == comb(n, a)
    return result


def w_counts(n, a, family, *, anchored, guarded):
    """Counts in the bare-advance coordinates after quotienting known rotations."""
    menu = sum(shapes(n, family).values())
    assigned = int(anchored)
    outside = inside = menu
    if guarded:
        outside, inside = guard_counts(n, a, family)
    supplied = factorial(n) * outside**(a - assigned)
    withheld = 0
    for runs, sets in bank_runs(n, a).items():
        if anchored and guarded:
            orders = runs * factorial(a - 1)
        else:
            orders = factorial(a)
        withheld += sets * orders * outside**(runs - assigned) * inside**(a - runs)
    withheld *= factorial(n - 1)
    if not guarded and not anchored:
        assert withheld == factorial(n - 1) * perm(n, a) * menu**a
    return dict(supplied=supplied, withheld=withheld)


def free_count(n, a, guarded=False):
    """Count complete input-response laws by the exact number of observable glyphs."""
    connected = {}
    for m in range(a, n + 1):
        per_row = (m - a) * factorial(m - 1) if guarded else factorial(m)
        full = per_row**a
        unseen = sum(comb(m - a, r - a) * prior * factorial(m - r)**a
                     for r, prior in connected.items())
        connected[m] = full - unseen
        assert connected[m] >= 0
    total = perm(n, a) * sum(comb(n - a, m - a) * count for m, count in connected.items())
    return total, connected


def check_counting():
    banks = counts = behavior = 0
    for n in range(4, 9):
        for a in range(1, n):
            observed = defaultdict(int)
            for bank in combinations(range(n), a):
                support = set(bank)
                outside = sum((x - 1) % n not in support for x in bank)
                observed[outside] += 1
            assert dict(observed) == bank_runs(n, a)
            banks += sum(observed.values())
    for n, a, family in product((4, 5), (2, 3), FAMILIES[:2]):
        for anchored, guarded in product((False, True), repeat=2):
            menu = sum(shapes(n, family).values())
            g_out, g_in = guard_counts(n, a, family)
            expected = 0
            for bank in permutations(range(n), a):
                outside = [(x - 1) % n not in bank for x in bank]
                if anchored and guarded and not outside[0]:
                    continue
                answer = 1
                for is_out in outside[int(anchored):]:
                    answer *= (g_out if is_out else g_in) if guarded else menu
                expected += answer
            assert expected * factorial(n - 1) == w_counts(n, a, family, anchored=anchored,
                                                          guarded=guarded)["withheld"]
            counts += 1
    for n, a, guarded in product((3, 4), (1, 2), (False, True)):
        candidates = tuple(permutations(range(n)))
        signatures = set()
        for bank in permutations(range(n), a):
            row_choices = [[row for row in candidates if not guarded
                            or all(row[d] != reader for d in bank)] for reader in bank]
            for moves in product(*row_choices):
                reachable = set(bank)
                pending = list(bank)
                while pending:
                    glyph = pending.pop()
                    for move in moves:
                        additional = move[glyph]
                        if additional not in reachable:
                            reachable.add(additional)
                            pending.append(additional)
                signatures.add((bank, tuple(sorted(reachable)),
                                tuple(tuple(row[g] for g in sorted(reachable)) for row in moves)))
        assert free_count(n, a, guarded)[0] == len(signatures)
        behavior += len(signatures)
    return dict(bank_subsets=banks, ordered_bank_checks=counts, free_distinct_behaviors=behavior)


def practice_shape_checks(lengths):
    """Exercise disjoint moves that specifically distinguish the two menus."""
    rng = Random(189301)
    readers = tuple(range(0, 3 * A, 3))
    q = rng.sample(range(N), N)
    text = [rng.choices(range(A), k=n) for n in lengths]
    controls = {}
    for law, support in (("L1249", 3), ("W4", 4)):
        moves = [list(range(N)) for _ in range(A)]
        remote = sorted(set(range(N)) - set(readers))
        for x, row in enumerate(moves[1:], 1):
            cycle = rng.sample(remote, support)
            for d, old in zip(cycle, cycle[1:] + cycle[:1], strict=True):
                row[d] = old
            assert independent_legal(row, x, readers, law, N)
            if law == "W4":
                assert not independent_legal(row, x, readers, "L1249", N)
        glyphs = emit(text, q, moves, readers)
        assert glyphs == independent_encrypt(text, q, moves, readers)
        assert independent_decrypt(glyphs, q, moves, readers) == text
        controls[law] = dict(messages=len(text), cells=sum(lengths), nonzero_row_cycle_length=support)
    return controls


def key_spaces():
    free, masks = free_count(N, A)
    free_guarded, _ = free_count(N, A, guarded=True)
    counts, candidates = {}, {}
    for family in FAMILIES:
        raw_menu = sum(shapes(N, family).values())
        guard_out, guard_in = guard_counts(N, A, family)
        if family == "free":
            primary = dict(supplied=free, withheld=free)
            variants = {"guarded_reachable_quotient": dict(supplied=free_guarded,
                                                           withheld=free_guarded)}
        else:
            variants = {}
            for guarded, anchored in product((False, True), repeat=2):
                label = ("guarded" if guarded else "raw") + ("_anchored" if anchored else "_broad")
                if family != "L1249" or anchored:
                    variants[label] = w_counts(N, A, family, anchored=anchored, guarded=guarded)
            primary = variants["guarded_anchored" if family == "L1249" else "raw_broad"]
        counts[family] = primary
        candidates[family] = dict(per_row_menu=raw_menu,
                                  guarded_predecessor_outside=guard_out,
                                  guarded_predecessor_inside=guard_in, primary=primary,
                                  log2_primary={k: log2(v) for k, v in primary.items()},
                                  variants=variants,
                                  bits_variants={label: {k: log2(v) for k, v in row.items()}
                                                 for label, row in variants.items()})
    free_injective_guarded_floor = log2(
        factorial(N) * ((N - A) * factorial(N - 1))**(A - 1))
    return counts, candidates, dict(reachable_sizes=[m for m, size in masks.items() if size],
                                    guarded_fixed_bank_lower_bits=free_injective_guarded_floor)


def replay_reduction():
    result = {"EN": [], "FI": []}
    each = {}
    report = read(IDFLOOR)
    assert report["cases_run"] == 62
    for tag, variants in report["counts"]["1027"].items():
        assert all(r["capped"] == r["not_run"] == r["keys_with_changed_plaintext"] == 0
                   for r in variants.values())
        representatives = 1 + sum(r["alternative_keys"] for r in variants.values())
        bits = log2(representatives)
        result[tag[:2].upper()].append(bits)
        each[tag] = dict(representatives_at_least=representatives, certified_log2_minimum=bits)
    assert [each[n]["representatives_at_least"] for n in ("en0", "en1", "fi0")] == [4, 2, 37]
    return dict(receipt=pin(IDFLOOR), observed=each, by_language={k: mean(v) for k, v in result.items()},
                pooled=mean(r["certified_log2_minimum"] for r in each.values()))


def source_geometry(geo):
    ordered = sorted(geo.hard, key=lambda cell: (cell[1], cell[0]))
    full = {}
    for name, labels in (("hard", geo.hard),
                         ("hard_plus_148_conditional_window_ties",
                          partition(geo.lengths, [*geo.hard.items(), *geo.windows]))):
        rep = {}
        for cell in ordered:
            rep.setdefault(labels[cell], cell)
        full[name] = (list(rep.values()), [(cell, rep[labels[cell]]) for cell in ordered])
    assert len(full["hard"][0]) == 918
    return full


def frame_scores(geo, fixed_frames, lang, path, model):
    text = book(path)
    mixed = {name: {order: [] for order in ORDERS} for name in fixed_frames}
    for trial in range(SAMPLES):
        rng = generator("held-out-frames", lang, path, trial)
        clips = []
        for length in geo.lengths:
            start = rng.randrange(len(text) - length + 1)
            clips.append(text[start:start+length])
        for name, (reps, lookup) in fixed_frames.items():
            frame = [[None] * n for n in geo.lengths]
            for (m, p), (i, q) in lookup:
                frame[m][p] = clips[i][q]
            for order in ORDERS:
                costs = []
                for m, p in reps:
                    context = tuple(frame[m][max(0, p-order):p])
                    probability = model.probabilities(context)[frame[m][p]]
                    costs.append(-log2(probability))
                mixed[name][order].append((fsum(costs), *[fsum(costs[:k]) for k in CRIBS]))
    return {name: {order: dict(H=mean(v[0] for v in clips) / len(fixed_frames[name][0]),
                               frame_H_min=min(v[0] for v in clips) / len(fixed_frames[name][0]),
                               frame_H_max=max(v[0] for v in clips) / len(fixed_frames[name][0]),
                               opening_tree_crib_bits={k: mean(v[i+1] for v in clips)
                                                       for i, k in enumerate(CRIBS)})
                   for order, clips in orders.items()}
            for name, orders in mixed.items()}


def language_counts(geo):
    fixed_frames = source_geometry(geo)
    results = {}
    for lang, split in SOURCES.items():
        model = LetterModel([book(path) for path in split["train"]], A, max(ORDERS))
        results[lang] = {str(ROOT / path).split("/")[-1]: frame_scores(geo, fixed_frames, lang,
                                                                     path, model)
                         for path in split["hold"]}
        model.probabilities.cache_clear()
    return results, {name: len(pair[0]) for name, pair in fixed_frames.items()}


def margin_rows(key_spaces, reduction, models, classes):
    for lang, sources in models.items():
        for path, geometries in sources.items():
            for geometry, orders in geometries.items():
                letters = classes[geometry]
                for order, data in orders.items():
                    H = data["H"]
                    D = log2(A) - H
                    all_bits = letters * D
                    average_crib = {k: H * k for k in CRIBS}
                    for family, variants in key_spaces.items():
                        for site, count in variants.items():
                            algebraic = log2(count)
                            sample = reduction["by_language"][lang]
                            # The step 1878 controls were L1249 plants. The identical
                            # subtraction is retained separately as a transfer sensitivity.
                            main = algebraic - sample if family == "L1249" else algebraic
                            within = dict()
                            for label, key_bits in (("algebraic", algebraic),
                                                    ("study_primary", main),
                                                    ("if_1878_reduction_applied", algebraic-sample)):
                                within[label] = dict(key_bits=key_bits, margin_bits=all_bits-key_bits,
                                                     crossing_letters=ceil(key_bits/D) if D > 0 else None)
                            yield dict(lang=lang, heldout=path, layer=geometry, order=order,
                                       family=family, sites=site, independent_letters=letters,
                                       source_bits_per_class=H, redundancy_bits_per_class=D,
                                       source_redundancy_bits=all_bits, estimates=within,
                                       independent_crib_bits_at_average_class=average_crib,
                                       opening_tree_crib_bits=data["opening_tree_crib_bits"],
                                       uniform_crib_bits={k: k*log2(A) for k in CRIBS})


def pooled_ranges(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["layer"] == "hard":
            groups[row["family"], row["lang"], row["sites"]].append(row)
    result = []
    for (family, lang, sites), group in groups.items():
        bounds = {}
        for field in ("key_bits", "margin_bits", "crossing_letters"):
            values = [r["estimates"]["study_primary"][field] for r in group]
            bounds[field] = [min(values), max(values)] if all(x is not None for x in values) else None
        result.append(dict(family=family, lang=lang, sites=sites, **bounds))
    return result


def run():
    start_stage("STAGE2")
    start = process_time()
    stage1 = read(OUT / "un1893_STAGE1.json")
    for item in read(OUT / "un1893_FREEZE.json")["source_files"]:
        verify(item)
    geo, _ = eye_geometry()
    controls = check_counting() | {"practice_shape_audit": practice_shape_checks(geo.lengths)}
    counts, metadata, free = key_spaces()
    reduction = replay_reduction()
    language, classes = language_counts(geo)
    rows = list(margin_rows(counts, reduction, language, classes))
    ranges = pooled_ranges(rows)
    uniform = dict(physical_glyph_capacity_bits=sum(geo.lengths)*log2(N),
                   hard_glyph_capacity_bits=classes["hard"]*log2(N),
                   hard_letter_ceiling_bits=classes["hard"]*log2(A))
    return receipt("STAGE2", **clock(), calibration_passed=stage1["passes"],
                   status="CALIBRATED_ESTIMATE" if stage1["passes"] else "NAIVE_ARITHMETIC_ONLY",
                   n=N, a=A, orders=ORDERS, sampling_frames_per_holdout=SAMPLES,
                   classes=classes, controls=controls, key_counts=metadata, free=free,
                   reduction=reduction, source_models=language, uniform=uniform, ranges=ranges,
                   rows=rows, cpu_seconds=round(process_time() - start, 3))


if __name__ == "__main__":
    print(run())
