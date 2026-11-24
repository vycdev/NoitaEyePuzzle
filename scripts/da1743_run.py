"""Run the frozen glyph-direction power pilot and public Eye measurements."""
from collections import Counter, defaultdict
import hashlib
import math
import os
import platform
import random
import sys

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                 "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

import da1743_inputs as inputs
from da1743_inputs import BANK, OUT, canonical, clock, pin, read, write

DRAWS = 10_000
ALPHA = 0.05
STATISTICS = ("equal_1", "equal_2", "equal_3", "near_1", "near_2", "near_3")
MULTIPLICITY = 2 * len(STATISTICS)
WEAK_DOSE = 0.20
STRONGER_DOSES = (0.25, 0.30, 0.40, 0.50, 0.65, 0.80, 1.0)
PILOT_SIZE = 10
PLANT_SEED = 1743010000
SHAM_SEED = 1743020000
PILOT_RELABEL_SEED = 1743030000
EYE_RELABEL_SEED = 1743040000
COUNTS_RELABEL_SEED = 1743050000
DIGITS = np.array(inputs.digitmap.DIGITS[:len(BANK)], dtype=np.int8)


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def frozen_protocol():
    return dict(
        code=[pin(f"scripts/{name}.py") for name in
              ("da1743_inputs", "da1743_run", "digitmap_1740", "digitmap_1740_run")],
        replay=pin(OUT / "STAGE0.json"), repair_census=pin(OUT / "STAGE1.json"),
        python=platform.python_version(), numpy=np.__version__, workers=1,
        copy_arrows="Count each distinct ordered pair once per window or explicit run. "
                    "Drop self arrows. Keep all recurrences across windows or runs.",
        returns="Match the step 1319 header-stripped, shared-opening-deduplicated pairs "
                "of equal glyphs at gaps 4,7,...,40. For a return at t,t+gap, count two "
                "comparisons: the returning glyph with the glyph at t+1 and with the glyph "
                "at t+gap-1. Count by occurrence, including duplicated comparisons. "
                "The two return endpoints themselves are identical by construction.",
        statistics=list(STATISTICS),
        near="The base-5 digits are equal or differ by ±1 mod 5. This is numeric adjacency.",
        labeling="Uniform bijection on 0..82 from the PCG64 NumPy generator, shared across "
                 "the complete packet and every statistic. Relabel only the 83 observed glyphs.",
        draws=DRAWS,
        two_sided="min(1, 2 * (1 + min(inclusive lower count, inclusive upper count)) / 10001)",
        alpha=ALPHA,
        multiplicity=dict(factor=MULTIPLICITY, decision_cells="six 18-window arrow tests and "
                          "six return-neighbor tests", diagnostic="same factor on all 12-window "
                          "and 26-run entries, report only"),
        decision="Only a corrected hit on the 18-window branch can support a copy-arrow naming "
                 "prior. A corrected return hit has return-neighbor scope. Require survival in "
                 "the exact-frequency-stratum check before proposing any prior.",
        conditional_null="Run for all branches if any reported cell has adjusted p<=.05. "
                         "Uniformly permute within equal header-stripped global glyph-count bins. "
                         "Use the same tail, draw count and multiplier. Report the observed "
                         "minus null percentage points and the odds ratio relative to the null mean.",
        pilot=dict(
            sample_size=PILOT_SIZE, weak_dose=WEAK_DOSE, stronger_doses=list(STRONGER_DOSES),
            windows="Synthetic per-window path/cycle embeddings on the same 83-label bank, "
                    "with each original shape and cell-occurrence multiplicity profile. "
                    "Common alphabet with independent embeddings across windows.",
            plant="For each newly visited vertex after the first on a path or cycle, "
                  "with probability dose, prefer an unused label matching the prior vertex's "
                  "middle digit. If unavailable, and on all other steps, choose uniformly "
                  "from unused labels. A closing cycle edge is incidental. No resampling "
                  "by the resulting effect or p-value.",
            synthetic_returns="138 fresh synthetic two-neighbor stars, uniformly sampled centers "
                              "and independently sampled neighbors distinct from their center. "
                              "Each spoke receives the same middle-digit planting dose. "
                              "Return sensitivity is descriptive.",
            detection="Middle-digit equality has adjusted two-sided p<=.05 with its rate "
                      "above the exact common-label expectation. Require >=8/10 arrow plant "
                      "detections and <=1/10 sham packets flagging anywhere in the 12 tests.",
            stop="If the weak arm fails, do not compute Eye digit statistics. Report the "
                 "smallest tested stronger dose reaching 8/10 detections, or none.",
        ),
        seeds=dict(plant=PLANT_SEED, sham=SHAM_SEED, pilot_relabel=PILOT_RELABEL_SEED,
                   eye_relabel=EYE_RELABEL_SEED, count_relabel=COUNTS_RELABEL_SEED),
        scope="Public glyph statistics only. No card naming, key, source, or text search.")


