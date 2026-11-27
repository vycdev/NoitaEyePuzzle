"""Freeze, run and grade the step 1893 toy ambiguity curves."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import factorial, log2, perm
from pathlib import Path
from statistics import median
import subprocess
import sys
from time import process_time

from un1893_core import (OUT, ROOT, WORK, clock, emit, eye_geometry, independent_decrypt,
                         menu, pin, read, receipt, shapes, start_stage, verify)
from un1893_count import anchored, census, tiny_oracle
from un1893_source import SOURCES, generator, open_forks, toy_frame, toy_models

FAMILIES = ("L1249", "W4", "free")
DECKS = (6, 7, 8)
ALPHABETS = (4, 5, 6)
SEEDS = (0, 1, 2)
DOSES = (4, 8, 16, 24, 36, 52, 75, 105, 145, 203)
CPU = {
    "natural": (0.30, 0.45, 0.70, 0.70, 1.30, 1.40, 2.10, 2.10, 2.80, 3.40),
    "shuffle": (0.22, 0.30, 0.45, 0.45, 0.60, 0.60, 0.95, 0.95, 1.50, 2.00),
    "free": (0.12, 0.14, 0.18, 0.18, 0.26, 0.26, 0.32, 0.32, 0.42, 0.60),
}
CAPS = {"natural": 800, "shuffle": 650, "free": 300}
FREEZE = OUT / "un1893_FREEZE.json"
CPU_LIMIT = 2500
TOY_AWAKE_LIMIT = 4500
PROTOCOL = """
The object counted on each observed prefix is the number of distinct named
plaintexts with at least one legal physical realizing key. For that ciphertext,
all keys yielding the same named plaintext are precisely one replay-equivalence
class, following Step 1878. Count named pairs once. Name permutations are
exhausted and their conditional probability scored without using class sizes
as prior weights. This is equal weight per realizing replay class, not equal
weight per tuple. Successful projected blocks all have an independent physical
witness. Exhaustion is required for an exact count or certified strict mode.
A stronger candidate can certify loss even before exhaustion.

This is the full 3x3 card/alphabet grid with three seeds per language and law.
The original identity move for letter 0 is retained for both small families.
W4 permits any support up to four on the other rows, including the identity.
All readers are distinct and unknown, as are the reset glyph labels. Universal
no-double and spaced-bank priors are relaxed so that the whole grid is viable,
including N=A=6 where a universal no-double bank does not exist. Free uses
arbitrary moves at every letter. It has a full coordinate renaming gauge.

The prediction is L_pred=log2(K_coord)/D with D=log2(A)-H. Both small families
have exactly (N! * (N)_A * M^(A-1))/N distinct all-input encoder behaviors.
Any relabeling of coordinates preserving a complete named-input output law must
commute with the identity-letter's bare N-cycle: its single-letter runs from all
readers identify every slot and each other action can then be queried before
such a run. Only rotations remain, so this quotient is exact over all inputs.
Free quotient is (N)_A * (N!)^A, a coordinate-key ceiling; if a slot is never
reachable from any reader under the legal full actions, extra equivalences
are possible. Finite observation equivalence is removed by projecting SAT
rather than using the generating class size to retune L_pred. The N-alphabet
random-output version is an explicit sensitivity, since log2(A) conditions on
reader compatibility while the coordinate key count includes those readers.

Toy entropy is the expected conditional source codelength per first-use class,
from 96 fixed source-only seeds. Fork siblings are distinct and normalized
sequentially, and copied classes cost zero. Main source order is two previous
letters. Shuffle permutes the same independent class letters, subject only to
fork inequalities, and uses the unigram model. Its prediction uses the same
source-only calculation with that unigram model. Source probabilities use
suffix interpolation on the pinned whole practice books.

A dose is exactly the lexicographic topological order (clock, message) over
the independent classes. At a dose the solver observes all tree nodes before
the next new class. Equal prefixes share states and copy edges share letters.
L_true is bracketed by the latest proved loss/non-strict result and the first
sustained strict mode on the sampled grid, requiring all larger doses to be
certified strict. A missing interior result does not manufacture a crossing.
For a cell to pass, at least 14 of its 27 plant intervals must lie within a
factor 1.5 of their own predicted crossings. There are four finite-threshold
cells (L1249/W4 x EN/FI) and two right-censored free controls, for six total.
A free dataset qualifies for the censored control when the prediction exceeds
203 and a different text beats or ties the true text at 203; a free cell needs
at least 14 qualifying seeds. The 5/6 gate also requires both free cells.
For the shuffle control compare predicted shift versus natural in each
small-family cell: all four must increase on the median prediction, and each
must have at least five adjudicable same-grid paired crossing intervals,
of which a majority have a strictly later shuffle crossing. A longer exact
lower bound can adjudicate a right-censored shuffle relative to a resolved
natural crossing. Unknown counts are retained as lower bounds without credit.

