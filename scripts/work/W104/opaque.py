"""Fresh chart transfer with phase-independent visible opening lengths."""

import argparse
import itertools
import json
import os
import random
import resource
import signal
import subprocess
import sys
from collections import Counter
from fractions import Fraction
from time import perf_counter, process_time

import common as c
import weighted as w
from generate import CLASSES, Prefix, Source, profile_answers, rotation_control, swap_neighborhood
from grade import (
    accepts, common_prefix, doubled_mask, independent_score, matching_cells,
    packed_profiles, replay_selection,
)


COHORT = "opaque"
PACKETS = 32
MENUS = ("original", "frequency")
CUTS = (8, 14, 20)
PROTECT = CUTS[-1] + 1


def triplet_weights(incoming):
    weights = {triple: 6 for triple in itertools.permutations(CLASSES)}
    doubles = CLASSES if incoming is None else (incoming,)
    for doubled in doubles:
        for missing in CLASSES:
            if missing == doubled:
                continue
            single = 3 - missing - doubled
            for triple in set(itertools.permutations((doubled, doubled, single))):
                weights[triple] = 1 if incoming is None else 3
    return tuple(sorted(weights.items()))


OPTIONS = {incoming: triplet_weights(incoming) for incoming in (None, *CLASSES)}


def next_counts(incoming, partial):
    weights = [0, 0, 0]
    for triple, weight in OPTIONS[incoming]:
        if triple[:len(partial)] == partial:
            weights[triple[len(partial)]] += weight
    return weights


def sample_class(rng, incoming, partial):
    weights = next_counts(incoming, partial)
    pick = rng.randrange(sum(weights))
    for cls, weight in enumerate(weights):
        if pick < weight:
            return cls
        pick -= weight
    raise AssertionError("Conditional class weights were not normalized")


