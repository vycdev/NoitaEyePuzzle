"""Freeze and count fresh, guarded practice decks at increasing deck sizes."""

from collections import defaultdict
from functools import cache
from hashlib import sha256
from itertools import product
from math import factorial, inf, log2, prod
from pathlib import Path
from random import Random
from statistics import median
import subprocess
import sys

import numpy as np

from un1893_budget import free_count
from un1893_core import emit, independent_decrypt, legal_guard, pin, verify
from un1893_count import Scores, canonical
from un1893_source import ALPHABET, SOURCES, LetterModel, book, open_forks
from us1895_census import SOURCE, compile_census, count, rows_for
from us1895_common import OUT, ROOT, checkpoint, clock, cpu, framing, read
from us1895_diagnose import named_batches

FAMILIES = ("L1249", "W4", "free")
LANGUAGES = ("EN", "FI")
DECKS = (6, 7, 8, 9)
SEEDS = (0, 1, 2)
BANK = (0, 1, 3)
A = len(BANK)
GROUPS = (" ", "aeiouy", "bcdfghjklmnpqrstvwxz")
FLOORS = (203, 144, 96, 64, 48, 36, 26, 18, 12, 7, 4, 1)
CASE_CPU = {"L1249": 46, "W4": 50, "free": 100}
POINT_CPU = {"L1249": 25, "W4": 29, "free": 58}
PROJECTION_CAP = 55_000
PILOT_BUDGET = 1420
MAIN_BUDGET = 3000
FREEZE = OUT / "us1895_FREEZE.json"


def rng(*parts):
    digest = sha256("/".join(map(str, ("Noita practice", 1895, *parts))).encode()).digest()
    return Random(int.from_bytes(digest[:16], "big"))


@cache
def models(lang):
    letters = {ALPHABET.index(x): i for i, group in enumerate(GROUPS) for x in group}
    assert set(letters) == set(range(len(ALPHABET)))
    text = tuple(letters[x] for x in book(SOURCES[lang]["train"][0]))
    return LetterModel([text], A, 2), LetterModel([text], A, 0)


@cache
def guarded_menu(n, family):
    moves = rows_for(n, family, family != "free")
    return {r: tuple(row for row in moves if legal_guard(row, r, BANK)) for r in BANK}


def source_codelength(frame, model, lang, arm):
    # Integrate one-step conditional entropy at each depth. These draws use
    # different seeds and are never encrypted or graded.
    accum = np.zeros(1 + frame.class_count)
    for s in range(256):
        text, _ = frame.samples(model, rng("source-rate", lang, arm, s))
        for i, (context, excluded) in enumerate(zip(frame.previous, frame.exclude, strict=True), 1):
            row = model.probabilities(tuple(text[j] for j in context))
            probs = [p for k, p in enumerate(row) if all(k != text[j] for j in excluded)]
            total = sum(probs)
            accum[i] += -sum(p / total * log2(p / total) for p in probs)
    return np.cumsum(accum / 256).tolist()


def null_cost(frame, n):
    # A reset tree drawn uniformly from all no-double packets with these forks.
    # Copies share source letters but generally use different physical nodes.
    children = defaultdict(int)
    costs = [0.]
    for parent, _, _, _ in frame.nodes:
        choices = n - int(parent >= 0) - children[parent]
        costs.append(costs[-1] + log2(choices))
        children[parent] += 1
    return [costs[end] for end in frame.end_at]


def predictions(frame):
    entropy = {(lang, arm): source_codelength(frame, model, lang, arm)
               for lang in LANGUAGES
               for arm, model in zip(("natural", "shuffle"), models(lang), strict=True)}
    out = []
    for n, family, lang, arm in product(DECKS, FAMILIES, LANGUAGES, ("natural", "shuffle")):
        if family == "free":
            sizes = [(n-A)*factorial(n-1)]*A
            count_keys = free_count(n, A, guarded=True)[0]
        else:
            menus = guarded_menu(n, family)
            sizes = [len(menus[site]) for site in BANK]
            assert min(sizes) > 0
            # The fixed bank has no nontrivial rotation at any declared N.
            assert all({(r + j) % n for r in BANK} != set(BANK) for j in range(1, n))
            count_keys = factorial(n) * factorial(A) * prod(sizes)
        bits = log2(count_keys)
        h = entropy[lang, arm]
        q = null_cost(frame, n)
        crossing = next((i for i, (qc, hc) in enumerate(zip(q, h, strict=True))
                         if qc-hc >= bits), None)
        out.append(dict(n=n, family=family, lang=lang, arm=arm, menu_sizes=sizes, key_bits=bits,
                        independent_source_H=h[-1]/frame.class_count,
                        source_alphabet_D=log2(A)-h[-1]/frame.class_count,
                        guarded_tree_average_D=(q[-1]-h[-1])/frame.class_count,
                        predicted=crossing))
    return out


def make_plant(frame, n, family, lang, seed, arm):
    natural, _ = models(lang)
    truth, _ = frame.samples(natural, rng("text", n, lang, seed))
    if arm == "shuffle":
        original = truth
        truth = frame.shuffle(original, rng("shuffle", n, lang, seed))
        assert sorted(truth) == sorted(original) and truth != original
    source = rng("key", n, family, lang, seed)
    q, bank = source.sample(range(n), n), source.sample(BANK, A)
    rows = [source.choice(guarded_menu(n, family)[r]) for r in bank]
    if family != "free":
        assert all(row != tuple(range(n)) for row in rows)
    assert all(legal_guard(row, r, bank) for row, r in zip(rows, bank, strict=True))
    text = frame.expand(truth)
    cipher = emit(text, q, rows, bank)
    assert independent_decrypt(cipher, q, rows, bank) == text
    assert open_forks(text) == open_forks(cipher) == list(frame.forks)
    assert all(text[i][p] == text[j][q] for (i, p), (j, q) in frame.copies)
    assert all(x != y for body in cipher for x, y in zip(body, body[1:]))
    glyphs = [cipher[i][p] for _, _, i, p in frame.nodes]
    digest = sha256(bytes(g for body in cipher for g in body)).hexdigest()
    return truth, glyphs, digest


def compare_series():
    """Check prefix sets against separate exact single counts off the ladder."""
    from un1893_source import Frame
    from itertools import permutations
    from un1893_core import menu
    frame = Frame((4, 4), ((0, 1, 1),), (((0, 2), (1, 3)),))
    n, a = 4, 3
    bank = (0, 1, 2)
    q = (1, 3, 0, 2)
    truth = (0, 1, 2, 2, 1, 0)
    assert len(truth) == frame.class_count
    out = {}
    for family, mode in (("L1249", 2), ("W4", 2), ("free", 3)):
        legal = {r: [row for row in menu(n, family)
                     if (family == "free" or row != tuple(range(n))) and legal_guard(row, r, bank)]
                 for r in bank}
        rows = [legal[r][i % len(legal[r])] for i, r in enumerate(bank)]
        sample = emit(frame.expand(truth), q, rows, bank)
        glyphs = [sample[m][p] for _, _, m, p in frame.nodes]
        mask = sum(1 << r for r in bank) if mode == 2 else 0
        last = frame.class_count
        paths, receipt = count(frame, n, a, family, glyphs, 2, 12, mode, bank=mask, pairs=False,
                               exclude_identity=mode == 2, last_dose=last)
        assert receipt["exact"]
        exhaustive = []
        for dose in range(2, last+1):
            separate, metrics = count(frame, n, a, family, glyphs, dose, 12, mode, bank=mask,
                                      pairs=False, exclude_identity=mode == 2)
            derived = {path[:dose] for path in paths if len(path) >= dose}
            assert metrics["exact"] and derived == set(separate), (family, dose, derived, set(separate))
            exhaustive.append(len(derived))
        # Replay every labelled coordinate tuple independently for the longest dose.
        physical = set()
        for reset in permutations(range(n)):
            for ordered_bank in permutations(bank):
                inverse_rows = [legal[r] for r in ordered_bank]
                for moves in product(*inverse_rows):
                    text = independent_decrypt(sample, reset, moves, ordered_bank)
                    if text is None:
                        continue
                    vals = tuple(text[m][p] for m, p in frame.first)
                    if frame.expand(vals) == text:
                        physical.add(canonical(vals, "free"))
        assert {p for p in paths if len(p) == last} == physical
        out[family] = exhaustive
    return out


