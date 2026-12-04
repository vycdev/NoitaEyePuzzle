"""Plant mobile reordered triples by sampling within fixed ordinary edge tables."""

import argparse
import itertools
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.dose import grade, score
from work.W250.exact import choose_flags, event_count, fractions, labelled_count, paths
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.replay import physical_starts
from work.W250.screen import (
    EulerSampler, OUT, Reference, bigrams, dump, grouped_and_replayed, maximal_runs,
    rng, run_starts, timestamp,
)


AUXILIARY = 83
PROPOSAL_CAP = 2000


class Exhausted(RuntimeError):
    pass


def walk(edges, start, end):
    graph = defaultdict(list)
    for (a, b), multiplicity in sorted(edges.items()):
        graph[a].extend([b] * multiplicity)
    active, completed = [start], []
    while active:
        if graph[active[-1]]:
            active.append(graph[active[-1]].pop())
        else:
            completed.append(active.pop())
    body = tuple(reversed(completed))
    assert body[0] == start and body[-1] == end and bigrams(body) == +edges
    return body


def flagged_table(edges, order):
    a, b, c = order
    replaced = edges.copy()
    replaced[a, b] -= 1
    replaced[b, c] -= 1
    replaced[a, AUXILIARY] += 1
    replaced[AUXILIARY, c] += 1
    return replaced


def draw_panel(body, spans, samplers, stream, override=None):
    values = list(body)
    for index, ((low, high), sampler) in enumerate(zip(spans, samplers)):
        if override is not None and index == override[0]:
            _, new, original = override
            emitted = [original if value == AUXILIARY else value for value in new.draw(stream)]
        else:
            emitted = sampler.draw(stream)
        assert len(emitted) == high - low
        values[low:high] = emitted
    return tuple(values)


def occurrences(body, starts, order):
    return sum(body[i:i + 3] == order for i in starts)


class Present:
    """Uniform on trails containing an order, by size-biasing and correction."""

    def __init__(self, body, spans, starts, order):
        self.body, self.spans, self.starts, self.order = body, spans, starts, order
        self.samplers = []
        flagged = []
        absence = Fraction(1)
        for index, (low, high) in enumerate(spans):
            seq = body[low:high]
            self.samplers.append(EulerSampler(seq))
            edges = bigrams(seq)
            a, b, c = order
            instances = edges[a, b] * edges[b, c]
            if not instances:
                continue
            base = labelled_count(edges, seq[0], seq[-1])
            want = event_count(edges, order, seq[0], seq[-1])
            if not want:
                continue
            table = flagged_table(edges, order)
            lifted = labelled_count(table, seq[0], seq[-1], verify=True)
            assert 0 < want <= instances * lifted
            weight = Fraction(instances * lifted, base)
            flagged.append((weight, (index, EulerSampler(walk(table, seq[0], seq[-1])), b)))
            absence *= Fraction(base - want, base)
        assert flagged
        self.probability = 1 - absence
        self.expected_count = sum(weight for weight, _ in flagged)
        denominator = math.lcm(*(weight.denominator for weight, _ in flagged))
        self.flagged = [(int(weight * denominator), override) for weight, override in flagged]
        self.total_weight = sum(weight for weight, _ in self.flagged)

    def draw(self, stream):
        for attempt in range(1, PROPOSAL_CAP + 1):
            rank = stream.randrange(self.total_weight)
            for weight, override in self.flagged:
                if rank < weight:
                    break
                rank -= weight
            proposal = draw_panel(self.body, self.spans, self.samplers, stream, override)
            count = occurrences(proposal, self.starts, self.order)
            assert count > 0
            if stream.randrange(count) == 0:
                return proposal, attempt
        raise Exhausted("conditioned presence proposal cap")


def absence_panel(reference, starts, panel, labels, stream):
    for attempt in range(1, PROPOSAL_CAP + 1):
        body = draw_panel(reference.bodies[panel], reference.runs[panel],
                          reference.samplers[panel], stream)
        if all(tuple(sorted(body[i:i + 3])) != labels for i in starts[panel]):
            return body, attempt
    raise Exhausted(f"absence proposal cap in panel {panel}")


def observed_reference(bodies, starts, direct_starts, reference):
    reference.verify(bodies)
    return grouped_and_replayed(bodies, starts, direct_starts)


