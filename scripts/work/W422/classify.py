"""Classify the frozen W378 minimum masks; serialize physical or algebraic proofs."""

import argparse
from collections import defaultdict
from copy import copy
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W378"))
import model
from model import Columns, all_cpu, build_field, normalize, projected_forms, transitions
from repair_audit import Independent, archive_eye
from replay import grouped_replay
from split_start import literal_prefix
from tagged_decks import make_witness, value

GENERATED = ROOT / "generated/work_W422"
RESULTS = ROOT / "results/work/W422"
PREVIOUS = ROOT / "results/work/W378"


def load(path):
    return json.loads(path.read_text())


def store(path, payload):
    data = json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n"
    if path.parent == RESULTS:
        assert len(data.encode()) < 2 ** 20
    staging = path.with_suffix(".tmp")
    staging.write_text(data)
    staging.replace(path)


def difference(a, b, prime):
    return {col: v for col in a.keys() | b.keys()
            if (v := (a.get(col, 0) - b.get(col, 0)) % prime)}


def words_from_audit(audit, kept):
    labels = audit.labels(kept)
    return tuple(tuple(labels[p, t] for t in range(1, len(row) + 1))
                 for p, row in enumerate(audit.rows))


def project(menu, kept, prime, deadline):
    words = menu.partition(kept)
    equations, _ = transitions(words, menu.rows, menu.cards, retag=True)
    system = build_field(equations, prime, deadline)
    rank = len(system.pivots)
    forms = projected_forms(system, menu.cards, menu.rows)
    actions = {}
    for p, (row, word) in enumerate(zip(menu.rows, words)):
        for t in range(1, len(row)):
            delta = difference(forms[p, row[t]], forms[p, row[t - 1]], prime)
            assert actions.setdefault(word[t], delta) == delta
    for word in words:
        actions.setdefault(word[0], {})
    return words, forms, actions, rank


def original_forms(audit, kept, prime, cards, deadline):
    words = words_from_audit(audit, kept)
    tagged = tuple(tuple((p, glyph) for glyph in row) for p, row in enumerate(audit.rows))
    system, _, _ = literal_prefix(words, tagged, cards, prime, deadline)
    return words, projected_forms(system, cards, audit.rows)


def pair_rows(forms, active, prime):
    """Only deduplicate proportional pair constraints; keep one real glyph pair."""
    panels = defaultdict(list)
    for card in active:
        panels[card[0]].append(card)
    rows = {}
    for group in panels.values():
        for a, b in combinations(group, 2):
            raw = tuple(sorted(difference(forms[a], forms[b], prime).items()))
            key = normalize(raw, prime) if raw else ()
            rows.setdefault(key, ((a, b), raw))
    return rows


def eliminate(row, pivot, eq, prime):
    slope = row.get(pivot, 0)
    if not slope:
        return row
    updated = row.copy()
    for column, coefficient in eq.items():
        new = (updated.get(column, 0) - slope * coefficient) % prime
        if new:
            updated[column] = new
        else:
            updated.pop(column, None)
    return updated


def verify_cover(proof, forms, prime, deadline):
    """Read a complete branch partition in preorder using fresh prefix forms."""
    pairs = [tuple(map(tuple, p)) for p in proof["pairs"]]
    assert len(set(pairs)) == len(pairs)
    assert all(a != b and a[0] == b[0] and a in forms and b in forms for a, b in pairs)
    initial = [difference(forms[a], forms[b], prime) for a, b in pairs]
    records = iter(proof["cover"])
    visited = 0

    def verify(path, root):
        nonlocal visited
        visited += 1
        assert process_time() < deadline, "cover replay budget"
        index, children = next(records)
        assert 0 <= index < len(pairs)
        row = initial[index]
        for pivot, equation in path:
            row = eliminate(row, pivot, equation, prime)
        if children == 0:
            assert not row, (pairs[index], row)
            return
        assert set(row) - {0}, (pairs[index], row)
        assert children == (1 if root else prime - 1)
        expected = {1} if root else set(range(1, prime))
        for _ in range(children):
            residue, category = next(records)
            assert category == -1 and residue in expected
            expected.remove(residue)
            equation = row.copy()
            equation[0] = (equation.get(0, 0) - residue) % prime
            pivot = max(equation)
            inverse = pow(equation[pivot], -1, prime)
            equation = {col: val * inverse % prime for col, val in equation.items() if val}
            verify((*path, (pivot, equation)), False)
        assert not expected

    verify((), True)
    assert next(records, None) is None
    return visited