The per-dose CPU vectors apply to construction, enumeration and scoring.
A fixed-order round robin over each N,A,language,seed,family keeps partially
completed work replayable. The solver has a cap per call, per dose, and per
stage. One serial worker and no production reader. There is no Eye key fit,
plaintext scoring on Eye glyphs, puzzle-recovery gate credit, or authorization
to decode the Eye text from this information-budget result.
""".strip()


@cache
def predictions(frame, lang, a):
    main, null, groups = toy_models(lang, a)
    values = []
    for arm, model in (("natural", main), ("shuffle", null)):
        entropy = [frame.samples(model, generator("source-only", lang, a, arm, i))[1]
                   for i in range(96)]
        values.append(sum(entropy) / (len(entropy) * frame.class_count))
    return values, groups


def deck_bits(n, a, family):
    if family == "free":
        key_count = perm(n, a) * factorial(n)**a
    else:
        key_count = factorial(n - 1) * perm(n, a) * sum(shapes(n, family).values())**(a - 1)
    return log2(key_count)


def seed_replay(frame, n, a, family, lang, seed, arm):
    models = toy_models(lang, a)
    truth, _ = frame.samples(models[0], generator("text", n, a, lang, seed))
    if arm == "shuffle":
        old = truth
        truth = frame.shuffle(truth, generator("shuffle", n, a, lang, seed))
        assert sorted(truth) == sorted(old) and old != truth
    rng = generator("key", n, a, family, lang, seed)
    q, sites = rng.sample(range(n), n), rng.sample(range(n), a)
    if anchored(family):
        rows = [tuple(range(n)), *rng.choices(sorted(menu(n, family)), k=a - 1)]
    else:
        rows = [rng.sample(range(n), n) for _ in range(a)]
    text = frame.expand(truth)
    glyphs = emit(text, q, rows, sites)
    assert independent_decrypt(glyphs, q, rows, sites) == text
    assert open_forks(text) == open_forks(glyphs) == list(frame.forks)
    assert all(text[i][p] == text[j][q] for (i, p), (j, q) in frame.copies)
    fingerprint = sha256(bytes(g for row in glyphs for g in row)).hexdigest()
    return truth, [glyphs[m][p] for _, _, m, p in frame.nodes], fingerprint


def freeze():
    assert read(OUT / "un1893_STAGE0.json")["status"] == "PASS"
    frame, windows = toy_frame(eye_geometry()[0])
    oracle = tiny_oracle()
    return receipt("FREEZE", **clock(), prototype_oracle=oracle, formulas=PROTOCOL,
                   source_files=[pin(ROOT / name) for spec in SOURCES.values()
                                 for name in (*spec["train"], *spec["hold"])],
                   code=[pin(path) for path in sorted((ROOT / "scripts").glob("un1893_*.py"))],
                   dependency=pin(ROOT / "scripts/fm1577_common.py"),
                   precheck=pin(OUT / "un1893_STAGE0.json"),
                   doses=DOSES, deck_sizes=DECKS, alphabets=ALPHABETS, seeds=SEEDS,
                   families=FAMILIES, cpu_seconds_per_dose=CPU, cpu_limit_total=CPU_LIMIT,
                   awake_limit_stage=TOY_AWAKE_LIMIT, projection_limits=CAPS,
                   shuffles="seed 0 for each small family, language and N,A",
                   framing=dict(lengths=frame.lengths, forks=frame.forks, windows=windows,
                                classes=frame.class_count, trie_nodes=len(frame.nodes)),
                   git_base=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())


def verify_freeze():
    spec = read(FREEZE)
    remote = subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip()
    same = subprocess.check_output(["git", "show", f"{remote}:{FREEZE.relative_to(ROOT)}"])
    assert same == FREEZE.read_bytes()
    for p in [*spec["source_files"], *spec["code"], spec["dependency"], spec["precheck"]]:
        verify(p)
    return remote


def interval(curve):
    """Grid bracket for a sustained strict mode, or a certified lower bound."""
    outcomes = [(row["independent_letters"], row["model_top"]) for row in curve]
    lower = max((length for length, verdict in outcomes if verdict in ("loses", "tied")), default=0)
    upper = None
    for length, verdict in reversed(outcomes):
        if verdict != "strict":
            break
        upper = length
    return [lower, upper]


def summarize(rows):
    cells = {}
    for family, lang in product(FAMILIES, SOURCES):
        primary = [r for r in rows if (r["family"], r["lang"], r["arm"]) ==
                   (family, lang, "natural")]
        shuffled = [r for r in rows if (r["family"], r["lang"], r["arm"]) ==
                    (family, lang, "shuffle")]
        paired = {(r["n"], r["a"], r["seed"]): r for r in primary}
        matched = later = earlier = 0
        deltas = []
        for r in shuffled:
            p = paired.get((r["n"], r["a"], r["seed"]))
            if p is None:
                continue
            deltas.append(r["predicted"] - p["predicted"])
            plo, phi = p["interval"]
            slo, shi = r["interval"]
            if phi is not None and slo >= phi:
                matched += 1
                later += 1
            elif shi is not None and plo >= shi:
                matched += 1
                earlier += 1
        if family == "free":
            qualifying = sum(r["predicted"] > DOSES[-1] and r["curve"]
                             and r["curve"][-1]["independent_letters"] == DOSES[-1]
                             and bool(r["curve"][-1]["better"] or r["curve"][-1]["tied_other"])
                             for r in primary)
        else:
            qualifying = sum(lo + 1 >= r["predicted"] / 1.5 and hi is not None
                             and hi <= r["predicted"] * 1.5
                             for r in primary for lo, hi in [r["interval"]])
        dose_counts = {}
        for dose in DOSES:
            records = [p for r in primary for p in r["curve"] if p["independent_letters"] == dose]
            exact = [p["named"] for p in records if p["complete"]]
            bounds = [p["named"] for p in records]
            dose_counts[str(dose)] = dict(n=len(records), exact=len(exact),
                                         exact_range=[min(exact), max(exact)] if exact else None,
                                         lower_bound_range=[min(bounds), max(bounds)] if bounds else None,
                                         modes=dict(Counter(p["model_top"] for p in records)))
        cells[f"{family}/{lang}"] = dict(
            plants=len(primary), median_predicted=median(r["predicted"] for r in primary),
            predicted_range=[min(r["predicted"] for r in primary), max(r["predicted"] for r in primary)],
            settled=sum(r["interval"][1] is not None for r in primary),
            exact_primary_points=sum(x["exact"] for x in dose_counts.values()),
            qualifying=qualifying, passes=qualifying >= 14, dose_counts=dose_counts,
            shuffle=dict(plants=len(shuffled), median_prediction_increase=median(deltas) if deltas else None,
                         matched=matched, later=later, earlier=earlier,
                         passes=bool(deltas and median(deltas) > 0 and matched >= 5 and later > earlier)))
    passes = sum(row["passes"] for row in cells.values())
    free_control = all(cells[f"free/{lang}"]["passes"] for lang in SOURCES)
    shuffle_control = all(cells[f"{family}/{lang}"]["shuffle"]["passes"]
                          for family in FAMILIES[:2] for lang in SOURCES)
    return dict(cells=cells, cells_passed=passes, free_control=free_control,
                shuffle_control=shuffle_control, passes=passes >= 5 and free_control and shuffle_control)


def run():
    start = process_time()
    stage = clock()
    start_stage("STAGE1")
    remote = verify_freeze()
    frame, _ = toy_frame(eye_geometry()[0])
    path = WORK / "un1893_partial_curves.jsonl"
    assert not path.exists(), "Use the existing checkpoint for reporting or an explicit replay directory."
    results = []
    with path.open("x") as stream:
        for n, a, lang, seed, family in product(DECKS, ALPHABETS, SOURCES, SEEDS, FAMILIES):
            for arm in ("natural", "shuffle") if seed == 0 and family != "free" else ("natural",):
                cpu = process_time() - start
                awake = clock()["awake_seconds"] - stage["awake_seconds"]
                if cpu > CPU_LIMIT - 6 or awake > TOY_AWAKE_LIMIT - 60:
                    break
                model = toy_models(lang, a)[int(arm == "shuffle")]
                entropies, groups = predictions(frame, lang, a)
                entropy = entropies[int(arm == "shuffle")]
                K = deck_bits(n, a, family)
                plain, glyphs, digest = seed_replay(frame, n, a, family, lang, seed, arm)
                budget = "free" if family == "free" else arm
                curve = []
                for dose, cap in zip(DOSES, CPU[budget], strict=True):
                    if process_time() - start + cap > CPU_LIMIT - 1:
                        break
                    curve.append(census(frame, n, a, family, glyphs, plain,
                                        dose, model, cap, CAPS[budget]))
                row = dict(n=n, a=a, lang=lang, family=family, seed=seed, arm=arm,
                           entropy=round(entropy, 8), groups=groups, key_bits=round(K, 8),
                           predicted=round(K / (log2(a) - entropy), 7),
                           predicted_if_glyph_uniform=round(K / (log2(n) - entropy), 7),
                           ciphertext_sha256=digest, curve=curve, interval=interval(curve))
                results.append(row)
                import json
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                stream.flush()
            if len(results) % 12 == 0:
                print("Toy progress", len(results), round(process_time() - start, 2), flush=True)
    summary = summarize(results)
    # Separate compact curve files stay under the staged-artifact limit.
    for family in FAMILIES:
        receipt("CURVES_" + family.upper(), curves=[r for r in results if r["family"] == family])
    return receipt("STAGE1", **clock(), cpu_seconds=round(process_time() - start, 3),
                   freeze_verified_at=remote, cases=len(results), expected_cases=198,
                   points=sum(len(r["curve"]) for r in results), **summary)


if __name__ == "__main__":
    command = sys.argv[1]
    print({"freeze": freeze, "run": run}[command]())
