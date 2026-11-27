"""Construct and certify practice-only examples for the Eye supply shape."""

from collections import Counter, defaultdict
from dataclasses import replace
from math import floor
from statistics import median

from es1884_build import check, cpu, event, write
from es1884_load import (CELLS, INDEX, OUT, crib_reach, digest, labels_for, letter_records, load_eye,
                         pin, practice_shape, read)
from es1884_practice import conditioned_companion, merged, source_books
from es1884_rebuild import Detectors, window_records, windows_by_id
from fm1577_common import decrypt, encrypt
from fs1883_geometry import forks
from fs1883_sources import ALPHABET, encode, make_pair, rng

CRIB_SIZES = (10, 25, 50)


def rounded_error_count(count, precision, generator):
    expected = count * (1 - precision)
    base = floor(expected)
    return base + (generator.random() < expected - base)


def project_practice(plaintext, seed, bundle=None, alphabet=ALPHABET, *,
                     language=None, law=None, window_mode="eye_consistent"):
    """Keep the Eye coordinates, then plant rate-matched soft errors on practice."""
    from ortools.sat.python import cp_model

    bundle = practice_shape(plaintext, bundle)
    hard = letter_records(bundle)
    soft = letter_records(bundle, "soft")
    labels = labels_for(hard)
    groups = defaultdict(list)
    for r in soft:
        groups[r["class"]].append(r)
    id_of = {c: i for i, c in enumerate(alphabet)}
    flat = [id_of[plaintext[i][p]] for i, p in CELLS]
    mutable = {labels[INDEX[tuple(cell)]] for item in soft for cell in item["cells"]}
    mutable.update(labels[i] for i, x in enumerate(flat) if x != flat[labels[i]])

    generator = rng(f"es1884/shape/{seed}")
    chart = bundle["header"]["trimmed_chart"]
    if (language is None) != (law is None):
        raise ValueError("Specify both practice language and law, or use the pooled profile")
    profile = f"{language}/{law}" if law is not None else "pooled"
    if profile == "pooled":
        rates = {cls: r["precision"] for cls, r in bundle["header"]["precision"].items()}
    else:
        rates = bundle["header"]["soft_precision_by_stratum"][profile]
    if window_mode not in ("eye_consistent", "empirical_only"):
        raise ValueError("Unknown window error mode")
    model = cp_model.CpModel()
    representatives = {}
    originals = defaultdict(Counter)
    for k, x in zip(labels, flat, strict=True):
        if k in mutable:
            originals[k][x] += 1
    retained = []
    for k in sorted(mutable):
        x = model.new_int_var(0, len(alphabet) - 1, f"letter_{k}")
        model.add_hint(x, flat[k])
        representatives[k] = x
        for letter, count in originals[k].items():
            keep = model.new_bool_var(f"keep_{k}_{letter}")
            model.add(x == letter).only_enforce_if(keep)
            model.add(x != letter).only_enforce_if(keep.Not())
            retained.append(count * keep)

    def value(cell):
        k = labels[INDEX[tuple(cell)]]
        return representatives.get(k, flat[k])

    equalities = {}

    def same(a, b):
        p, q = sorted((labels[INDEX[tuple(a)]], labels[INDEX[tuple(b)]]))
        if p == q:
            return True
        x, y = value(a), value(b)
        if isinstance(x, int) and isinstance(y, int):
            return x == y
        if (p, q) not in equalities:
            v = model.new_bool_var(f"same_{p}_{q}")
            model.add(x == y).only_enforce_if(v)
            model.add(x != y).only_enforce_if(v.Not())
            equalities[p, q] = v
        return equalities[p, q]

    for r in hard:
        if r["relation"] == "letter_different":
            a, b = r["cells"]
            model.add(value(a) != value(b))
    targets = {}
    chosen_window_error = None
    for cls, records in sorted(groups.items()):
        precision = rates[cls]
        if precision is None:
            raise ValueError(f"Cannot plant uncalibrated {cls} records")
        wanted = rounded_error_count(len(records), precision, generator)
        if cls == "window" and window_mode == "eye_consistent":
            wanted = max(wanted, chart["minimum_window_errors"])
            if wanted == 1:
                candidates = sorted(chart["single_error_chart_compatible"])
                chosen_window_error = generator.choice(candidates)
                selected = next(r for r in records if r["id"] == chosen_window_error)
                model.add(same(*selected["cells"]) == False)
        targets[cls] = wanted
        model.add(sum(same(*r["cells"]) for r in records) == len(records) - wanted)

    windows = {w["id"]: w for w in bundle["windows"]}
    full_flags = {}
    for key, w in windows.items():
        full_flags[key] = [same((w["i"], w["s"] + k), (w["j"], w["t"] + k)) for k in range(w["n"])]
    clauses = [r for r in bundle["constraints"] if r["relation"] == "not_all_literal_windows"]
    def forbid(atoms):
        if any(a is False for a in atoms):
            return
        unknown = [a for a in atoms if a is not True]
        model.add(sum(unknown) < len(unknown))

    for r in clauses:
        forbid([a for w in r["window_ids"] for a in full_flags[w]])
        if window_mode == "eye_consistent" and "trimmed_variant" in r:
            forbid([a for w in r["window_ids"] for a in full_flags[w][9:-9]])

    model.maximize(sum(retained))
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.max_time_in_seconds = 4
    solver.parameters.random_seed = generator.randrange(2**31)
    status = solver.solve(model)
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        raise ValueError(f"Could not plant the exact shape and sampled error counts: {solver.status_name(status)}")

    output = [list(row) for row in plaintext]
    for i, p in CELLS:
        x = value((i, p))
        output[i][p] = alphabet[x if isinstance(x, int) else solver.value(x)]
    output = ["".join(row) for row in output]

    def actual(a, b):
        (i, p), (j, q) = a, b
        return output[i][p] == output[j][q]

    assert all(actual(*r["cells"]) == (r["relation"] == "letter_equal") for r in hard)
    assert all(sum(not actual(*r["cells"]) for r in records) == targets[cls]
               for cls, records in groups.items())
    literal = {w: all(actual((v["i"], v["s"] + k), (v["j"], v["t"] + k)) for k in range(v["n"]))
               for w, v in windows.items()}
    assert all(not all(literal[w] for w in r["window_ids"]) for r in clauses)
    trimmed = {w: all(actual((v["i"], v["s"] + k), (v["j"], v["t"] + k))
                      for k in range(9, v["n"]-9)) for w, v in windows.items()}
    if window_mode == "eye_consistent":
        assert all(not all(trimmed[w] for w in r["window_ids"])
                   for r in clauses if "trimmed_variant" in r)
    return output, dict(wrong_soft=targets, literal_window_flags=sum(literal.values()),
                        precision_profile=profile,
                        window_error_mode=window_mode, chosen_window_error=chosen_window_error,
                        checked_literal_clauses=len(clauses),
                        edit_minimum_certified=status == cp_model.OPTIMAL,
                        edits=sum(a != b for i, row in enumerate(plaintext)
                                  for a, b in zip(row, output[i], strict=True)))


