"""Frozen literal-pair screen, supplied-chart controls, and source shuffles."""

import json
import random
import sys
import time
import unicodedata
from collections import Counter
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import product
from pathlib import Path

from framing import ROOT, SOURCE, atlas_windows, eye_bodies, load_text, passages

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W099"))
from model import RANK, chart, tagged

RESULTS = ROOT / "results/work/W134"
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
HEAD = ("KIRJOITTI", "KIVVEE", "KIRJAN")
WORDS = ("TEKI", "PANI", "PAATEE", "PAPPEERIN")
VARIANTS = "AB"
ASSIGNMENTS = tuple(product(VARIANTS, repeat=2))
TRAIN_START = 2
HOLD_START = 24
MIN_PREDICTIONS = 3
PLANT_SEED = 1340099
NULL_SEED = 1342253
PLANT_REPLICATES = 8
NULL_REPLICATES = 399


@dataclass(frozen=True)
class Probe:
    conflict: tuple
    training_legal: bool
    predictions: tuple
    correct: int

    @property
    def exact(self):
        return not self.conflict


def write_receipt(filename, result):
    path = RESULTS / filename
    raw = json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    assert len(raw.encode("utf-8")) < 1024 ** 2
    path.write_text(raw, encoding="utf-8")


def source_pair(words=WORDS):
    teki, pani, paatee, pappeerin = words
    return {variant: unicodedata.normalize("NFC", "".join((*HEAD, verb, paatee, pappeerin)).upper())
            for variant, verb in zip(VARIANTS, (teki, pani))}


def tag_oracle(source, history="AA"):
    context = history + source
    return tuple((letter, (ALPHABET.index(context[i + 1]) - ALPHABET.index(context[i])) % 3)
                 for i, letter in enumerate(source))


def first_occurrences(sequence):
    first = {}
    return [first.setdefault(item, i) for i, item in enumerate(sequence, TRAIN_START)]


def compare(types, glyphs):
    """Use canonical first occurrences to compare the two equality partitions."""
    assert len(types) >= len(glyphs) >= HOLD_START
    type_first = first_occurrences(types[TRAIN_START:len(glyphs)])
    glyph_first = first_occurrences(glyphs[TRAIN_START:])
    conflict = ()
    for i, (t, g) in enumerate(zip(type_first, glyph_first), TRAIN_START):
        if t != g:
            conflict = (t, i, "forward") if t < i else (g, i, "inverse")
            break
    legal = not conflict or conflict[1] >= HOLD_START
    predictions = tuple((i, glyphs[first]) for i, first in enumerate(
        type_first[HOLD_START - TRAIN_START:], HOLD_START) if first < HOLD_START) if legal else ()
    return Probe(conflict, legal, predictions, sum(glyphs[i] == g for i, g in predictions))


def replay(types, glyphs):
    """Independently replay chronological bindings and all pairwise equalities."""
    forward, inverse = {}, {}
    conflict = ()
    for i in range(TRAIN_START, len(glyphs)):
        t, g = types[i], glyphs[i]
        if t in forward and forward[t][0] != g:
            conflict = (forward[t][1], i, "forward")
            break
        if g in inverse and inverse[g][0] != t:
            conflict = (inverse[g][1], i, "inverse")
            break
        forward.setdefault(t, (g, i))
        inverse.setdefault(g, (t, i))
    exact = all((types[i] == types[j]) == (glyphs[i] == glyphs[j])
                for i in range(TRAIN_START, len(glyphs)) for j in range(TRAIN_START, i))
    assert exact == (not conflict)
    legal = not conflict or conflict[1] >= HOLD_START
    known = {types[i]: glyphs[i] for i in range(TRAIN_START, HOLD_START)} if legal else {}
    predictions = tuple((i, known[types[i]]) for i in range(HOLD_START, len(glyphs))
                        if types[i] in known)
    if exact:
        assert tuple(forward[t][0] for t in types[TRAIN_START:len(glyphs)]) == glyphs[TRAIN_START:]
        assert tuple(inverse[g][0] for g in glyphs[TRAIN_START:]) == types[TRAIN_START:len(glyphs)]
    return Probe(conflict, legal, predictions, sum(glyphs[i] == g for i, g in predictions))


def judge_assignment(assignment, probes, exact_assignments):
    selected = tuple(leg[variant] for leg, variant in zip(probes, assignment))
    changes = []
    for side, (variant, trial) in enumerate(zip(assignment, selected)):
        other = dict(probes[side]["B" if variant == "A" else "A"].predictions)
        changes.extend((side, i, g, other[i]) for i, g in trial.predictions
                       if i in other and other[i] != g)
    exact = assignment in exact_assignments
    return {
        "exact": exact,
        "forced_correct": [leg.correct for leg in selected],
        "legal_changed_predictions": changes,
        "qualified": (exact and exact_assignments == [assignment] and bool(changes)
                      and all(leg.correct >= MIN_PREDICTIONS for leg in selected)),
    }


def evaluate(sources, observed):
    types = {v: tagged(source) for v, source in sources.items()}
    independent = {v: tag_oracle(source) for v, source in sources.items()}
    assert types == independent
    probes = [{v: compare(types[v], leg) for v in VARIANTS} for leg in observed]
    audited = [{v: replay(independent[v], leg) for v in VARIANTS} for leg in observed]
    assert probes == audited
    exact = [assignment for assignment in ASSIGNMENTS
             if all(leg[v].exact for leg, v in zip(probes, assignment))]
    outcomes = {"".join(assignment): judge_assignment(assignment, probes, exact)
                for assignment in ASSIGNMENTS}
    return probes, outcomes


def run_menu(sources, rows, windows, details=False):
    qualified_pairs, exact_pairs = set(), set()
    observations = []
    exact_count = qualified_count = 0
    for row in rows:
        probes, trials = evaluate(sources, windows[row.identifier])
        for outcome in trials.values():
            if outcome["exact"]:
                exact_pairs.add(row.body_pair)
                exact_count += 1
            if outcome["qualified"]:
                qualified_pairs.add(row.body_pair)
                qualified_count += 1
        if details:
            observations.append({"passage": row.identifier, "legs": row.legs, "width": row.width,
                                 "probes": [{v: asdict(p) for v, p in leg.items()} for leg in probes],
                                 "assignments": trials})
    return {"qualified_pairs": sorted(qualified_pairs), "exact_pairs": sorted(exact_pairs),
            "exact_assignments": exact_count, "qualified_assignments": qualified_count,
            "observations": observations}


def no_double(sequence):
    return all(a != b for a, b in zip(sequence, sequence[1:]))


def plants(sources, widths):
    rng = random.Random(PLANT_SEED)
    alphabet = tuple(letter for letter in ALPHABET if any(letter in s for s in sources.values()))
    rows = []
    for width, assignment in product(widths, ASSIGNMENTS):
        key = "".join(assignment)
        trials = []
        for _ in range(PLANT_REPLICATES):
            observed, full, entering = [], [], []
            for variant in assignment:
                source = sources[variant]
                history = "".join(rng.choice(alphabet) for _ in range(2))
                # W099 uses compact labels. Relabel its full chart into the Eye's 83-slot domain.
                compact = chart(alphabet, rng)
                relabel = rng.sample(range(83), len(compact))
                key_chart = {t: relabel[g] for t, g in compact.items()}
                code = tuple(key_chart[t] for t in tagged(history + source)[2:])
                inverse = {g: t for t, g in key_chart.items()}
                assert tuple(inverse[g] for g in code) == tag_oracle(source, history)
                assert "".join(inverse[g][0] for g in code) == source
                assert tuple(key_chart[t] for t in tag_oracle(source, history)) == code
                observed.append(code[:width])
                full.append(no_double(code))
                entering.append(history)
            _, outcomes = evaluate(sources, observed)
            truth = outcomes[key]
            assert truth["exact"]
            trials.append({"history": entering, "full_no_double": full,
                           "prefix_no_double": [no_double(code) for code in observed],
                           "truth": truth, "exact_assignments": [k for k, v in outcomes.items() if v["exact"]]})
        rows.append({"width": width, "assignment": key, "replicates": trials})
    return rows


def menu_null(rows, windows):
    rng = random.Random(NULL_SEED)
    controls = []
    for _ in range(NULL_REPLICATES):
        shuffled = ["".join(rng.sample(word, len(word))) for word in WORDS]
        assert all(Counter(a) == Counter(b) for a, b in zip(WORDS, shuffled))
        result = run_menu(source_pair(shuffled), rows, windows)
        result.pop("observations")
        controls.append({"words": shuffled, **result})
    return controls


def main():
    start = time.monotonic()
    assert RANK == {letter: i for i, letter in enumerate(ALPHABET)}
    hashes = {}
    gather = load_text(SOURCE, hashes)
    assert "kirjoitti kivvee kirjan / Teki paatee pappeerin" in gather
    assert "Kirjoitti kivvee kirjan / Pani paatee pappeerin" in gather
    rows = passages(hashes)
    eligible = [row for row in rows if row.width >= 27]
    sources = source_pair()
    cases = plants(sources, sorted({row.width for row in eligible}))
    plant_seconds = time.monotonic() - start
    bodies = eye_bodies(hashes)
    windows = atlas_windows(bodies, rows)
    eye = run_menu(sources, eligible, windows, details=True)
    null_start = time.monotonic()
    controls = menu_null(eligible, windows)
    elapsed = time.monotonic() - start
    score = len(eye["qualified_pairs"])
    tail = 1 + sum(len(control["qualified_pairs"]) >= score for control in controls)
    power_keys = {(case["width"], case["assignment"]) for case in cases
                  if any(plant["truth"]["qualified"] for plant in case["replicates"])}
    eye_power = [{"passage": row["passage"], "assignment": key,
                  "supported": (row["width"], key) in power_keys}
                 for row in eye["observations"] for key, trial in row["assignments"].items()
                 if trial["qualified"]]
    for path in (HERE / "paired_crib.py", HERE / "framing.py", HERE.parent / "W099/model.py"):
        hashes[str(path.relative_to(ROOT))] = sha256(path.read_bytes()).hexdigest()
    result = {
        "inputs_sha256": hashes, "sources": sources, "body_lengths": {p: len(b) for p, b in bodies.items()},
        "eligible_passages": [row.identifier for row in eligible],
        "ineligible_passages": [row.identifier for row in rows if row.width < 27],
        "eligible_body_pairs": sorted({row.body_pair for row in eligible}),
        "plant_seed": PLANT_SEED, "null_seed": NULL_SEED, "eye": eye,
        "tail_numerator": tail, "tail_denominator": 1 + len(controls), "eye_hit_power": eye_power,
        "lead": score > 0 and tail <= .05 * (1 + len(controls)) and any(r["supported"] for r in eye_power),
        "runtime_seconds": {"plant_and_setup": round(plant_seconds, 6),
                            "source_null": round(time.monotonic() - null_start, 6),
                            "total_before_write": round(elapsed, 6)},
    }
    write_receipt("primary.json", result)
    write_receipt("plants.json", cases)
    write_receipt("source_null.json", controls)
    print(json.dumps({"eligible": len(eligible), "eye": {k: v for k, v in eye.items() if k != "observations"},
                      "plant_truths": sum(len(case["replicates"]) for case in cases),
                      "plant_power_keys": sorted(power_keys), "tail": [tail, 1 + len(controls)],
                      "runtime_seconds": result["runtime_seconds"]}))


if __name__ == "__main__":
    main()