def freeze():
    start = cpu()
    checkpoint("STAGE2_START")
    compile_census()
    checks = compare_series()
    frame = framing()
    forecast = predictions(frame)
    dependencies = [
        Path(__file__).resolve(), SOURCE, ROOT / "scripts/us1895_common.py",
        ROOT / "scripts/us1895_census.py", ROOT / "scripts/us1895_diagnose.py",
        ROOT / "scripts/un1893_core.py", ROOT / "scripts/un1893_count.py",
        ROOT / "scripts/un1893_source.py", ROOT / "scripts/un1893_budget.py",
        ROOT / "scripts/fm1577_common.py",
        *(ROOT / SOURCES[lang]["train"][0] for lang in LANGUAGES),
        ROOT / "results/unicity_1893_20261127/un1893_FREEZE.json",
    ]
    checkpoint(
        "FREEZE", sizes=DECKS, names=A, groups=GROUPS, languages=LANGUAGES, seeds=SEEDS,
        families=FAMILIES, read_bank=BANK, floors=FLOORS, cases_cpu=CASE_CPU, points_cpu=POINT_CPU,
        terminal_projection_cap=PROJECTION_CAP, pilot_cpu=PILOT_BUDGET, stage_cpu_ceiling=MAIN_BUDGET,
        counter_controls=checks, input_pins=[pin(path) for path in dependencies],
        synthetic_geometry="Step 1893's nine-message 203-class reset tree with six copy windows.",
        alphabet_choice="Use three reduced groups at every size, holding source constant while "
                        "the deck grows. Six names cannot meet the no-double guard at N=6. "
                        "Four increase the free coordinate load from 120*360^3 to 360*240^4 "
                        "(over 200-fold); five give 720*120^5 and no reader-compatibility "
                        "pruning after the first observation. Keep the smallest alphabet "
                        "that supports the frame's three-way forks and measure its redundancy.",
        prior="Supply a fixed unordered bank for the narrow families, permute its names uniformly, "
              "randomize reset and select legal nonidentity rows uniformly and independently. "
              "The free complete action is arbitrary subject to the same guard. Fix its reset "
              "gauge exactly and use the reachable-action behavior count.",
        correction="Predict first integer L with Q(L)-H(L) >= log2 K. Q is uniform no-double "
                   "ciphertext trie code length with distinct fork siblings. H is conditional "
                   "source-model code length estimated with 256 independent source-rate seeds, "
                   "charging each independent class once. Count names in K once, and exact distinct "
                   "named texts on replay. No endpoint-tuned replay entropy subtraction.",
        predicts=forecast,
        crossing="The first integer dose in the sustained strictly best suffix ending at 203. "
                 "A native series must exhaust its floor count and every extension. A floor "
                 "failure followed by an exact strictly best suffix fixes the crossing. "
                 "A nonstrict exhausted 203 is a strict lower bound; a cap leaves a bracket "
                 "or unknown, never a calibrated finite crossing.",
        power="At N=6 require in EACH language at least two of three paired seeds to prove free "
              "needs strictly more letters than L1249, and at least two of three to prove "
              "the L1249 unigram-scored shuffle needs more letters than its matched natural arm "
              "in the predicted direction. A fully exhausted nonstrict lower bound can separate "
              "from a finite strict crossing. A native cap never supplies pilot separation.",
        main="Only run N=7,8 if N=6 passes pilot. Run N=9 only if all N=8 cells have resolved "
             "crossings and N=8 uses under half the remaining CPU on entry to N=8. "
             "At largest reached N require an exact median crossing from three measured seeds "
             "and median/prediction in [2/3,1.5] in at least 5/6 cells. A qualifying cell must "
             "have finite median ratios at all earlier sizes and no ratio may rise between "
             "adjacent sizes with finite medians.",
        cpu_seconds=cpu()-start)


def verify_freeze():
    spec = read(FREEZE)
    for item in spec["input_pins"]:
        verify(item)
    remote = subprocess.check_output(["git", "show", f"origin/main:{FREEZE.relative_to(ROOT)}"])
    assert remote == FREEZE.read_bytes()
    return spec