def encrypted_header_replay(plain, law, label, pairs):
    # Reuse the control key construction without retaining its edited gap text.
    _, _, _, key = conditioned_companion(plain, law, label)
    reset, moves, sites, headers = key
    full = [[h, *(ALPHABET.index(c) for c in row)] for h, row in zip(headers, plain, strict=True)]
    cipher = encrypt(full, reset, moves, sites)
    assert decrypt(cipher, reset, moves, sites) == full
    assert len({r[0] for r in cipher}) == len(headers)
    assert forks([r[1:] for r in cipher]) == pairs
    return digest(cipher)


def stage3():
    event("stage3_start", 3)
    started = cpu()
    bundle = load_eye(verify_receipts=True)
    summary = read(OUT / "STAGE2.json")
    profiles = {key.removeprefix("natural/"): {c: vals[c]["precision"] for c in ("window", "soft")}
                for key, vals in summary["by_cohort"].items()
                if key.startswith("natural/") and key.count("/") == 2}
    assert len(profiles) == 6
    bundle["header"]["soft_precision_by_stratum"] = profiles
    write("EYE_SUPPLY.json", bundle, compact=True)
    cases = read(OUT / "PRACTICE_CASES.json")["rows"]
    pairs = [tuple(v) for v in bundle["header"]["opening_pairs"]]
    hard = letter_records(bundle)
    labels = labels_for(hard)
    eye = [crib_reach(labels, k) for k in CRIB_SIZES]
    hard_by_class = Counter(r["class"] for r in hard)
    soft_by_class = Counter(r["class"] for r in letter_records(bundle, "soft"))
    by_book = source_books(pairs)
    replay_controls = []
    reach = []
    native = Detectors() if hard_by_class["window"] else None
    for book, audit, _ in by_book:
        blocked = list(book.forbidden)
        seen = set()
        for case in cases:
            if case["lang"] != audit["language"]:
                continue
            check(3)
            law, arm, label = (case[k] for k in ("law", "arm", "label"))
            draws, used = make_pair(replace(book, forbidden=tuple(blocked)), label, pairs)
            blocked = merged(blocked + used)
            text, _ = draws[arm]
            assert digest(used) == case["source_ranges"] and digest(text) == case["plaintext_sha256"]
            if native is not None:
                cipher = encode(text, law, f"{label}/{arm}")
                assert digest(cipher) == case["glyph_sha256"]
                discovered = window_records(windows_by_id(native.scan(cipher)))
                opening_fork = [r for r in hard if r["class"] in ("opening", "fork")]
                practice_labels = labels_for(opening_fork + discovered)
                reach.append([crib_reach(practice_labels, k)["fixed"] for k in CRIB_SIZES])
            if (law, arm) in seen:
                continue
            planted, details = project_practice(text, label, bundle, language=case["lang"], law=law)
            assert forks(planted) == pairs
            cipher = encode(planted, law, f"{label}/shape-roundtrip")
            assert forks(cipher) == pairs
            assert practice_shape(cipher, bundle)["constraints"] == bundle["constraints"]
            encrypted = encrypted_header_replay(planted, law, f"{label}/shape-roundtrip", pairs)
            replay_controls.append(dict(label=label, law=law, language=case["lang"], arm=arm,
                                        glyph_sha256=digest(cipher), header_glyph_sha256=encrypted, **details))
            seen.add((law, arm))
            if native is None and len(seen) == 6:
                break
    if not reach:
        assert set(hard_by_class) == {"opening", "fork"}
        assert all(c["natural_partitions"][0] == [len(set(labels)), 0] for c in cases)
        reach = [[r["fixed"] for r in eye] for _ in cases]
    practice = [median(values) for values in zip(*reach, strict=True)]
    practice_bounds = [[min(values), max(values)] for values in zip(*reach, strict=True)]
    assert len(replay_controls) == 12 and len(reach) == len(cases)
    write("RECIPE.json", dict(
        schema="es1884-recipe-v1", bundle=pin(OUT / "EYE_SUPPLY.json"),
        calibration=pin(OUT / "STAGE2.json"), projector=pin("scripts/es1884_recipe.py"),
        coordinates="Reuse every bundle coordinate and class. Pass rows in E1, W1, E2, W2, E3, W3, E4, W4, E5 order.",
        hard_letter_classes=dict(hard_by_class),
        soft_letter_classes={cls: dict(records=n, precision=summary["table"][cls]["precision"],
                                       error_rate=1-summary["table"][cls]["precision"])
                             for cls, n in soft_by_class.items()},
        soft_precision_by_stratum=profiles,
        window_error_policy=dict(
            default="eye_consistent", structural_receipt=bundle["header"]["trimmed_chart"]["receipt"],
            floor=1, fraction=1/soft_by_class["window"],
            rule="Use the larger of the empirical stochastic-rounding result and one error. For one error, sample uniformly from the ten chart-compatible single releases. Preserve the five trimmed-literal prohibitions.",
            empirical_only="Optional calibration control. Samples the measured window error count without the Eye-specific chart floor or the strengthened trimmed-window clauses."),
        conditional_physical_classes={
            "header": "Check first-move pull equalities only on the encrypted-header branch and when the hidden opening premise is supplied. The opaque-header branch uses the body-reset opening/fork letter contract.",
            "guard": "A forbidden pair or n-ary guard acts on full literal-window flags. A chart guard can apply only with its literal flank premises. Recompute any physical glyph witnesses on the practice ciphertext before relying on them as deck facts."},
        method=[
            "Freeze source mixture, law, budget, rate mode, seed, and scoring for the separate panel. Draw an exact-tree practice source from pinned text.",
            "As evaluator, call project_practice with independent seeds and the planted language and law. It fixes hard ties, samples error counts by stochastic rounding, applies the one-error Eye chart floor for windows, and realizes the counts jointly. It enforces the literal-flag clauses and seeks to preserve the source letters.",
            "Re-encrypt known-key practice plaintext and independently round-trip it. Bind the ciphertext with practice_shape and provide the same frozen coordinate records. Keep the planting witness, wrong-edge identities and key with the evaluator.",
            "In the solver, treat only the hard letter records as equality/disequality supply. Use soft classes as retractable hints at their empirical rates. Keep physical conditions separate.",
            "If using a crib, give the actual practice letters at the frozen E1 seed cells, once per hard class. Assumptions, sealed nulls and the owner's recovery gate remain part of any later run."],
        precision_policy="Use the measured language-and-law rates for the matching practice stratum. The projector also accepts the pooled profile when both parameters are omitted. Correlated assertions make Wilson intervals descriptive. The free law has much lower post-fork precision than L1249 or W4.",
        crib=dict(rule="First k distinct hard classes encountered down E1. The 24-letter E1/W1/E2 opening is shared. Cribs of length 25 or 50 extend it down E1.",
                  eye=eye, practice_median=practice, practice_bounds=practice_bounds,
                  practiced_decks=len(reach), engine="Step 1768 partition and closure",
                  known_eye_letters=0),
        validation=dict(projections=replay_controls,
                        projected_roundtrip_body_cells=2*len(replay_controls)*sum(map(len, text)),
                        projected_roundtrip_header_cells=len(replay_controls)*len(text),
                        precise_scope="All projections are practice-only. Eye records serve only as coordinate templates and logical constraints."),
        gate_authorization=False))
    event("stage3_checkpoint", 3, cpu_seconds=round(cpu()-started, 4),
          eye_reach=[r["fixed"] for r in eye], practice_median=practice,
          shape_controls=len(replay_controls))


if __name__ == "__main__":
    stage3()
