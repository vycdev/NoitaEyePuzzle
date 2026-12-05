"""Whole-column Boolean repair model and projected prime-field completion."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import resource
import subprocess
import sys
from time import process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W351"))

from column_repair import Columns, eye_menu
from constructive_incremental import cell_shifts
from repair_witness import smallest_supports
from screen import RECIPES, RESULTS as ARCHIVE, TARGET, independent_catalogue, replay_incidence
from graph import csv_rows
from split_start import build_field, checkpoint, original_terms, transitions
from tagged_decks import make_witness, peel, projected_forms, value

NAME = "constructive_100_2"
GENERATED = ROOT / "generated/work_W378"
RESULTS = ROOT / "results/work/W378"
BINARY = GENERATED / "complete"


def independent_eye():
    """Reconstruct the physical CSV rows and columns for the audit route."""
    csv = csv_rows()
    patterns, _, _ = independent_catalogue(csv, RECIPES[NAME])
    incidence = replay_incidence(csv, patterns, "all", TARGET, False)
    keys = sorted(key for key, cells in incidence.columns.items() if len(cells) >= 2)
    anchors = {i for i, (signature, offset) in enumerate(keys) if signature[offset] != "."}
    columns = {i: tuple(sorted(incidence.columns[key])) for i, key in enumerate(keys)}
    return tuple(tuple(row[1:]) for row in csv), keys, columns, anchors


def eye_problem():
    menu, rebuild, rows, keys = eye_menu(NAME)
    audit_rows, audit_keys, columns, anchors = independent_eye()
    assert (rows, keys, menu.columns, menu.anchors) == (audit_rows, audit_keys, columns, anchors)
    assert len(menu.anchors) == 146 and len(menu.removable) == 225
    assert sum(map(len, rows)) == 1027 and all(TARGET not in cells for cells in columns.values())
    assert TARGET in menu.index and all(len(set(row)) <= 83 for row in rows)
    return menu, rebuild, keys


def projection(menu, kept, prime, deadline):
    """Eliminate shared displacements, retaining original-row collision lineage."""
    words = menu.partition(kept)
    generators, refs = transitions(words, menu.rows, menu.cards, retag=True)
    system = build_field(generators, prime, deadline)
    seen = defaultdict(dict)
    for index, (panel, glyph) in enumerate(menu.cards, 1):
        checkpoint(deadline)
        coordinates, lineage = system.reduce({index: 1})
        key = tuple(sorted(coordinates.items()))
        chosen = seen[panel].setdefault(key, index)
        if chosen != index:
            residual, lineage = system.reduce({chosen: 1, index: prime - 1})
            assert not residual
            return words, None, {"cards": (menu.cards[chosen - 1], (panel, glyph)),
                                 "terms": original_terms(lineage, refs, prime)}
    return words, projected_forms(system, menu.cards, menu.rows), None


def normalize(row, prime):
    factor = pow(row[0][1], -1, prime)
    return tuple((variable, coefficient * factor % prime) for variable, coefficient in row)


def constraint_forms(forms, active, prime, weighted=False):
    panels = defaultdict(list)
    for card in active:
        panels[card[0]].append(card)
    distinct = Counter()
    for cards in panels.values():
        for left, right in combinations(cards, 2):
            a, b = forms[left], forms[right]
            difference = []
            for variable in sorted(a.keys() | b.keys()):
                coefficient = (a.get(variable, 0) - b.get(variable, 0)) % prime
                if coefficient:
                    difference.append((variable, coefficient))
            assert difference, (left, right)
            distinct[normalize(difference, prime)] += 1
    return distinct if weighted else sorted(distinct)


def peel_constraints(clauses, prime):
    """Any variable in fewer than p inequalities can be extended in reverse."""
    incidence = defaultdict(set)
    for number, row in enumerate(clauses):
        for variable, _ in row:
            incidence[variable].add(number)
    queue = sorted(variable for variable, rows in incidence.items() if len(rows) < prime)
    deferred = []
    while queue:
        variable = queue.pop()
        numbers = sorted(incidence.pop(variable, ()))
        if not numbers:
            continue
        deferred.append((variable, tuple(clauses[number] for number in numbers)))
        for number in numbers:
            for other, _ in clauses[number]:
                if other == variable:
                    continue
                incidence[other].remove(number)
                if len(incidence[other]) == prime - 1:
                    queue.append(other)
    active = sorted(set().union(*incidence.values()))
    return [clauses[number] for number in active], deferred


def normalization(clauses, variables):
    """Choose one nonzero coordinate for scaling each independent component."""
    parent = {variable: variable for variable in variables}

    def root(variable):
        while parent[variable] != variable:
            parent[variable] = parent[parent[variable]]
            variable = parent[variable]
        return variable

    for clause in clauses:
        first = clause[0][0]
        for variable, _ in clause[1:]:
            first, second = sorted((root(first), root(variable)))
            parent[second] = first
    fixed = {}
    for clause in clauses:
        if len(clause) == 1:
            variable = clause[0][0]
            fixed.setdefault(root(variable), variable)
    return fixed, {variable: root(variable) for variable in variables}


def warm_parameters(menu, witness, prime):
    index = {card: i for i, card in enumerate(menu.cards, 1)}
    if witness is None:
        return {}
    prefer = {}
    for p, (row, deck) in enumerate(zip(menu.rows, witness["reset_decks"])):
        coordinates = {glyph: coordinate for coordinate, glyph in enumerate(deck)}
        for glyph in set(row):
            prefer[index[p, glyph]] = (coordinates[glyph] - coordinates[row[0]]) % prime
    return prefer


def finish(menu, kept, forms, prime, warm, local, exact, seed, *, diagnostic=False, weighted=False):
    active, deferred_cards, _ = peel(forms, prime)
    multiplicity = constraint_forms(forms, active, prime, weighted)
    clauses = sorted(multiplicity) if weighted else multiplicity
    core, deferred_variables = peel_constraints(clauses, prime)
    variables = sorted({variable for clause in core for variable, _ in clause})
    indices = {variable: index for index, variable in enumerate(variables)}
    fixed, components = normalization(core, variables)
    preferred = warm_parameters(menu, warm, prime)
    scales = {root: pow(preferred[variable], -1, prime)
              for root, variable in fixed.items() if preferred.get(variable, 0)}
    choices = [(preferred[variable] * scales.get(components[variable], 1)) % prime
               if variable in preferred else -1 for variable in variables]
    payload = [
        f"{prime} {len(variables)} {len(core)} {len(fixed)}",
        " ".join(map(str, choices)),
        " ".join(str(indices[variable]) for variable in fixed.values()),
        *(" ".join([str(len(clause)), *([str(multiplicity[clause])] if weighted else []),
                    *(f"{indices[v]} {c}" for v, c in clause)])
          for clause in core),
    ]
    binary = GENERATED / ("complete_weighted" if weighted else "complete_probe") if diagnostic else BINARY
    completed = subprocess.run([str(binary), str(local), str(exact), str(seed)],
                               input="\n".join(payload) + "\n", text=True,
                               stdout=subprocess.PIPE, check=True)
    output = completed.stdout.splitlines()
    status, steps, nodes, unsatisfied, seconds, *extra = output[0].split()
    report = {"status": status, "local_steps": int(steps), "exact_nodes": int(nodes),
              "best_core_violations": int(unsatisfied) if int(unsatisfied) < 2 ** 31 - 1 else None,
              "native_cpu": float(seconds), "forms": len(forms), "card_peel": len(deferred_cards),
              "distinct_inequalities": len(clauses), "core_variables": len(variables),
              "core_inequalities": len(core), "gauges": len(fixed)}
    if weighted:
        report["weighted_cost"], report["neighborhoods"], report["neighborhood_nodes"] = map(int, extra)
    strict = status == "FEASIBLE"
    if not strict and (not diagnostic or len(output) < 2):
        return None, report

    values = list(map(int, output[1].split())) if len(output) > 1 else []
    assert len(values) == len(variables)
    parameters = dict(preferred)
    parameters.update(zip(variables, values))
    for variable, conditions in reversed(deferred_variables):
        forbidden = set()
        for row in conditions:
            slope = dict(row)[variable]
            total = sum(coefficient * parameters.get(other, 0)
                        for other, coefficient in row if other != variable)
            forbidden.add(-total * pow(slope, -1, prime) % prime)
        current = parameters.get(variable, 0)
        parameters[variable] = (current if current not in forbidden else
                                next(candidate for candidate in range(prime) if candidate not in forbidden))
    if strict:
        assert all(value(dict(row), parameters, prime) != 0 for row in clauses)
    occupied = defaultdict(set)
    for card in active:
        position = value(forms[card], parameters, prime)
        if strict:
            assert position not in occupied[card[0]]
        occupied[card[0]].add(position)
    for card, variable in reversed(deferred_cards):
        panel = card[0]
        current = value(forms[card], parameters, prime)
        position = (current if current not in occupied[panel] else
                    next(candidate for candidate in range(prime) if candidate not in occupied[panel]))
        change = (position - current) * pow(forms[card][variable], -1, prime)
        parameters[variable] = (parameters.get(variable, 0) + change) % prime
        occupied[panel].add(position)

    coordinates = {card: value(form, parameters, prime) for card, form in forms.items()}
    if diagnostic:
        return coordinates, report
    assert len({(p, coordinates[p, g]) for p, g in forms}) == len(forms)
    alphabet = tuple(sorted(set().union(*menu.rows)))
    assert len(alphabet) == prime
    witness = make_witness(menu.partition(kept), menu.rows, coordinates, prime, alphabet)
    return witness, report


def remove_unsatisfied(menu, kept, witness):
    """Maximize all compatible column Booleans for this exact deck assignment."""
    physical = cell_shifts(menu.partition(kept), witness)
    satisfied = {col for col, cells in menu.columns.items()
                 if len({physical[cell] for cell in cells}) == 1}
    assert kept <= satisfied
    words = menu.partition(satisfied)
    shifts = {}
    for p, word in enumerate(words):
        for t, action in enumerate(word, 1):
            shift = physical[p, t]
            assert shifts.setdefault(action, shift) == shift
    return sorted(menu.removable - satisfied), {**witness, "action_scalars": sorted(shifts.items())}


def all_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime
