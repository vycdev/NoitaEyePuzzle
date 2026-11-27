"""Run the staged Noita window-image persistence practice experiment."""

from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from random import Random
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from pe1952_detector import MAX_OFFSET, MINIMUM, TRIM, VERSION, detect, toys
from rh1951_run import deck_counts, seeds as historical_seeds
from rh1951_sources import FreshSources
import rt1948_run as old
from se1944_runtime import FRAME_PATH, GEOMETRY_PATH, LOWFLOOR, TRIM_PATH

OUT = ROOT / "results/relabelpersist_1952_20261127"
WORK = OUT / "generated"
HISTORY = ROOT / "results/returnhold_1951_20261127"
PRIOR = ROOT / "results/returnties_1948_20261127"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
RECIPE = "1946-T"
GROUPS = {"advance-dominant": ("Separator16", "Separator32", "Shared2-75", "Shared2-875"),
          "per-letter": ("L1249", "W4")}
MAX_PLANTED_GAP = 8
FLANK = 30
CLUSTERS = (((0, 1, 2), 28), ((6, 7, 8), 24), ((3, 5), 13))
G = 2 * TRIM + MAX_PLANTED_GAP
TARGET = 7
SHARED_BAND = (20, 30)
DRAWS = 10_000
DEV = 12
PILOT = 20


def remaining():
    start = read(OUT / "START.json")
    left = start["hard_awake_seconds"] - (awake() - start["start_awake"])
    if left <= 0:
        raise TimeoutError("Step 1952 reached its awake-time limit")
    return left


def elapsed():
    return read(OUT / "START.json")["hard_awake_seconds"] - remaining()


def checkpoint(stage, status, **fields):
    record = dict(status=status, utc=utc(), awake_seconds=round(elapsed(), 3),
                  process_cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / f"{stage}.json", record)
    print(stage, status, record["awake_seconds"], flush=True)
    return record


def seed(label):
    return int.from_bytes(sha256(f"{VERSION}/{label}".encode()).digest()[:8], "big")


def old_books():
    return read(HISTORY / "rh1951_SOURCES.json")["books"]


@lru_cache
def sources():
    def public_body(spec):
        path = ROOT / spec["raw"]["path"]
        alternate = LANE2 / spec["raw"]["path"]
        if not path.is_file() and alternate.is_file():
            verify(spec["raw"], alternate)
            path = WORK / f"rt1948_pg{spec['id']}.txt"
            if not path.exists():
                path.write_bytes(alternate.read_bytes())
        with patch.object(old, "WORK", WORK):
            return old.verified_book(spec)

    with patch("rh1951_sources.named_body", public_body):
        return FreshSources(old_books())


def stage0():
    frame, _, geometry = old.framing()
    assert geometry["windows"] == 18 and read(TRIM_PATH)["trim"] == TRIM
    previous = LANE2 / "results/recoverafter_1941_20261127/FREEZE.json"
    archive = read(previous)
    if archive is None:
        previous = ROOT / previous.relative_to(LANE2)
        archive = read(previous)
    assert archive
    pins = [spec for spec in archive["dependencies"]
            if spec["path"] in ("scripts/ra1941_model.py", "scripts/ra1941_sim.cpp",
                                "scripts/fm1577_common.py")]
    assert len(pins) == 3
    for spec in pins:
        verify(spec)

    old_seeds = read(HISTORY / "rh1951_SEEDS.json")["holdout"]
    old_decks = {row["label"]: row for row in read(HISTORY / "rh1951_DECKS.json")}
    rule = read(HISTORY / "rh1951_PROTOCOL.json")["rule_predicate"]
    replay = {}
    with patch("rh1951_run.remaining", remaining):
        for recipe in old.RECIPES:
            spec = next(row for row in old_seeds if row["recipe"] == recipe)
            row = deck_counts(sources(), spec, rule)
            assert row == old_decks[spec["label"]], (recipe, row, old_decks[spec["label"]])
            replay[recipe] = row
    assert list(map(len, sources().draw(old_seeds[0]))) == frame["lengths"]
    checkpoint("STAGE0", "PASS", eye_input_reads=0, exact_repeat=False,
               free_bytes=free_disk(), historical_geometry=geometry,
               ledger_terms=["persistence", "resumption", "image survival", "RESYNC1277",
                             "PDSHAPE1308", "relabel with break/gap"],
               prior_scopes={"1277": "stateless adjacent image sets",
                             "1308": "post-divergence agreement profile",
                             "1944": "shared cycles in window maps",
                             "1946": "literal return, shifted offset and loss events",
                             "1948/1951": "letter ties in literal glyph runs"},
               map_checked=True, historical_decks_replayed=replay,
               historical_law_deck_summaries=12, lane2_1941_freeze=pin(previous),
               verified_1941_dependencies=pins)