def score_dose(frame, lang, arm, truth, canonical_texts, dose):
    model = models(lang)[arm == "shuffle"]
    grader = Scores(frame, model, dose)
    target = float(grader.evaluate(np.asarray([truth[:dose]], dtype=np.int8))[0])
    truth_shape = canonical(truth[:dose], "free")
    assert truth_shape in canonical_texts
    named = better = ties = better_other_shape = tied_other_shape = 0
    for batch, texts, width in named_batches(dict.fromkeys(canonical_texts, None), A, "free", dose):
        scores = (grader.evaluate(texts)-target).reshape(-1, width)
        own = [i for i, (pattern, _) in enumerate(batch) if pattern == truth_shape]
        b = int(np.sum(scores > 1e-9))
        t = int(np.sum(np.abs(scores) <= 1e-9))
        named += len(texts)
        better += b
        ties += t
        if own:
            b -= int(np.sum(scores[own[0]] > 1e-9))
            t -= int(np.sum(np.abs(scores[own[0]]) <= 1e-9))
        better_other_shape += b
        tied_other_shape += t
    assert ties >= 1
    return dict(dose=dose, shapes=len(canonical_texts), named=named, better=better, ties=ties-1,
                better_other_shape=better_other_shape, tied_other_shape=tied_other_shape)


def one_case(frame, n, family, lang, seed, arm, available):
    start = cpu()
    truth, glyphs, digest = make_plant(frame, n, family, lang, seed, arm)
    mode = 3 if family == "free" else 2
    bank = 0 if mode == 3 else sum(1 << r for r in BANK)
    attempts, curve = [], []
    upper = lower = None
    exact = False
    last = frame.class_count
    for floor in FLOORS:
        clock()
        limit = min(CASE_CPU[family], available) - (cpu()-start)
        if limit < 3:
            break
        paths, receipt = count(frame, n, A, family, glyphs, floor,
                               min(POINT_CPU[family], limit-1), mode, bank=bank, pairs=False,
                               exclude_identity=mode == 2, output_cap=PROJECTION_CAP, last_dose=last)
        attempts.append(dict(low=floor, high=last, **receipt))
        if not receipt["exact"]:
            break
        for dose in range(last, floor - 1, -1):
            exists = {p[:dose] for p in paths if len(p) >= dose}
            row = score_dose(frame, lang, arm, truth, exists, dose)
            curve.append(row)
            if row["better"] or row["ties"]:
                lower = dose
                exact = upper is not None
                break
            upper = dose
        if lower is not None:
            break
        if upper == 1:
            lower, exact = 0, True
            break
        last = floor - 1
    return dict(n=n, family=family, lang=lang, seed=seed, arm=arm, plant_sha256=digest,
                crossing=upper if exact else None, lower_exclusive=lower, upper_inclusive=upper,
                attempts=attempts, curve=curve, cpu_seconds=cpu()-start)


def power(rows, forecast):
    index = {(r["family"], r["lang"], r["seed"], r["arm"]): r for r in rows}
    predictions = {(r["family"], r["lang"], r["arm"]): r["predicted"]
                   for r in forecast if r["n"] == 6}
    tests = []
    for lang, seed, kind in product(LANGUAGES, SEEDS, ("free", "shuffle")):
        narrow = index.get(("L1249", lang, seed, "natural"), {})
        key = ("free", lang, seed, "natural") if kind == "free" else ("L1249", lang, seed, "shuffle")
        other = index.get(key, {})
        lower = other.get("lower_exclusive")
        base_cross = narrow.get("crossing")
        other_cross = other.get("crossing")
        powered = (base_cross is not None and
                   (other_cross is not None and other_cross > base_cross
                    or lower is not None and lower >= base_cross))
        predicted = predictions["L1249", lang, "natural"], predictions[key[0], lang, key[-1]]
        tests.append(dict(lang=lang, seed=seed, test=kind, demonstrated_later=powered,
                          narrow_crossing=base_cross, control_crossing=other_cross,
                          control_lower_exclusive=lower, predicted_pair=predicted,
                          predicted_later=predicted[1] is not None and predicted[0] is not None
                          and predicted[1] > predicted[0]))
    passed = all(sum(r["demonstrated_later"] and r["predicted_later"] for r in tests
                     if r["lang"] == lang and r["test"] == kind) >= 2
                 for lang, kind in product(LANGUAGES, ("free", "shuffle")))
    return dict(passed=passed, comparisons=tests)