def finish_exact(menu, words, forms, actions, prime, preferred, seconds):
    if prime < max(len(set(row)) for row in menu.rows):
        return None, None, {"status": "INVENTORY", "native_cpu": 0}
    active, deferred_cards, _ = model.peel(forms, prime)
    all_rows = pair_rows(forms, active, prime)
    if () in all_rows:
        pairs = [all_rows[()][0]]
        return None, {"pairs": pairs, "cover": [[0, 0]]}, {"status": "EXHAUSTED", "nodes": 1,
                                                           "native_cpu": 0}
    clauses = sorted(all_rows)
    core, deferred_variables = model.peel_constraints(clauses, prime)
    variables = sorted({col for row in core for col, _ in row})
    index = {col: i for i, col in enumerate(variables)}
    raw = [all_rows[row][1] for row in core]
    pairs = [all_rows[row][0] for row in core]
    parameters = dict(preferred)
    payload = [f"{prime} {len(variables)} {len(raw)}",
               " ".join(str(parameters.get(col, 0)) for col in variables)]
    for row in raw:
        payload.append(" ".join([str(len(row)), *(f"{index[col]} {slope}" for col, slope in row)]))
    trial = subprocess.run([str(GENERATED / "affine"), str(seconds)], text=True,
                           input="\n".join(payload) + "\n", capture_output=True, check=True)
    summary, *records = trial.stdout.splitlines()
    status, nodes, cpu = summary.split()
    report = {"status": status, "nodes": int(nodes), "native_cpu": float(cpu),
              "core_variables": len(variables), "core_pairs": len(core),
              "private_cards": len(deferred_cards), "private_parameters": len(deferred_variables)}
    if status == "UNKNOWN":
        return None, None, report
    if status == "EXHAUSTED":
        return None, {"pairs": pairs, "cover": [list(map(int, row.split())) for row in records]}, report
    assert status == "FEASIBLE" and len(records) == 1
    parameters.update(zip(variables, map(int, records[0].split())))
    witness = extend_parameters(menu, words, forms, actions, prime, parameters, active,
                                deferred_cards, deferred_variables)
    return witness, None, report


def extend_parameters(menu, words, forms, actions, prime, parameters, active,
                      deferred_cards, deferred_variables):
    """Restore the coordinates removed by the two unconditional peels."""
    for col, conditions in reversed(deferred_variables):
        disallowed = set()
        for clause in conditions:
            row = dict(clause)
            slope = row.pop(col)
            disallowed.add(-value(row, parameters, prime) * pow(slope, -1, prime) % prime)
        if parameters.get(col, 0) in disallowed:
            parameters[col] = next(v for v in range(prime) if v not in disallowed)
    occupied = defaultdict(set)
    for card in active:
        used = occupied[card[0]]
        point = value(forms[card], parameters, prime)
        assert point not in used
        used.add(point)
    for card, col in reversed(deferred_cards):
        used = occupied[card[0]]
        point = value(forms[card], parameters, prime)
        if point in used:
            position = next(v for v in range(prime) if v not in used)
            parameters[col] = (parameters.get(col, 0) + (position - point)
                               * pow(forms[card][col], -1, prime)) % prime
            point = position
        used.add(point)
    coordinates = {card: value(form, parameters, prime) for card, form in forms.items()}
    alphabet = sorted(set().union(*menu.rows))
    witness = make_witness(words, menu.rows, coordinates, prime, alphabet)
    assert dict(witness["action_scalars"]) == {a: value(expr, parameters, prime)
                                               for a, expr in actions.items()}
    return witness


def matches_original(menu, audit, kept, prime, words, forms, deadline):
    independent_words, independent = original_forms(audit, kept, prime, menu.cards, deadline)
    assert words == independent_words
    assert forms == independent
    return independent


def int_mask(mask):
    return "-".join(map(str, mask))