def audit():
    cases = []
    varying_positive_counts = 0
    fallback = (0, 1, 2, 1, 0, 1, 2, 1, 3, 1, 4)
    for index, fixture in enumerate(FIXTURES):
        single = fixture if any(len(set(t)) == 3 for t in zip(fixture, fixture[1:], fixture[2:])) else fallback
        for runs in ((single,), (fixture, fallback)):
            body = ()
            spans = []
            starts = []
            for run in runs:
                low = len(body)
                spans.append((low, low + len(run)))
                starts.extend(range(low, low + len(run) - 2))
                body += run + (82,)
            types = []
            for trails in itertools.product(*(unlabelled_trails(run) for run in runs)):
                types.append(tuple(itertools.chain.from_iterable(trail + (82,) for trail in trails)))
            possible = sorted({trail[i:i + 3] for trail in types for i in starts
                               if len(set(trail[i:i + 3])) == 3})
            selected = None
            for order in possible:
                distribution = {trail: occurrences(trail, starts, order) for trail in types}
                positive_counts = {n for n in distribution.values() if n}
                key = (-len(positive_counts), sum(bool(n) for n in distribution.values()), order)
                if selected is None or key < selected[0]:
                    selected = key, distribution
            assert selected is not None
            (_, _, order), distribution = selected
            conditioned = {trail for trail, n in distribution.items() if n}
            varying_positive_counts += len({distribution[trail] for trail in conditioned}) > 1
            sampler = Present(body, spans, starts, order)
            assert sampler.probability == Fraction(len(conditioned), len(types))
            assert sampler.expected_count == Fraction(sum(distribution.values()), len(types))
            stream = rng("conditional-tiny", 2 * index + (len(runs) == 2))
            actual = Counter(sampler.draw(stream)[0] for _ in range(2048))
            assert actual.keys() == conditioned
            probability = 1 / len(conditioned)
            sd = math.sqrt(2048 * probability * (1 - probability))
            z = max((abs(n - 2048 * probability) / sd for n in actual.values()), default=0) if sd else 0
            assert z <= 6, (index, order, probability, z)
            cases.append({"runs": len(runs), "support": len(types), "conditioned": len(conditioned),
                          "probability": fractions(sampler.probability), "max_z": z, "order": order})
    assert varying_positive_counts > 0
    return {"cases": cases, "varying_positive_occurrence_counts": varying_positive_counts}


def carrier(case):
    stream = rng("conditional-carrier", case)
    opening = (66, *stream.sample(range(23), 23))
    result = []
    for length in w056.LENGTHS:
        body = list(opening)
        for _ in range(length - len(opening)):
            candidate = stream.randrange(82)
            body.append(candidate + (candidate >= body[-1]))
        result.append(tuple(body))
    return tuple(result)


def possible_assignments(bodies, runs):
    graphs = tuple(tuple(body[lo:hi] for lo, hi in spans) for body, spans in zip(bodies, runs))
    orders = tuple(tuple(paths(bigrams(run)) for run in group) for group in graphs)
    relevant, keys = choose_flags(orders)
    absence = defaultdict(lambda: Fraction(1))
    for panel, group in enumerate(graphs):
        for run, run_orders in zip(group, orders[panel]):
            edges = bigrams(run)
            denom = labelled_count(edges, run[0], run[-1])
            for order in run_orders:
                if (panel, order) in relevant:
                    n = event_count(edges, order, run[0], run[-1])
                    absence[panel, order] *= Fraction(denom - n, denom)
    mobile = {leg: 1 - missing for leg, missing in absence.items() if 0 < missing < 1}
    pairs = []
    for key, choices in keys.items():
        for left, right in choices:
            if left in mobile and right in mobile:
                pairs.append((key, left, right))
    all_pairs = []
    for first, second in itertools.combinations(pairs, 2):
        if not set(first[0][1:]) & set(second[0][1:]):
            aim = tuple(sorted((first, second)))
            mass = math.prod(mobile[choice] for row in aim for choice in row[1:])
            all_pairs.append((mass, aim))
    return all_pairs, mobile