def specs(cohort, count):
    books = old_books()[RECIPE]
    rows = []
    for index in range(count):
        label = f"{cohort}/{index:02d}"
        slot = index % len(books)
        rows.append(dict(label=label, recipe=RECIPE, book=str(books[slot]["id"]),
                         q_eighths=old.QS[(index // len(books) + slot) % len(old.QS)],
                         source_seed=seed(f"{label}/source"), bank_seed=seed(f"{label}/bank"),
                         replacement_seed=seed(f"{label}/replacement"),
                         move_seeds={law: seed(f"{label}/{law}") for law in old.LAWS}))
    return rows


def freeze():
    earlier = read(PRIOR / "rt1948_SEEDS.json")
    earlier_intake = read(PRIOR / "rt1948_INTAKE_SEEDS.json")["specs"]
    earlier_holdout = read(HISTORY / "rh1951_SEEDS.json")
    logged = {
        **{f"1948/{name}": historical_seeds(rows) for name, rows in earlier.items()},
        "1948/intake": historical_seeds(earlier_intake),
        "1951/holdout": historical_seeds(earlier_holdout["holdout"]),
        "1951/analysis": [earlier_holdout["bootstrap"], earlier_holdout["shuffle"]],
    }
    for prior in ("SEEDS", "PLANTED_SEEDS"):
        old_plan = read(OUT / f"{prior}.json")
        logged[prior] = [*historical_seeds(old_plan["validation"] + old_plan["pilot"]),
                         old_plan["predictive"], old_plan["eye_null"]]
    cohorts = {"validation": specs("disjoint/validation", DEV),
               "pilot": specs("disjoint/pilot", PILOT)}
    extras = {"predictive": seed("disjoint/predictive"), "eye_null": seed("disjoint/eye/nulls")}
    fresh = [*historical_seeds(cohorts["validation"] + cohorts["pilot"]), *extras.values()]
    assert len(set(fresh)) == len(fresh)
    assert all(not set(fresh).intersection(values) for values in logged.values())
    write(OUT / "DISJOINT_SEEDS.json",
          dict(**cohorts, **extras, compared={k: len(v) for k, v in logged.items()}))
    detector = ROOT / "scripts/pe1952_detector.py"
    predecessor = next(p for p in read(OUT / "PLANTED_FREEZE.json")["code"]
                       if p["path"] == str(detector.relative_to(ROOT)))
    paths = [FRAME_PATH, GEOMETRY_PATH, LOWFLOOR, TRIM_PATH, ROOT / old.FREEZE,
             HISTORY / "rh1951_SOURCES.json", OUT / "DISJOINT_SEEDS.json",
             OUT / "STAGE1.json", OUT / "PLANTED_STAGE1.json"]
    scripts = ("pe1952_detector", "pe1952_practice", "cz1759_model", "rt1948_run",
               "rh1951_sources", "rh1951_run", "rx1946_panels", "se1944_practice",
               "ra1941_model", "el1774_model", "nj1775_model", "fm1577_common",
               "ft1578_runtime", "ls1748_data", "nj1775_run")
    write(OUT / "DISJOINT_FREEZE.json", dict(
        version=VERSION, anchor="Exact 1929/1933 signature_hits guards including opening cuts, "
        "three repeated positions, left maximality and the cap on literal agreement. No additional anchor.",
        minimum=MINIMUM, trim=TRIM, offsets=[-MAX_OFFSET, MAX_OFFSET],
        link="Consecutive anchors on one pair/offset with at least one intervening untrimmed clock. "
        "No bijection across both trimmed flanks and the interval between them. Report both gap "
        "lengths. The statistic and truth audit use trimmed endpoints. Retain empty intersections.",
        correction=dict(predecessor=predecessor, reason="Trimming previously created apparent gaps "
                        "between overlapping or abutting raw windows. This violates the requested "
                        "separation by a break. Keep the same anchor minimum and trim."),
        truth="On all validation related-deck links compare the observed survivor set on the shared "
        "domain to equality of true relative images at the two gap boundaries. Require >=95% pooled "
        "with some shared-domain support. Record full flank chart and planted alignment "
        "agreement separately. Repeat the set audit on the pilot.",
        base_recipe="1946-T uses 1941 T(q) edit probabilities, the shared 1944 opening tree and "
        "the 18 published copy placements, with the corresponding four public 1951 editions. "
        "The first 72 base panels yielded zero qualifying links, so the new source overrides "
        "part of the body after the original forks to plant actual resumes.",
        planted_recipe=dict(clusters=CLUSTERS, flank_length=FLANK, max_break_length=MAX_PLANTED_GAP,
                            layouts="Seven pairwise resumes from two triples and one pair. Each "
                            "arm starts one clock later than its predecessor within the cluster.",
                            gap="One uniformly drawn length per cluster, with distinct first-gap "
                            "letters and the inherited T(q) substitutions independently on the "
                            "other later-arm cells. Both flanks are exact source copies.",
                            seed="SHA256 namespace of source seed followed by /gap-planting."),
        decks_per_law={"validation": DEV, "pilot": PILOT}, law_groups=GROUPS,
        G=G, G_basis="Eight is the maximum planted break and the mean edit waiting time at "
        "the slowest T(q) rate (1/8). Add eight nominally trimmed flank positions.",
        statistic="Sum of surviving image counts divided by sum of shared-domain counts "
        "on links with 1 <= trimmed gap <= G.",
        prediction={"links": TARGET, "shared_glyph_band": SHARED_BAND, "resamples": DRAWS,
                    "sampling": "Sample seven distinct links uniformly within each law's "
                    "pooled eligible links, accepting totals of 20 to 30 shared glyphs. Keep all law "
                    "weights equal within groups. Empirical central 90% using nearest ranks.",
                    "dependence": "Links can share decks or windows. Draw without replacement within a "
                    "replicate and report contributing deck counts. This is a pooled event prediction."},
        matched_control="Replace one message with unrelated same-book text preserving its original "
        "common opening and exact fork lengths. Test each pair i<j once with j replaced, "
        "and count all detector links at every gap against unchanged panels (and report <=G separately).",
        success="Known-key truth threshold, then disjoint central 90% intervals for the two equal-law "
        "groups OR direction-free group AUC >=.85, AND at most 10% as many replacement links.",
        eye_access="Zero until the practice gate passes and the freeze and predictive tables are pushed. "
        "The unexamined outcome is image survival across same-offset breaks. Used published window "
        "coordinates, trims, source geometry and the owner's event-count planning approximation.",
        inputs=[pin(path) for path in paths],
        code=[pin(ROOT / f"scripts/{path}.py") for path in scripts],
    ))


def deck_trace(text, key, cipher):
    """Independently push physical positions and verify every glyph read."""
    reset, rows, readers = key
    size = len(reset)
    pushes = []
    for row in rows:
        push = [None] * size
        for new, previous in enumerate(row):
            push[(previous + 1) % size] = new
        assert None not in push
        pushes.append(push)
    states = []
    for words, glyphs in zip(text, cipher, strict=True):
        deck = reset
        path = [deck]
        for letter, glyph in zip(words, glyphs, strict=True):
            assert deck[readers[letter]] == glyph
            new = [None] * size
            for slot, next_slot in enumerate(pushes[letter]):
                new[next_slot] = deck[slot]
            deck = new
            path.append(deck)
        states.append(path)
    return states, pushes


def gap_product(word, pushes):
    positions = list(range(len(pushes[0])))
    for letter in word:
        positions = [pushes[letter][position] for position in positions]
    return positions


def plant_resumes(text, spec):
    rng = Random(seed(f'{spec["source_seed"]}/gap-planting'))
    planted = [row.copy() for row in text]
    geometry, flanks = [], []
    for cluster, start in CLUSTERS:
        gap = rng.randint(1, MAX_PLANTED_GAP)
        width = 2 * FLANK + gap
        template = text[cluster[0]][start:start + width]
        first_gap_letter = template[FLANK]
        unused = [letter for letter in range(27) if letter != first_gap_letter]
        fork_letters = [first_gap_letter, *rng.sample(unused, len(cluster) - 1)]
        for offset, (message, letter) in enumerate(zip(cluster, fork_letters, strict=True)):
            first = start + offset
            assert first + width <= len(planted[message])
            copy = template.copy()
            copy[FLANK] = letter
            if offset:
                for t in range(FLANK + 1, FLANK + gap):
                    if rng.randrange(8) < spec["q_eighths"]:
                        allele = rng.randrange(26)
                        copy[t] = allele + (allele >= template[t])
            planted[message][first:first + width] = copy
        for (a, i), (b, j) in combinations(enumerate(cluster), 2):
            left, right = start + a, start + b
            geometry.append((i, j, right - left, left + FLANK, gap))
            flanks.extend([(i, left, j, right, FLANK),
                           (i, left + FLANK + gap, j, right + FLANK + gap, FLANK)])
    assert old.prefix_lengths(planted) == sources().pairs and len(geometry) == 7
    return planted, geometry, flanks


def audit_link(link, text, cipher, states, pushes):
    i, j = link.pair
    a, b = link.before
    c, d = link.after
    o = link.offset
    left, right = states[i], states[j]
    old = dict(zip(left[b], right[b + o], strict=True))
    new = dict(zip(left[c], right[c + o], strict=True))
    # Independently follow the slot of each pre-gap card forward, ignoring
    # glyph names, through each of the two planted move sequences.
    left_word, right_word = text[i][b:c], text[j][b + o:c + o]
    pa, pb = gap_product(left_word, pushes), gap_product(right_word, pushes)
    fixed = {glyph for glyph, next_a, next_b in zip(left[b], pa, pb, strict=True)
             if next_a == next_b}
    assert fixed == {g for g in old if old[g] == new[g]}
    expected = sorted(set(link.shared) & fixed)
    chart_correct = (
        all(old[g] == h for g, h in zip(cipher[i][a:b], cipher[j][a + o:b + o], strict=True))
        and all(new[g] == h for g, h in zip(cipher[i][c:d], cipher[j][c + o:d + o], strict=True)))
    true_copies = (text[i][a:b] == text[j][a + o:b + o]
                   and text[i][c:d] == text[j][c + o:d + o])
    differing = sum(x != y for x, y in zip(left_word, right_word, strict=True))
    return dict(survivor_set_exact=tuple(expected) == link.survivors, true_survivors=expected,
                both_flank_charts_exact=chart_correct, both_true_copies=true_copies,
                net_disturbed=len(old) - len(fixed), differing_letters=differing)


def replacement(spec, text, replaced):
    """Same tree-preserving replacement as 1951 for any chosen right arm."""
    source = sources()
    corpus = source.corpora[spec["book"]]
    rng = Random(seed(f'{spec["replacement_seed"]}/{replaced}'))
    adjacent = [(j if i == replaced else i, depth) for i, j, depth in source.pairs
                if replaced in (i, j)]
    deepest = max(depth for _, depth in adjacent)
    blocked = {text[j][depth] for j, depth in adjacent if depth == deepest}
    original = text[replaced]
    for _ in range(256):
        start = rng.randrange(len(corpus) - len(original) + 1)
        substitute = original[:deepest] + list(corpus[start + deepest:start + len(original)])
        if substitute[deepest] not in blocked:
            changed = text.copy()
            changed[replaced] = substitute
            assert old.prefix_lengths(changed) == source.pairs
            return changed
    raise ValueError("No replacement preserved every prefix depth")


def sample(rows, controls):
    result = []
    for spec in rows:
        remaining()
        text, plant_geometry, flanks = plant_resumes(sources().draw(spec), spec)
        replaced = [(j, replacement(spec, text, j)) for j in range(1, len(text))] if controls else []
        for law in old.LAWS:
            key = old.practice_key(law, spec["bank_seed"], spec["move_seeds"][law])
            cipher = old.roundtrip(text, key)
            assert old.prefix_lengths(cipher) == sources().pairs
            assert not old.physical_windows(dict(n=83, ciphertext=cipher),
                                            dict(q=key[0], T=key[1], plaintext=text), flanks)
            windows, links = detect(cipher)
            states, pushes = deck_trace(text, key, cipher)
            clean = [dict(asdict(link), gap=link.gap,
                          **audit_link(link, text, cipher, states, pushes)) for link in links]
            null = []
            null_windows = 0
            for j, null_text in replaced:
                null_cipher = old.roundtrip(null_text, key)
                assert all(null_cipher[k] == cipher[k] for k in range(len(cipher)) if k != j)
                assert old.prefix_lengths(null_cipher) == sources().pairs
                found, null_links = detect(null_cipher, {(i, j) for i in range(j)})
                null_windows += len(found)
                null.extend(dict(asdict(link), gap=link.gap) for link in null_links)
            result.append(dict(label=spec["label"], law=law, book=spec["book"], q=spec["q_eighths"],
                               windows=len(windows), null_windows=null_windows,
                               planted_breaks=plant_geometry,
                               text_sha256=old.digest(text), cipher_sha256=old.digest(cipher),
                               links=clean, null_links=null))
    return result


def truth_summary(rows):
    links = [link for row in rows for link in row["links"]]
    informative = [link for link in links if link["shared"]]
    return dict(links=len(links), exact=sum(x["survivor_set_exact"] for x in links),
                informative=len(informative),
                informative_exact=sum(x["survivor_set_exact"] for x in informative),
                exact_flank_charts=sum(x["both_flank_charts_exact"] for x in links),
                planted_flank_copies=sum(x["both_true_copies"] for x in links))


def truth_pass(counts):
    return bool(counts["informative"]) and counts["exact"] / counts["links"] >= .95


def stage1():
    freeze()
    examples = toys()
    rows = sample(read(OUT / "DISJOINT_SEEDS.json")["validation"], controls=False)
    write(OUT / "DISJOINT_VALIDATION_LINKS.json", rows)
    counts = truth_summary(rows)
    passed = truth_pass(counts)
    checkpoint("DISJOINT_STAGE1", "PASS" if passed else "FAIL", key_trace=counts,
               by_law={law: truth_summary([row for row in rows if row["law"] == law])
                       for law in old.LAWS},
               hand_built_toys=examples, known_key_decks=len(rows), eye_input_reads=0)


def gap_curve(links):
    counts = {}
    for link in links:
        gap = link["gap"]
        row = counts.setdefault(gap, [0, 0, 0])
        row[0] += 1
        row[1] += len(link["shared"])
        row[2] += len(link["survivors"])
    return counts


def pooled(curve, maximum=None):
    counts = [0, 0, 0]
    for gap, row in curve.items():
        if maximum is None or gap <= maximum:
            for i, count in enumerate(row):
                counts[i] += count
    return dict(zip(("links", "shared", "survivors"), counts, strict=True),
                fraction=counts[2] / counts[1] if counts[1] else None)


def predict(rows, law):
    population = [(len(link["survivors"]), len(link["shared"]))
                  for row in rows for link in row["links"] if link["gap"] <= G]
    eligible_decks = sum(any(link["gap"] <= G for link in row["links"]) for row in rows)
    counts = Counter()
    rng = Random(seed(f'{read(OUT / "DISJOINT_SEEDS.json")["predictive"]}/{law}'))
    draws = 0
    if len(population) >= TARGET:
        for draws in range(1, 20 * DRAWS + 1):
            draw = rng.sample(population, TARGET)
            survivors = sum(s for s, _ in draw)
            width = sum(n for _, n in draw)
            if SHARED_BAND[0] <= width <= SHARED_BAND[1]:
                counts[survivors, width] += 1
                if sum(counts.values()) == DRAWS:
                    break
    return counts, dict(eligible_links=len(population), contributing_decks=eligible_decks,
                        attempts=draws, accepted=sum(counts.values()))


def fraction_histogram(counts):
    result = Counter()
    for (survivors, width), count in counts.items():
        result[Fraction(survivors, width)] += count
    return result


def predictive_interval(hist):
    if not hist:
        return None
    total = sum(hist.values())
    low_rank, high_rank = total * Fraction(1, 20), total * Fraction(19, 20)
    low = None
    cum = 0
    for value, count in sorted(hist.items()):
        cum += count
        if cum >= low_rank and low is None:
            low = value
        if cum >= high_rank:
            return [float(low), float(value)]


def auc_score(first, second):
    total = sum(first.values()) * sum(second.values())
    if not total:
        return None
    twice_correct = sum(n * m * (2 if a > b else int(a == b))
                        for a, n in first.items() for b, m in second.items())
    return float(twice_correct / (2 * total))


def stage2():
    assert read(OUT / "DISJOINT_STAGE1.json")["status"] == "PASS"
    freeze_record = read(OUT / "DISJOINT_FREEZE.json")
    for spec in freeze_record["inputs"] + freeze_record["code"]:
        verify(spec)
    rows = sample(read(OUT / "DISJOINT_SEEDS.json")["pilot"], controls=True)
    write(OUT / "PILOT_LINKS.json", rows)
    curves, predictions, histograms = {}, {}, {}
    for law in old.LAWS:
        decks = [row for row in rows if row["law"] == law]
        related, null = [gap_curve(link for row in decks for link in row[key])
                         for key in ("links", "null_links")]
        curves[law] = dict(by_gap=related, control_by_gap=null, all_gaps=pooled(related),
                           control_all_gaps=pooled(null), short_gaps=pooled(related, G),
                           control_short_gaps=pooled(null, G), known_key=truth_summary(decks))
        counts, sample_info = predict(decks, law)
        histograms[law] = fraction_histogram(counts)
        predictions[law] = dict(**sample_info, interval=predictive_interval(histograms[law]),
                                frequencies=[[s, n, count] for (s, n), count in sorted(counts.items())])

    group_hist = {}
    for group, laws in GROUPS.items():
        if all(predictions[law]["accepted"] for law in laws):
            hist = Counter()
            for law in laws:
                for fraction, count in histograms[law].items():
                    hist[fraction] += Fraction(count, predictions[law]["accepted"])
            group_hist[group] = hist
        else:
            group_hist[group] = Counter()
    intervals = {group: predictive_interval(hist) for group, hist in group_hist.items()}
    dominant, per_letter = intervals.values()
    separate = bool(dominant and per_letter
                    and (dominant[1] < per_letter[0] or per_letter[1] < dominant[0]))
    auc = auc_score(group_hist["advance-dominant"], group_hist["per-letter"])
    direction_free_auc = max(auc, 1 - auc) if auc is not None else None
    reaches_power = separate or (direction_free_auc is not None and direction_free_auc >= .85)
    n_related = sum(row["all_gaps"]["links"] for row in curves.values())
    n_null = sum(row["control_all_gaps"]["links"] for row in curves.values())
    control_pass = n_related > 0 and n_null * 10 <= n_related
    counts = truth_summary(rows)
    passed = reaches_power and control_pass and truth_pass(counts)
    write(OUT / "PREDICTIVE.json", dict(laws=predictions, groups=intervals, curves=curves,
                                       primary_gap_max=G, AUC_dominant_above=auc,
                                       AUC_direction_free=direction_free_auc))
    checkpoint("STAGE2", "PASS" if passed else "FAIL", known_key_audit=counts,
               known_key_audit_pass=truth_pass(counts), practice_decks=len(rows),
               replacement_panels=len(rows) * 8, full_pair_exposures_per_arm=len(rows) * 36,
               total_related_links=n_related, total_replacement_links=n_null,
               control_pass=control_pass, control_fraction=n_null / n_related if n_related else None,
               interval_separation=separate, AUC_direction_free=direction_free_auc,
               separation_pass=reaches_power, eye_input_reads=0)


def main(stage):
    environment(WORK)
    remaining()
    label = "DISJOINT_STAGE1" if stage == "stage1" else stage.upper()
    checkpoint(f"{label}_START", "RUNNING", free_bytes=free_disk())
    try:
        {"stage0": stage0, "stage1": stage1, "stage2": stage2}[stage]()
    except Exception as error:
        checkpoint(label, "ERROR", error=repr(error), eye_input_reads=0)
        raise


if __name__ == "__main__":
    import sys
    main(sys.argv[1])