def eye_search(weighted_seconds, exact_seconds, pass_number):
    start, wall_start = all_cpu(), monotonic()
    frontier = load(RESULTS / "frontier.json")["combined_masks"]
    menu, _, _ = model.eye_problem()
    audit, _ = archive_eye()
    reference = load(PREVIOUS / "weighted.json")["selected"]
    assert reference["deletions"] == load(PREVIOUS / "minimum.json")["deletions"]
    prior = {tuple(reference["deletions"]): reference}
    existing = RESULTS / "classification.json"
    if existing.exists():
        report = load(existing)
        prior.update({tuple(row["deletions"]): row for row in report["decisions"]
                      if row["status"] == "FEASIBLE"})
    else:
        report = {"decisions": [], "passes": {}}
    assert str(pass_number) not in report["passes"]
    past = {tuple(row["deletions"]): row for row in report["decisions"]}
    report["passes"][str(pass_number)] = {"weighted_seconds_per_mask": weighted_seconds,
                                          "exact_seconds_per_mask": exact_seconds,
                                          "attempts": []}
    entry = report["passes"][str(pass_number)]
    model.GENERATED = GENERATED
    for ordinal, mask in enumerate(frontier):
        key = tuple(mask)
        if key in past and pass_number != 1 and past[key]["status"] != "UNKNOWN":
            continue
        kept = set(menu.columns) - set(mask)
        variant = copy(menu)
        if pass_number % 2 == 0:
            variant.cards = tuple(reversed(menu.cards))
        words, forms, actions, rank = project(variant, kept, 83, process_time() + 8)
        original = matches_original(variant, audit, kept, 83, words, forms, process_time() + 8)
        warm_candidates = sorted(prior, key=lambda source: (len(set(source) ^ set(mask)), source))
        warm_mask = warm_candidates[0] if pass_number == 1 else warm_candidates[-1]
        warm = prior[warm_mask]["witness"]
        preferred = model.warm_parameters(variant, warm, 83)
        total_begin = all_cpu()
        witness, proof, trial = finish_exact(variant, words, forms, actions, 83, preferred, exact_seconds)
        attempt = {"deletions": mask, "warm_mask": warm_mask, "rank": rank,
                   "read_forms": len(forms), "action_forms": len(actions), "exact": trial}
        if witness is None and proof is None and weighted_seconds:
            if () not in pair_rows(forms, sorted(forms), 83):
                coords, diagnostic = model.finish(variant, kept, forms, 83, warm,
                                                  weighted_seconds, min(5, weighted_seconds / 4),
                                                  422000 + 20 * pass_number + ordinal,
                                                  diagnostic=True, weighted=True)
                attempt["weighted"] = diagnostic
                if coords is not None and len({(p, x) for (p, _), x in coords.items()}) == len(forms):
                    witness = make_witness(words, menu.rows, coords, 83, sorted(audit.alphabet))
        result = {"deletions": mask, "status": "UNKNOWN"}
        if witness is not None:
            result.update(status="FEASIBLE", source=f"pass {pass_number}", witness=witness)
        elif key in prior:
            assert proof is None
            result.update(status="FEASIBLE", source="archived W378", witness=prior[key]["witness"])
        elif proof is not None:
            target = RESULTS / f"cover_{int_mask(mask)}.json"
            nodes = verify_cover(proof, original, 83, process_time() + 30)
            result.update(status="EXHAUSTED", cover=target.name, replayed_nodes=nodes)
            if len(json.dumps(proof, separators=(",", ":")).encode()) >= 2 ** 20 - 1:
                target = GENERATED / target.name
                result["cover"] = str(target.relative_to(ROOT))
            store(target, proof)
        if result["status"] == "FEASIBLE":
            result["replay"] = audit.witness(result)
            result["alternative_replay"] = grouped_replay(audit, result)
            assert result["alternative_replay"]["reachable_orbit_size"] == 83
            prior[key] = result
        attempt["aggregate_cpu"] = all_cpu() - total_begin
        entry["attempts"].append(attempt)
        past[key] = result
        report["decisions"] = [past[item] for item in sorted(past)]
        entry["aggregate_cpu"] = all_cpu() - start
        entry["wall_seconds"] = monotonic() - wall_start
        store(existing, report)
        print(mask, result["status"], trial, attempt.get("weighted"), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pass-number", type=int, required=True)
    parser.add_argument("--weighted", type=float, required=True)
    parser.add_argument("--exact", type=float, required=True)
    args = parser.parse_args()
    assert (args.pass_number, args.weighted, args.exact) in {(1, 24, 12), (2, 80, 65)}
    eye_search(args.weighted, args.exact, args.pass_number)


if __name__ == "__main__":
    main()