def conditioned(case, selector, assignment, mobile, reference, starts, direct_starts, bank):
    mass, wanted = assignment
    body = list(reference.bodies)
    stream = rng(f"conditional-present-{selector}", case)
    attempts = []
    for _, first, second in wanted:
        for panel, order in (first, second):
            sampler = Present(reference.bodies[panel], reference.runs[panel], starts[panel], order)
            assert sampler.probability == mobile[panel, order]
            body[panel], n = sampler.draw(stream)
            attempts.append(n)
    plant = tuple(body)
    matches = observed_reference(plant, starts, direct_starts, reference)
    assert all(row[0] in matches for row in wanted)
    result = {"mass": fractions(mass), "nominations": wanted, "presence_attempts": attempts,
              "plant": grade(score(matches), bank)}

    erase_stream = rng(f"conditional-erase-{selector}", case)
    erase_attempts = []
    for key, _, (panel, _) in wanted:
        try:
            body[panel], n = absence_panel(reference, starts, panel, key[0], erase_stream)
        except Exhausted as exc:
            result.update(erasure_cap=str(exc), erasure_attempts=erase_attempts)
            return result
        erase_attempts.append(n)
    matches = observed_reference(tuple(body), starts, direct_starts, reference)
    assert all(row[0] not in matches for row in wanted)
    result.update(erased=grade(score(matches), bank), erasure_attempts=erase_attempts)
    return result


def trial():
    audit_path = OUT / "conditional_audit.json"
    assert audit_path.is_file()
    masks, runs = maximal_runs()
    starts = run_starts(runs)
    direct_starts = physical_starts(w056.LENGTHS)
    rows = []
    for case in range(64):
        bodies = carrier(case)
        alternatives, mobile = possible_assignments(bodies, runs)
        row = {"case": case, "attainable_disjoint_assignments": len(alternatives),
               "mobile_order_legs": len(mobile)}
        reference = Reference(bodies, masks, runs)
        stream = rng("conditional-reference", case)
        bank = []
        for index in range(99):
            sample = reference.draw(stream)
            if index == 0:
                matches = observed_reference(sample, starts, direct_starts, reference)
            else:
                reference.verify(sample)
                matches = w056.scan(sample, {3: starts})[0][3]
            bank.append(score(matches))
        sample = reference.draw(rng("conditional-uniform", case))
        row["uniform"] = grade(score(observed_reference(sample, starts, direct_starts, reference)), bank)
        if alternatives:
            worst = min(alternatives)
            best = min(alternatives, key=lambda row: (-row[0], row[1]))
            row["selectors_coincide"] = worst == best
            for selector, assignment in (("rarest", worst), ("commonest", best)):
                try:
                    row[selector] = conditioned(case, selector, assignment, mobile, reference,
                                                starts, direct_starts, bank)
                except Exhausted as exc:
                    row[selector] = {"presence_cap": str(exc)}
        rows.append(row)
    summary = {}
    for selector in ("rarest", "commonest"):
        selected = [row[selector] for row in rows if selector in row]
        enough_erase = sum("erased" in row for row in selected)
        for rule in ("primary", "compound"):
            field = rule + "_detected"
            plants = sum(row.get("plant", {}).get(field, False) for row in selected)
            erased = sum(row.get("erased", {}).get(field, False) for row in selected)
            uniform = sum(row["uniform"][field] for row in rows)
            summary[selector, rule] = {
                "selector": selector, "rule": rule, "plant_detections": plants,
                "erasure_detections": erased, "erasure_completed": enough_erase,
                "uniform_detections": uniform,
                "qualifies": plants >= 48 and enough_erase >= 48 and erased <= 5 and uniform <= 5,
            }
    return {
        "carrier_cases": len(rows),
        "mobile_disjoint_cases": sum(bool(row["attainable_disjoint_assignments"]) for row in rows),
        "coincident_selectors": sum(row.get("selectors_coincide", False) for row in rows),
        "summary": list(summary.values()), "cases": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "trial"))
    args = parser.parse_args()
    started = timestamp()
    clock = perf_counter()
    if args.stage == "audit":
        name, result = "conditional_audit.json", audit()
    else:
        name, result = "conditional_power.json", trial()
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(name, result)
    print(name, {k: result[k] for k in ("varying_positive_occurrence_counts", "mobile_disjoint_cases",
                                       "summary", "elapsed_seconds") if k in result})


if __name__ == "__main__":
    main()