def cells(rows, prediction_rows):
    forecast = {(r["n"], r["family"], r["lang"], r["arm"]): r["predicted"] for r in prediction_rows}
    result = []
    for n, family, lang in product(sorted({r["n"] for r in rows}), FAMILIES, LANGUAGES):
        cases = [r for r in rows if (r["n"], r["family"], r["lang"], r["arm"])
                 == (n, family, lang, "natural")]
        pred = forecast[n, family, lang, "natural"]
        exact = [r["crossing"] for r in cases if r["crossing"] is not None]
        lower = [r["crossing"] or (r["lower_exclusive"] or 0) + 1 for r in cases]
        upper = [r["crossing"] or r["upper_inclusive"] or inf for r in cases]
        middle = median(lower) if len(cases) == len(SEEDS) and median(lower) == median(upper) else None
        ratio = middle/pred if middle is not None and pred else None
        result.append(dict(n=n, family=family, lang=lang, predicted=pred, ratio=ratio,
                           exact_crossings=exact, finite_median=middle,
                           lower_bounds=[r["lower_exclusive"] for r in cases if r["crossing"] is None],
                           exact_seed_ratios=[v/pred for v in exact] if pred else [],
                           within_factor=ratio is not None and 2/3 <= ratio <= 1.5))
    return result


def run():
    start = cpu()
    spec = verify_freeze()
    budget = MAIN_BUDGET - spec["cpu_seconds"]
    checkpoint("PILOT_START")
    compile_census()
    frame = framing()
    # Finish a complete pass across seeds before optional work at a larger deck.
    rows = []
    for seed, lang, family in product(SEEDS, LANGUAGES, FAMILIES):
        for arm in ("natural", "shuffle") if family == "L1249" else ("natural",):
            remaining = PILOT_BUDGET - (cpu()-start) - 20
            if remaining < 4:
                break
            row = one_case(frame, 6, family, lang, seed, arm, remaining)
            rows.append(row)
            print(seed, lang, family, arm, row["crossing"], row["lower_exclusive"],
                  row["upper_inclusive"], round(row["cpu_seconds"], 2), flush=True)
            checkpoint("PILOT_PROGRESS", rows=rows, cpu_seconds=cpu()-start)
    pilot = power(rows, spec["predicts"])
    checkpoint("PILOT", **pilot, rows=rows, cells=cells(rows, spec["predicts"]), cpu_seconds=cpu()-start)
    for n in DECKS[1:]:
        if not pilot["passed"]:
            break
        remaining = budget - (cpu()-start) - 25
        if n == 9 and not allow_nine:
            break
        stage_start = cpu()
        checkpoint(f"N{n}_START", cpu_budget_remaining=remaining)
        for seed, lang, family in product(SEEDS, LANGUAGES, FAMILIES):
            available = budget - (cpu()-start) - 25
            if available < 5:
                break
            row = one_case(frame, n, family, lang, seed, "natural", available)
            rows.append(row)
            print(n, seed, lang, family, row["crossing"], row["lower_exclusive"],
                  row["upper_inclusive"], round(row["cpu_seconds"], 2), flush=True)
        cell_rows = cells(rows, spec["predicts"])
        subset = [r for r in cell_rows if r["n"] == n]
        checkpoint(f"N{n}", rows=[r for r in rows if r["n"] == n], cells=subset,
                   cpu_seconds=cpu()-stage_start)
        allow_nine = bool(subset) and all(r["ratio"] is not None for r in subset)
        allow_nine &= cpu()-stage_start < remaining/2
    scorecard = cells(rows, spec["predicts"])
    largest = max(r["n"] for r in rows)
    largest_rows = [r for r in scorecard if r["n"] == largest]
    rising, resolved_trajectories = [], set()
    for family, lang in product(FAMILIES, LANGUAGES):
        series = [r["ratio"] for r in scorecard if (r["family"], r["lang"]) == (family, lang)]
        if any(before is not None and after is not None and after > before
               for before, after in zip(series, series[1:])):
            rising.append((family, lang))
        if all(ratio is not None for ratio in series):
            resolved_trajectories.add((family, lang))
    passed = (pilot["passed"] and largest >= 8
              and sum(r["within_factor"] and (r["family"], r["lang"]) in resolved_trajectories
                      for r in largest_rows) >= 5 and not rising)
    checkpoint("STAGE2", status="PASSED" if passed else "PILOT_UNPOWERED" if not pilot["passed"]
               else "CALIBRATION_FAILED", largest=largest, cells=scorecard, ratio_rises=rising,
               rows_attempted=len(rows), cpu_seconds=cpu()-start+spec["cpu_seconds"])


if __name__ == "__main__":
    {"freeze": freeze, "run": run}[sys.argv[1]]()