def permutations(seed, strata=None):
    rng = np.random.default_rng(seed)
    labels = np.arange(len(BANK), dtype=np.int16)
    if strata is None:
        return rng.permuted(np.broadcast_to(labels, (DRAWS, len(BANK))), axis=1)
    draws = np.tile(labels, (DRAWS, 1))
    for group in strata:
        if len(group) > 1:
            draws[:, group] = rng.permuted(draws[:, group], axis=1)
    return draws


def count_statistics(arrows, labels):
    pairs = np.asarray(arrows, dtype=np.int16)
    assert pairs.ndim == 2 and pairs.shape[1] == 2 and len(pairs)
    assert np.all(pairs[:, 0] != pairs[:, 1])
    out = np.empty((len(labels), len(STATISTICS)), dtype=np.int32)
    batch_size = 128
    for offset in range(0, len(labels), batch_size):
        batch = DIGITS[labels[offset:offset + batch_size]]
        delta = np.abs(batch[:, pairs[:, 0], :] - batch[:, pairs[:, 1], :])
        out[offset:offset + len(batch), :3] = np.sum(delta == 0, axis=1)
        out[offset:offset + len(batch), 3:] = np.sum((delta <= 1) | (delta == 4), axis=1)
    return out


def reference_counts(arrows, labeling):
    counts = [0] * len(STATISTICS)
    all_digits = inputs.digitmap.DIGITS
    for a, b in arrows:
        for axis, (u, v) in enumerate(zip(all_digits[labeling[a]], all_digits[labeling[b]])):
            counts[axis] += u == v
            counts[axis + 3] += (u - v) % 5 in (0, 1, 4)
    return counts


def summary(arrows, labels, histogram=False):
    observed = count_statistics(arrows, np.array([list(BANK)]))[0]
    shuffled = count_statistics(arrows, labels)
    for draw in (0, 29, DRAWS - 1):
        assert shuffled[draw].tolist() == reference_counts(arrows, labels[draw])
    assert observed.tolist() == reference_counts(arrows, BANK)
    results = {}
    for statistic, count, values in zip(STATISTICS, observed, shuffled.T, strict=True):
        low = int(np.count_nonzero(values <= count))
        high = int(np.count_nonzero(values >= count))
        p = min(1.0, 2 * (1 + min(low, high)) / (DRAWS + 1))
        rate = int(count) / len(arrows)
        mean = float(np.mean(values)) / len(arrows)
        row = dict(count=int(count), fraction=rate, null_mean=mean,
                   difference_pp=100 * (rate - mean), low=low, high=high,
                   p=p, adjusted_p=min(1.0, p * MULTIPLICITY))
        if histogram:
            row["null_histogram"] = dict(sorted(Counter(map(int, values)).items()))
            if 0 < mean < 1 and 0 < rate < 1:
                row["odds_ratio"] = (rate / (1 - rate)) / (mean / (1 - mean))
        results[statistic] = row
    return dict(arrows=len(arrows), statistics=results)


