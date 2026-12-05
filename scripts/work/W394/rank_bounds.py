"""Certify unavoidable out-of-alphabet ranks without selecting any chart."""

from collections import Counter, defaultdict
from itertools import groupby
import random
from time import perf_counter, process_time

import literal
import w394_model as model
from audit import ORDINARY, PROSE
from w394_replay import emit

SEED = 394120531
ALLOWED = {"letters_space": tuple(sorted(model.RANKS[c] for c in ORDINARY)),
           "with_digits_punctuation": tuple(sorted(model.RANKS[c] for c in PROSE))}
RATE_MENUS = {"room_rates": (5, 7, 9), "all_nonzero_rates": tuple(range(1, 83)), "zero_step": (0,)}


def intervals(ranks):
    return tuple((group[0], group[-1] + 1)
                 for _, items in groupby(enumerate(ranks), key=lambda x: x[1] - x[0])
                 for group in [[rank for _, rank in items]])


def certify(group, ranks):
    observations = defaultdict(list)
    for label, phase in group:
        observations[label].append(phase % 83)
    blocks = intervals(ranks)

    deficit = 0
    labels_with_deficit = 0
    for phases in observations.values():
        hits = [0] * 83
        for phase in phases:
            for rank in ranks:
                hits[(phase + rank) % 83] += 1

        # Independently integrate an 83-bin histogram on a doubled circle.
        histogram = Counter(phases)
        prefix = [0]
        for j in range(166):
            prefix.append(prefix[-1] + histogram[j % 83])
        alternate = []
        for position in range(83):
            compatible = 0
            for lo, hi in blocks:
                start = (position - hi + 1) % 83
                compatible += prefix[start + hi - lo] - prefix[start]
            alternate.append(compatible)
        if alternate != hits:
            raise AssertionError("The direct rank count disagrees with interval sums")
        failures = len(phases) - max(hits)
        deficit += failures
        labels_with_deficit += failures > 0
    return {"lower_bound": deficit, "labels_contributing": labels_with_deficit}


def material_groups(rows, law):
    grouped = {material.name: [] for material in model.MATERIALS}
    for panel in rows.values():
        state = 0
        for pair, glyphs in enumerate(panel):
            material = model.MATERIALS[law.order[pair % 4]]
            phase = (state if law.carry else 0) + material.suffix
            grouped[material.name].extend((glyph, phase + t * material.room) for t, glyph in enumerate(glyphs))
            state = (phase + len(glyphs) * material.room) % 83
    return grouped


def independent_pairs(rows, group_by_ordinal):
    if not group_by_ordinal:
        return {f"{panel}-{pair}": (wire,) for panel, groups in rows.items()
                for pair, wire in enumerate(groups)}
    by_ordinal = defaultdict(list)
    for groups in rows.values():
        for pair, wire in enumerate(groups):
            by_ordinal[str(pair)].append(wire)
    return dict(by_ordinal)


def fixed_laws(rows):
    results = {}
    for law in model.LAWS + model.NAME_CONTROLS:
        groups = material_groups(rows, law)
        results[law.name] = {}
        for alphabet, ranks in ALLOWED.items():
            summary = {name: certify(observations, ranks) for name, observations in groups.items()}
            results[law.name][alphabet] = {
                "groups": summary,
                "lower_bound": sum(item["lower_bound"] for item in summary.values())}
    return results


def variable_laws(rows, by_ordinal):
    cases = independent_pairs(rows, by_ordinal)
    results = {}
    for alphabet, ranks in ALLOWED.items():
        by_group = {}
        for name, wires in cases.items():
            lookup = {}
            for d in range(83):
                observations = [(glyph, d * i) for wire in wires for i, glyph in enumerate(wire)]
                lookup[d] = certify(observations, ranks)["lower_bound"]
            by_group[name] = {rates_name: min(lookup[d] for d in rates)
                              for rates_name, rates in RATE_MENUS.items()}
        totals = {rates_name: sum(count[rates_name] for count in by_group.values())
                  for rates_name in RATE_MENUS}
        results[alphabet] = {"groups": by_group, "lower_bounds": totals}
    return results