class OpaqueSource(Source):
    def extend_opaque(self, prefix, length, siblings=(), final=False):
        phase = self.phase
        stop = phase + 3 * ((length - phase) // 3) if final else length
        missing = prefix.missing
        classes, stream = list(prefix.classes), list(prefix.labels)
        for pos in range(len(stream), length):
            at_triplet = phase <= pos < stop
            if at_triplet:
                k = (pos - phase) % 3
                partial = tuple(classes[pos - k:pos])
                cls = sample_class(self.trace_rng, missing, partial)
                if k == 2 and len(set((*partial, cls))) == 2:
                    missing = 3 - sum(set((*partial, cls)))
            else:
                cls = self.trace_rng.randrange(3)
            excluded = {stream[-1]} if stream else set()
            if pos == len(prefix.labels):
                excluded.update(siblings)
            classes.append(cls)
            stream.append(self.draw(cls, excluded))
        return Prefix(tuple(stream), tuple(classes), missing)

    def generate_tree(self):
        cut6, cut12, cut18 = CUTS
        root = self.extend_opaque(Prefix(), cut6)
        groups, long, bodies = [], [], [None] * len(c.LENGTHS)
        for first, second, held in c.GROUPS:
            medium = self.extend_opaque(root, cut12, [old.labels[cut6] for old in groups])
            groups.append(medium)
            head = self.extend_opaque(medium, cut18)
            long.append(head)
            bodies[second] = self.extend_opaque(medium, c.LENGTHS[second], [head.labels[cut12]], final=True)
            bodies[first] = self.extend_opaque(head, c.LENGTHS[first], final=True)
            bodies[held] = self.extend_opaque(head, c.LENGTHS[held], [bodies[first].labels[cut18]], final=True)
        states = {"root": self.snapshot(root), "medium": list(map(self.snapshot, groups)),
                  "long": list(map(self.snapshot, long))}
        return bodies, states

    def snapshot(self, prefix):
        residue = (len(prefix.labels) - self.phase) % 3
        return {"incoming": prefix.missing, "partial": prefix.classes[len(prefix.classes) - residue:]}


def test_conditionals():
    checked = 0
    for incoming in (None, *CLASSES):
        for triple in itertools.product(CLASSES, repeat=3):
            probability = Fraction(1)
            for k, cls in enumerate(triple):
                options = next_counts(incoming, triple[:k])
                if not options[cls]:
                    probability = Fraction(0)
                    break
                probability *= Fraction(options[cls], sum(options))
            counts = {cls: triple.count(cls) for cls in CLASSES}
            if max(counts.values()) == 1:
                target = Fraction(1, 9)
            elif max(counts.values()) == 3:
                target = Fraction(0)
            elif incoming is None:
                target = Fraction(1, 54)
            else:
                target = Fraction(1, 18) if counts[incoming] == 2 else Fraction(0)
            assert probability == target, (incoming, triple)
            checked += 1
    return checked


def make_packet(seeds):
    source = OpaqueSource(seeds, exponent=0.6)
    bodies, states = source.generate_tree()
    lists = [list(body.labels) for body in bodies]
    training, holdout = lists[:6], lists[6:]
    minimum, candidates, menu = swap_neighborhood(holdout, source.chart, source.phase, PROTECT)
    assert candidates
    b, i, j = random.Random(seeds[3]).choice(candidates)
    swapped = [body.copy() for body in holdout]
    swapped[b][i], swapped[b][j] = swapped[b][j], swapped[b][i]
    # The earlier rotation helper uses its phase argument only to calculate phase+19 protected cells.
    rotations, rotated = rotation_control(holdout, PROTECT - 19, random.Random(seeds[4]))
    arms = {"plant": holdout, "swap": swapped, "rotation": rotations}
    answers = {
        "chart": source.chart, "phase": source.phase, "seeds": seeds, "states": states,
        "ranks": source.groups, "swap": {"edit": (b, i, j), "violations": minimum, "menu": menu},
        "rotation": rotated, "classes": [body.classes for body in bodies],
        "profiles": {arm: profile_answers(test, source.chart, source.phase) for arm, test in arms.items()},
    }
    return training, arms, answers


def generate():
    started, wall = c.utc(), perf_counter()
    protocol = c.GENERATED / "opaque_protocol.md"
    with protocol.open("xb") as f:
        f.write(c.NOTE.read_bytes())
    earlier = c.load(c.receipt("weighted", "freeze"))["sources"]
    for name, metadata in earlier.items():
        c.verify(c.ROOT / name, metadata)
    freeze = c.receipt(COHORT, "freeze")
    c.save(freeze, {"utc": c.utc(), "protocol": c.record(protocol),
                    "sources": {**earlier, "scripts/work/W104/opaque.py": c.record(c.SCRIPTS / "opaque.py")}})
    tiny_matches = test_conditionals()
    stages = {name: {} for name in ("training", "holdout", "answers")}
    for serial in range(PACKETS):
        seeds = [104003000 + 16 * serial + role for role in range(5)]
        for target, row in zip(stages.values(), make_packet(seeds)):
            target[f"p{serial:02d}"] = row
    for name, value in stages.items():
        c.save(c.datafile(COHORT, name), value)
    c.save(c.receipt(COHORT, "inputs"), {"started_utc": started, "ended_utc": c.utc(),
           "wall_seconds": perf_counter() - wall, "freeze": c.record(freeze), "conditional_triplet_checks": tiny_matches,
           "files": {name: c.record(c.datafile(COHORT, name)) for name in stages}})
    print(f"Generated {PACKETS} phase-opaque packets", flush=True)


def fit_pair(bodies, serial):
    import numpy as np
    from scipy.linalg import null_space
    import spectral

    assert tuple(map(len, bodies)) == c.LENGTHS[:6]
    basis = null_space(np.ones((1, spectral.N)))
    proposals, errors, residuals = {name: [] for name in MENUS}, [], []
    weights = 1 + w.exposure(bodies, False)
    for phase in range(3):
        _, bank = spectral.phase_menu(bodies, phase, serial, basis)
        raw = {tuple(map(int, text)): loss for text, loss in bank}
        proposals["original"].append(w.certify(raw, phase, bodies))
        q = spectral.gram(bodies, phase)
        replay, _ = w.gram_replay(bodies, phase, False)
        error = float(np.max(np.abs(q - replay)))
        assert error < 1e-12
        errors.append(error)
        candidates, residual = w.alternative_candidates(q, basis, phase, serial, weights)
        proposals["frequency"].append(w.certify(candidates, phase, bodies))
        residuals.append(residual)
    menus = {}
    for name, rows in proposals.items():
        pick = next(({"phase": r["phase"], "chart": r["legal"][0]} for r in rows if r["legal"]), None)
        menus[name] = {"phases": rows, "selected": pick}
    return {"status": "finished", "menus": menus, "gram_max_abs_error": max(errors),
            "projected_max_abs_residual": max(residuals)}


def worker(payload):
    resource.setrlimit(resource.RLIMIT_CPU, (c.BUDGET, c.BUDGET + 1))
    row = fit_pair(payload["bodies"], payload["serial"])
    used = process_time()
    if used >= c.BUDGET:
        row = {"status": "unknown", "cap": "measured"}
    print(json.dumps({**row, "cpu_seconds": used}), flush=True)


def run_worker(item):
    packet, bodies = item
    result = subprocess.run([sys.executable, "-B", str(c.SCRIPTS / "opaque.py"), "worker"],
                            input=json.dumps({"serial": int(packet[1:]), "bodies": bodies}), text=True,
                            capture_output=True, check=False, env={**os.environ, **dict.fromkeys(w.THREAD_VARS, "1")})
    if result.returncode == -signal.SIGXCPU:
        return packet, {"status": "unknown", "cap": "SIGXCPU", "cpu_seconds": c.BUDGET}
    if result.returncode:
        raise RuntimeError(f"{packet} failed with {result.returncode} {result.stderr}")
    return packet, json.loads(result.stdout)


def audit_tree(training, arms, truth):
    plant = training + arms["plant"]
    phase, chart = truth["phase"], truth["chart"]
    normalized = c.prior.canonical(chart)
    assert tuple(chart.count(cls) for cls in CLASSES) == c.SIZES
    assert [[chart[x] for x in body] for body in plant] == truth["classes"]
    assert set(itertools.chain.from_iterable(truth["ranks"])) == set(range(sum(c.SIZES)))
    assert all(chart[x] == cls for cls, group in enumerate(truth["ranks"]) for x in group)
    groups = {i: k for k, group in enumerate(c.GROUPS) for i in group}
    long = {frozenset((a, b)) for a, _, b in c.GROUPS}
    for test in arms.values():
        bodies = training + test
        assert tuple(map(len, bodies)) == c.LENGTHS
        for i, body in enumerate(bodies):
            assert Counter(body) == Counter(plant[i])
            assert body[:PROTECT] == plant[i][:PROTECT]
            assert all(a != b for a, b in zip(body, body[1:]))
        for i, j in itertools.combinations(range(len(bodies)), 2):
            level = 0 if groups[i] != groups[j] else 2 if frozenset((i, j)) in long else 1
            assert common_prefix(bodies[i], bodies[j]) == CUTS[level]
    for i, body in enumerate(plant):
        p = packed_profiles([body], phase, chart)[0]
        for cut, stored in zip(CUTS, (truth["states"]["root"], truth["states"]["medium"][groups[i]],
                                      truth["states"]["long"][groups[i]])):
            if cut == CUTS[-1] and i == c.GROUPS[groups[i]][1]:
                continue
            trailing_counts = [row[1:] for row in p if row[0] + 3 <= cut and 2 in row[1:]]
            missing = trailing_counts[-1].index(0) if trailing_counts else None
            residue = (cut - phase) % 3
            assert stored == {"incoming": missing, "partial": [chart[x] for x in body[cut - residue:cut]]}
    true_scores = {}
    for arm, test in arms.items():
        counts = packed_profiles(test, phase, normalized)
        assert counts == truth["profiles"][arm]
        true_scores[arm] = independent_score(test, phase, normalized, counts)
    assert accepts(true_scores["plant"])
    assert accepts(independent_score(training, phase, normalized, packed_profiles(training, phase, normalized)))
    b, i, j = truth["swap"]["edit"]
    assert PROTECT <= i < j
    expected = [body.copy() for body in arms["plant"]]
    expected[b][i], expected[b][j] = expected[b][j], expected[b][i]
    assert expected == arms["swap"]
    assert [doubled_mask(body, chart, phase) for body in expected] == [
        doubled_mask(body, chart, phase) for body in arms["plant"]]
    assert true_scores["swap"]["illegal"] == 0
    assert true_scores["swap"]["broken"] == truth["swap"]["violations"] > 0
    for i, (start, offset, menu_size) in enumerate(zip(truth["rotation"]["starts"], truth["rotation"]["offsets"],
                                                      truth["rotation"]["eligible_per_body"])):
        body, rot = arms["plant"][i], arms["rotation"][i]

        def admissible(k):
            if body[k] == body[-1]:
                return []
            return [d for d in range(1, len(body) - k) if d % 3 and body[k - 1] != body[k + d]
                    and body[k + d:] + body[k:k + d] != body[k:]]

        assert start >= PROTECT and all(not admissible(k) for k in range(PROTECT, start))
        options = admissible(start)
        assert offset in options and menu_size == len(options)
        assert rot == body[:start] + body[start + offset:] + body[start:start + offset]
    return true_scores


def grade():
    started, wall = c.utc(), perf_counter()
    pred = c.receipt(COHORT, "predictions")
    c.verify(pred, c.load(c.receipt(COHORT, "prediction_seal"))["profiles"])
    readout = c.load(pred)
    chosen = c.receipt(COHORT, "selection")
    c.verify(chosen, readout["selection"])
    c.verify(chosen, c.load(c.receipt(COHORT, "selection_seal"))["selection"])
    selection = c.load(chosen)["packets"]
    files = c.load(c.receipt(COHORT, "inputs"))["files"]
    raw = {}
    for name in ("training", "holdout", "answers"):
        path = c.datafile(COHORT, name)
        c.verify(path, files[name])
        raw[name] = c.load(path)
    counts = {name: Counter() for name in MENUS}
    phases, paired, rows, unknown = Counter(), Counter(), {}, 0
    for key, selection_row in selection.items():
        training, arms, truth = (raw[name][key] for name in ("training", "holdout", "answers"))
        scores = audit_tree(training, arms, truth)
        phase, true_chart = truth["phase"], "".join(map(str, c.prior.canonical(truth["chart"])))
        phases[phase] += 1
        row = {"phase": phase, "true_chart": true_chart, "true_scores": scores, "status": selection_row["status"]}
        rows[key] = row
        if selection_row["status"] == "unknown":
            unknown += 1
            continue
        plant_pass = {name: False for name in MENUS}
        for menu, data in selection_row["menus"].items():
            candidate = replay_selection(training, data)
            target = counts[menu]
            target["generating_chart_in_menu"] += (phase, true_chart) in candidate
            target["candidate"] += bool(candidate)
            target["witnesses"] += len(candidate)
            row[menu] = {"selected": data["selected"], "count": len(candidate),
                         "generating_chart_in_menu": (phase, true_chart) in candidate, "arms": {}}
            if not candidate:
                continue
            best, chart = min(candidate)
            target["phase_correct"] += best == phase
            for arm, body in arms.items():
                values = tuple(map(int, chart))
                packed = packed_profiles(body, best, values)
                assert packed == readout["packets"][key][menu][arm]
                exact = packed == truth["profiles"][arm] and best == phase
                accepted = independent_score(body, best, values, packed)
                passed = accepts(accepted) and (arm != "plant" or exact)
                target[arm] += passed
                target[f"{arm}_observable"] += accepts(accepted)
                target[f"{arm}_matched_profiles"] += matching_cells(packed, truth["profiles"][arm])
                row[menu]["arms"][arm] = {**accepted, "exact": exact, "pass": passed}
                if arm == "plant":
                    plant_pass[menu] = passed
                    target[f"plant_phase_{phase}"] += passed
        paired["/".join(str(int(plant_pass[name])) for name in MENUS)] += 1
    freq = counts["frequency"]
    if freq["plant"] >= 24 and max(freq["swap"], freq["rotation"]) + unknown <= 2:
        verdict = "TOOL"
    elif freq["plant"] + unknown < 24 or max(freq["swap"], freq["rotation"]) > 2:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    c.save(c.receipt(COHORT, "grade"), {
        "started_utc": started, "ended_utc": c.utc(), "wall_seconds": perf_counter() - wall,
        "frequency_verdict": verdict, "unknown": unknown, "phase_counts": dict(phases),
        "paired_plant_passes": dict(paired), "counts": {name: dict(value) for name, value in counts.items()},
        "packets": rows,
    })
    print(verdict, {name: dict(value) for name, value in counts.items()}, dict(paired), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "worker", "predict", "grade"))
    stage = parser.parse_args().stage
    if stage == "worker":
        worker(json.load(sys.stdin))
    else:
        w.COHORT = COHORT
        w.run_worker = run_worker
        {"generate": generate, "select": w.select, "predict": w.predict, "grade": grade}[stage]()
