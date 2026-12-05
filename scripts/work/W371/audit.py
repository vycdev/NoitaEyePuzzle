"""Reopen decisions and replay them from the independent carrier or seeded plants."""

import argparse
from collections import Counter
import json
from random import Random
from time import monotonic, process_time

from run import (CATALOGUE, GENERATED, RESULTS, SEED, child_cpu, digest, native_verify,
                 paired_plant, rebuild_csv, stamp, write)
from domains import Domains
from literal import Literal, write_dimacs
from model import Model, check_witness
from projected import solve as solve_projected, verify as verify_projected
from replay import rebuild


def controls():
    now = process_time() + child_cpu(), monotonic()
    receipt = json.loads((RESULTS / 'sparse.json').read_text())
    words = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    rng = Random(SEED)
    observed = iter(receipt['entries'])
    counts = Counter()
    proofs = {}
    for _ in range(receipt['attempts']):
        plant = paired_plant(words, actions, rng)
        if plant is None:
            continue
        pos, arb, planted = plant
        for label, rows in (('dihedral', pos), ('arbitrary', arb)):
            previous = next(observed)
            assert previous['moves'] == label
            model = Model(words, rows, 83)
            other = rebuild(words, rows, 83)
            if label == 'dihedral':
                domain = Domains(other, literal=True)
                state = domain.initial[:]
                chart = {**planted['coordinates'], other.start: planted['start']}
                for i, card in enumerate(domain.coords):
                    state[i] = 1 << chart[card]
                assert domain.propagate(state) and all(mask & (mask - 1) == 0 for mask in state)
                counts['domain_edges_at_supplied_chart'] += len(domain.edges)
            quotient = solve_projected(model, process_time() + 10)
            assert quotient['status'] == previous['quotient']['status']
            if quotient['status'] == 'SAT':
                witness = quotient['witness']
                assert Literal(other, True).accept_witness(witness)
                check = check_witness(other.words, other.rows, 83, witness, True)
                assert check == previous['quotient']['independent_replay']
                counts['physical_observations'] += check['observations']
                counts['reverse_action_visits'] += check['reverse_actions']
            elif quotient['status'] == 'UNSAT':
                checked = verify_projected(other, quotient['certificate'], process_time() + 10)
                assert checked == previous['quotient']['independent_replay']
                counts['theory_blocking_clauses'] += checked['field_clauses']
            for stage in ('unsigned', 'full'):
                arm = previous.get(stage, {})
                if arm.get('status') != 'UNSAT' or arm['proof_check'].get('explicit_empty_base_clause'):
                    continue
                path = GENERATED / f'pair{previous["pair"]}_{label}_{stage}.drat'
                formula = Literal(other, stage == 'full').formula
                checked = native_verify(formula, path, process_time() + 60)
                assert checked == arm['proof_check']
                counts['native_rup_steps'] += checked['derived_lines']
                proofs[path.name] = digest(path)
            counts[f'{label}_{quotient["status"]}'] += 1
    assert next(observed, None) is None
    write(RESULTS / 'controls_audit.json', {'counts': counts, 'proofs': proofs, **stamp(now)})
    print(dict(counts), stamp(now), flush=True)


def target():
    now = process_time() + child_cpu(), monotonic()
    receipt = json.loads((RESULTS / 'target.json').read_text())
    assert receipt['catalogue'] == CATALOGUE
    model = rebuild_csv()
    checks = {}
    for stage, decision in receipt['stages'].items():
        full = stage != 'unsigned'
        literal = Literal(model, full)
        formula = GENERATED / f'audit_{stage}.cnf'
        write_dimacs(literal.formula, formula)
        if 'formula' in decision:
            assert digest(formula) == decision['formula']
        check = {'status': decision['status']}
        if decision['status'] == 'SAT':
            witness = decision['witness']
            witness['coordinates'] = {int(g): c for g, c in witness['coordinates'].items()}
            if full:
                witness['moves'] = {int(a): move for a, move in witness['moves'].items()}
            assert literal.accept_witness(witness)
            check['result'] = check_witness(model.words, model.rows, 83, witness, full)
        elif decision['status'] == 'UNSAT':
            if stage == 'full_quotient':
                check['result'] = verify_projected(model, decision['certificate'], process_time() + 45)
            elif decision['independent_replay'].get('explicit_empty_base_clause'):
                assert () in literal.formula.clauses
                check['result'] = {'explicit_empty_base_clause': True}
            else:
                path = GENERATED / f'target_{stage}.drat'
                assert digest(path) == decision['proof']
                check['result'] = native_verify(literal.formula, path, process_time() + 45, formula)
        if 'result' in check:
            assert check['result'] == decision['independent_replay']
        checks[stage] = check
        formula.unlink()
    write(RESULTS / 'target_audit.json', {'replays': checks, **stamp(now)})
    print(checks, stamp(now), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    if stage == 'controls':
        controls()
    else:
        target()


if __name__ == '__main__':
    main()