def relabel(rows, rng, independent=False):
    shifted = {}
    common = rng.sample(range(83), 83)
    for name, panel in rows.items():
        groups = []
        for wire in panel:
            label_map = rng.sample(range(83), 83) if independent else common
            groups.append(tuple(label_map[c] for c in wire))
        shifted[name] = tuple(groups)
    return shifted


def plant_checks():
    witness = [(2, 0), (2, 42), (3, 0), (3, 3)]
    result = certify(witness, ALLOWED["letters_space"])
    if result != {"lower_bound": 1, "labels_contributing": 1}:
        raise AssertionError("Disjoint phase interval counterexample failed")
    if certify([(2, 0), (2, 82)], ALLOWED["letters_space"])["lower_bound"]:
        raise AssertionError("Wrapped intersecting interval control failed")
    for material in model.MATERIALS:
        keyed = model.chart(material)
        for allowed in ALLOWED.values():
            if {i for i, rank in enumerate(keyed) if rank in allowed} != set(allowed):
                raise AssertionError("Allowed rank sets should be invariant under material reordering")

    synthetic = 0
    for law in model.LAWS + model.NAME_CONTROLS:
        panels = {}
        for language, text in literal.PLANTS.items():
            text = "".join(c if c in ORDINARY else " " for c in text)
            wire = literal.fixture_wires(text)
            values = emit(wire, text, law)
            body = zip(values[2:], wire.slots[2:])
            panels[language] = tuple(tuple(glyph for glyph, _ in pair) for _, pair in
                                     groupby(body, key=lambda x: x[1].cell.pair))
        for groups in material_groups(panels, law).values():
            if any(certify(groups, ranks)["lower_bound"] for ranks in ALLOWED.values()):
                raise AssertionError("A legal supplied-chart source failed the rank restriction")
        synthetic += len(panels)
    return {"positive_panels": synthetic, "disjoint_interval_lower_bound": 1,
            "wrapped_overlap_lower_bound": 0, "source_rank_membership_chart_invariant": True}


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    checks = plant_checks()
    native, _ = model.read_eye()
    rows = {panel: (pairs[0][2:],) + pairs[1:] for panel, pairs in native.items()}
    keyed = fixed_laws(rows)
    ordinal = variable_laws(rows, True)
    isolated = variable_laws(rows, False)
    rng = random.Random(SEED)
    common = relabel(rows, rng)
    independent = relabel(rows, rng, independent=True)
    if fixed_laws(common) != keyed or variable_laws(common, True) != ordinal:
        raise AssertionError("A common relabeling changed a shared-chart family bound")
    independent_control = variable_laws(independent, False)
    if independent_control != isolated or variable_laws(common, False) != isolated:
        raise AssertionError("An injective local relabeling changed a local chart bound")
    cross_chart_control = variable_laws(independent, True)
    report = {"utc_start": start, "source_alphabets": {name: model.text_of((ranks,)) for name, ranks in ALLOWED.items()},
              "inputs": [model.pin(path) for path in (model.JSON_PATH, model.CSV_PATH, model.HERE / "rank_bounds.py")],
              "seed": SEED, "fixed_phase_schedule": keyed, "shared_native_ordinals": ordinal,
              "separate_native_pairs": isolated, "local_relabel_shared_ordinal": cross_chart_control,
              "checks": {**checks, "shared_preserved_by_global_relabel": True,
                         "local_preserved_by_local_relabel": True},
              "wall_seconds": perf_counter() - wall, "cpu_seconds": process_time() - cpu, "utc_end": model.utc()}
    model.write_json(model.RESULTS / "rank_bounds.json", report)
    print("fixed", {k: [r["lower_bound"] for r in v.values()] for k, v in keyed.items()})
    for key in ("shared_native_ordinals", "separate_native_pairs", "local_relabel_shared_ordinal"):
        print(key, {name: row["lower_bounds"] for name, row in report[key].items()})
    print(report["utc_end"], report["wall_seconds"])


if __name__ == "__main__":
    main()