def choose_label(rng, choices, previous, dose):
    if previous is not None and rng.random() < dose:
        preferred = [label for label in choices if label // 5 % 5 == previous // 5 % 5]
        if preferred:
            return rng.choice(preferred)
    return rng.choice(choices)


def shaped_window(rng, template, dose):
    components = [(n + 1, False) for n in template["open_path_arrows"]]
    components += [(n, True) for n in template["cycle_lengths"]]
    rng.shuffle(components)
    choices = list(BANK)
    arrows = []
    for size, cycle in components:
        labels = []
        for _ in range(size):
            label = choose_label(rng, choices, labels[-1] if labels else None, dose)
            choices.remove(label)
            labels.append(label)
        arrows.extend(zip(labels, labels[1:]))
        if cycle:
            arrows.append((labels[-1], labels[0]))
    assert inputs.digitmap.shape(arrows) == template
    return arrows


def pilot_case(seed, relabel_seed, dose, templates):
    rng = random.Random(seed)
    arrow_windows = []
    for template in templates:
        arrows = shaped_window(rng, template["shape"], dose)
        rng.shuffle(arrows)
        occurrences = [edge for edge, count in zip(arrows, template["multiplicities"], strict=True)
                       for _ in range(count)]
        assert len(occurrences) == template["length"]
        arrow_windows.append(occurrences)
    arrows = [edge for window in arrow_windows for edge in dict.fromkeys(window) if edge[0] != edge[1]]
    gap_arrows = []
    for _ in range(138):
        center = rng.choice(BANK)
        choices = [label for label in BANK if label != center]
        gap_arrows.extend((center, choose_label(rng, choices, center, dose)) for _ in range(2))
    bank = permutations(relabel_seed)
    branches = dict(primary=summary(arrows, bank), returns=summary(gap_arrows, bank))
    middle_expectation = sum(
        a != b and a // 5 % 5 == b // 5 % 5 for a in BANK for b in BANK
    ) / (len(BANK) * (len(BANK) - 1))
    found = {}
    for name, branch in branches.items():
        middle = branch["statistics"]["equal_2"]
        found[name] = middle["adjusted_p"] <= ALPHA and middle["fraction"] > middle_expectation
    return dict(seed=seed, relabel_seed=relabel_seed, dose=dose, detected=found,
                any_hit=any(r["adjusted_p"] <= ALPHA for branch in branches.values()
                            for r in branch["statistics"].values()),
                simulated_packet_sha256=digest([arrow_windows, gap_arrows]), branches=branches)


def stage2():
    started = clock("stage2_freeze_begin")
    protocol = frozen_protocol()
    write("PROTOCOL", protocol)
    protocol_pin = pin(OUT / "PROTOCOL.json")
    clock("stage2_freeze_checkpoint", protocol_sha256=protocol_pin["sha256"])
    clock("stage2_pilot_begin")
    # Discard the glyph IDs after deriving each window's topology and repeat counts.
    _, _, ordered, maps, _, _ = inputs.prior.window_data()
    templates = [dict(shape=inputs.digitmap.shape(arrows), length=len(seq),
                      multiplicities=sorted(Counter(seq).values()))
                 for seq, arrows in zip(ordered, maps, strict=True)]
    sham = [pilot_case(SHAM_SEED + i, PILOT_RELABEL_SEED + i, 0.0, templates)
            for i in range(PILOT_SIZE)]
    false_alarms = sum(row["any_hit"] for row in sham)
    ladder = []
    for index, dose in enumerate((WEAK_DOSE, *STRONGER_DOSES)):
        plants = [pilot_case(PLANT_SEED + 100 * index + i,
                             PILOT_RELABEL_SEED + 100 * (index + 1) + i, dose, templates)
                  for i in range(PILOT_SIZE)]
        power = {name: sum(r["detected"][name] for r in plants) for name in ("primary", "returns")}
        mean = {name: float(np.mean([r["branches"][name]["statistics"]["equal_2"]["fraction"]
                                    for r in plants])) for name in power}
        ladder.append(dict(dose=dose, detections=power, mean_planted_equality=mean, cases=plants))
        if power["primary"] >= 8:
            break
        elapsed = inputs.elapsed()
        assert elapsed < read(OUT / "START.json")["awake_limit_seconds"]
    passed = ladder[0]["detections"]["primary"] >= 8 and false_alarms <= 1
    minimum = next((r["dose"] for r in ladder if r["detections"]["primary"] >= 8), None)
    write("PILOT", dict(protocol=protocol_pin, passed=passed, sham_false_alarms=false_alarms,
                        sham=sham, plants=ladder, first_detectable_tested_dose=minimum,
                        structural_templates=templates))
    clock("stage2_pilot_checkpoint", passed=passed, sham_false_alarms=false_alarms,
          weak_detections=ladder[0]["detections"], stage_awake_seconds=round(inputs.elapsed() - started, 3))


def all_arrow_banks(packet, maps, backbone, windows):
    contract = read(inputs.prior.REPAIRED)["selections"]["S3"]
    edits = set(map(tuple, contract["best_edit_cells"]))
    repaired = [sorted(set(seq)) for _, seq in inputs.split_windows(packet, windows, edits)]
    copies = dict(primary=maps, backbone=[maps[w] for w in backbone], repaired=repaired)
    banks = {name: [(a, b) for window in bank for a, b in window if a != b]
             for name, bank in copies.items()}
    returns, cuts = inputs.gap_records(packet)
    banks["returns"] = [(packet[body][start], packet[body][other])
                        for body, start, gap in returns
                        for other in (start + 1, start + gap - 1)]
    assert len(banks["returns"]) == 276
    return banks, returns, cuts


def materialized_check(packet, labeling, arrow_banks):
    renamed = [tuple(int(labeling[x]) for x in row) for row in packet]
    coordinates = read(inputs.prior.WINDOWS)
    windows = [coordinates["windows"][w] for w in coordinates["selections"]["S3"]]
    backbone = read(inputs.prior.BACKBONE)["selections"]["S3"]["literal_compatible_backbone"]
    maps = [sorted(set(inputs.prior.arrow_sequence(renamed, w))) for w in windows]
    banks, returns, _ = all_arrow_banks(renamed, maps, backbone, windows)
    for name, arrows in arrow_banks.items():
        expected = Counter((int(labeling[a]), int(labeling[b])) for a, b in arrows)
        assert Counter(banks[name]) == expected
    return returns


def stage3():
    started = clock("stage3_begin")
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol == frozen_protocol()
    pilot = read(OUT / "PILOT.json")
    assert pilot["protocol"] == pin(OUT / "PROTOCOL.json")
    if not pilot["passed"]:
        write("EYE", dict(status="PILOT_STOP", measured=False))
        clock("stage3_checkpoint", status="PILOT_STOP")
        return

    for row in read(OUT / "STAGE0.json")["input_pins"]:
        assert pin(row["path"]) == row
    packet, windows, _, maps, backbone, _ = inputs.prior.window_data()
    banks, returns, cuts = all_arrow_banks(packet, maps, backbone, windows)
    labeling = permutations(EYE_RELABEL_SEED)
    for sample in (0, DRAWS - 1):
        assert materialized_check(packet, labeling[sample], banks) == returns
    by_branch = {name: summary(arrows, labeling, histogram=True) for name, arrows in banks.items()}

    hits = {name: [k for k, v in row["statistics"].items() if v["adjusted_p"] <= ALPHA]
            for name, row in by_branch.items()}
    check = None
    if any(hits.values()):
        counts = Counter(x for row in packet for x in row)
        bins = defaultdict(list)
        for label in BANK:
            bins[counts[label]].append(label)
        labels = permutations(COUNTS_RELABEL_SEED, list(bins.values()))
        fixed_counts = np.array([counts[x] for x in BANK])
        assert np.all(fixed_counts[labels] == fixed_counts)
        for sample in (0, DRAWS - 1):
            assert materialized_check(packet, labels[sample], banks) == returns
        check = dict(stratum_sizes={k: len(v) for k, v in bins.items()},
                     movable_labels=sum(len(v) for v in bins.values() if len(v) > 1),
                     permutation_sha256=hashlib.sha256(labels.tobytes()).hexdigest(),
                     by_branch={name: summary(arrows, labels, histogram=True)
                                for name, arrows in banks.items()})

    write("EYE", dict(status="MEASURED", measured=True, protocol=pilot["protocol"],
                      pilot=pin(OUT / "PILOT.json"), by_branch=by_branch, adjusted_hits=hits,
                      count_preserving=check, return_coordinates=returns, prefix_cuts=cuts,
                      return_counts_by_gap=dict(Counter(g for _, _, g in returns)),
                      arrow_bank_sha256={k: digest(v) for k, v in banks.items()},
                      permutation_sha256=hashlib.sha256(labeling.tobytes()).hexdigest(),
                      checks=dict(independent_scalar_rows_per_bank=4, whole_text_relabels=2),
                      eye_key_fits=0, readable_texts=0))
    clock("stage3_checkpoint", stage_awake_seconds=round(inputs.elapsed() - started, 3),
          adjusted_hits=hits, frequency_check=check is not None)


if __name__ == "__main__":
    stages = {"0": inputs.stage0, "1": inputs.stage1, "2": stage2, "3": stage3}
    stages[sys.argv[1]]()
