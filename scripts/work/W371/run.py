"""Qualification, sealed incidence reconstruction, and the single W371 decision."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import resource
import signal
import subprocess
import sys
from time import monotonic, process_time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W357'))
from run357 import eye_models
from reset_graph import RECIPES, TARGET, action_words, csv_rows, independent_catalogue, replay_incidence
from model import Model, check_witness, physical_rows
from replay import rebuild
from sparse_controls import plant as preceding_plant
from w357_controls import chart_oracle, literal_oracle, normalized_witness

from field import complete_fixed, grouped_chart
from literal import Formula, Literal, load, modular_difference, store, write_dimacs
from rup import RUP, verify
from projected import solve as solve_projected, verify as verify_projected
from z3_engine import Engine


CATALOGUE = 'january_50_5'
SEED = 20261205371
RESULTS = ROOT / 'results/work/W371'
GENERATED = ROOT / 'generated/work_W371'


def write(path, obj):
    body = json.dumps(obj, separators=(',', ':'), sort_keys=True, allow_nan=False) + '\n'
    if path.parent == RESULTS:
        assert len(body.encode()) < 2 ** 20
    path.write_text(body)


def digest(path):
    h = sha256()
    count = 0
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            h.update(chunk)
            count += len(chunk)
    return {'size': count, 'sha256': h.hexdigest()}


def child_cpu():
    info = resource.getrusage(resource.RUSAGE_CHILDREN)
    return info.ru_utime + info.ru_stime


def stamp(now):
    return {'cpu_seconds': process_time() + child_cpu() - now[0], 'wall_seconds': monotonic() - now[1]}


def native_verify(formula, trace, deadline, cnf=None):
    if cnf is None:
        cnf = trace.with_suffix('.replay.cnf')
        write_dimacs(formula, cnf)
    try:
        result = subprocess.run([str(GENERATED / 'rup_check'), str(cnf), str(trace)],
                                timeout=max(0.01, deadline - process_time()),
                                capture_output=True, text=True, check=False)
    except subprocess.TimeoutExpired as error:
        raise TimeoutError('native RUP replay limit') from error
    assert result.returncode == 0, result.stderr.strip()
    return json.loads(result.stdout)


def reject(operation):
    try:
        operation()
    except (AssertionError, KeyError, ValueError):
        return True
    raise AssertionError('corruption accepted')


def rebuild_csv():
    rows = csv_rows()
    catalogue, _, _ = independent_catalogue(rows, RECIPES[CATALOGUE])
    incidence = replay_incidence(rows, catalogue, 'all', TARGET, False)
    assert all(TARGET not in column for column in incidence.columns.values())
    return rebuild(action_words(rows, incidence.labels), tuple(row[1:] for row in rows), 83)


def skeleton():
    now = process_time(), monotonic()
    primary, other, origins, catalogue, stats = eye_models(CATALOGUE)
    assert primary.words == other.words
    assert len(primary.actions) == 862 and len(primary.clauses) == 165
    path = GENERATED / 'incidence.json'
    write(path, primary.words)
    write(RESULTS / 'incidence.json', {'catalogue': CATALOGUE, 'classes': len(primary.actions),
          'raw_ties': len(primary.clauses), 'patterns': len(catalogue), 'instances': stats['instances'],
          'direct_links': len(origins.edges), 'panel_lengths': list(map(len, primary.words)),
          'incidence': digest(path), **stamp(now)})


def modular_checks():
    total = 0
    for prime in (3, 5, 83):
        formula = Formula()
        size = (prime - 1).bit_length()
        a, b = [tuple(formula.variable() for _ in range(size)) for _ in range(2)]
        out = modular_difference(formula, a, b, prime)
        for x, y in product(range(prime), repeat=2):
            inputs = {}
            store(inputs, a, x)
            store(inputs, b, y)
            assignment = formula.evaluate(inputs)
            assert formula.accepts(assignment)
            assert load(assignment, out) == (x-y) % prime
            total += 1
    return total


def checked_sat(engine, literal, primary, other, timeout, path, phases=None, proof_deadline=float('inf')):
    record = {'variables': literal.formula.size, 'clauses': len(literal.formula.clauses)}
    if () in literal.formula.clauses:
        answer = {'status': 'UNSAT', 'cpu_seconds': 0.0}
    else:
        answer = engine.solve(literal.formula, timeout, path, phases)
    result = record | answer
    if answer['status'] == 'SAT':
        witness = literal.decode(result.pop('assignment'), primary)
        result['witness'] = witness
        result['physical_or_distance_replay'] = check_witness(other.words, other.rows, other.prime, witness, literal.full)
        assert literal.accept_witness(witness)
    elif answer['status'] == 'UNSAT':
        independent = Literal(other, literal.full)
        assert independent.formula.clauses == literal.formula.clauses
        if () in independent.formula.clauses:
            result['proof_check'] = {'explicit_empty_base_clause': True}
        else:
            try:
                checker = native_verify if path.stat().st_size > 256000 else verify
                result['proof_check'] = checker(independent.formula, path, proof_deadline)
            except (AssertionError, KeyError, TimeoutError) as error:
                result.update(status='UNKNOWN', unchecked_solver_status='UNSAT', reason=str(error)[:250])
    return result


def projected_check(primary, other, timeout):
    outcome = solve_projected(primary, process_time() + timeout)
    if outcome['status'] == 'SAT':
        witness = outcome['witness']
        assert Literal(primary, True).accept_witness(witness)
        outcome['independent_replay'] = check_witness(other.words, other.rows, other.prime, witness, True)
    elif outcome['status'] == 'UNSAT':
        outcome['independent_replay'] = verify_projected(other, outcome['certificate'], process_time() + timeout)
    return outcome


def finite_boolean_cover(literal, independent, deadline):
    variables = [v for coord in literal.coordinates.values() for v in coord if type(v) is int]
    if literal.full:
        variables.extend(literal.action_bits.values())
    else:
        variables.extend(literal.ties)
    assert len(variables) == len(set(variables))
    checker = RUP(literal.formula.clauses)
    certificate = []

    def visit(blocker, depth):
        if process_time() >= deadline:
            raise TimeoutError('tiny Boolean cover limit')
        if not checker.conflicts(tuple(-v for v in blocker)):
            if depth == len(variables):
                return False
            pivot = variables[depth]
            if not visit((*blocker, pivot), depth + 1) or not visit((*blocker, -pivot), depth + 1):
                return False
            assert checker.conflicts(tuple(-v for v in blocker))
        checker.add(blocker)
        certificate.append(blocker)
        return True

    if not visit((), 0):
        return None
    assert certificate and not certificate[-1]
    second = Literal(independent, literal.full)
    assert second.formula.clauses == literal.formula.clauses
    verifier = RUP(second.formula.clauses)
    for row in certificate:
        assert verifier.conflicts(tuple(-v for v in row))
        verifier.add(row)
    return {'derived_lines': len(certificate), 'method': 'finite Boolean RUP cover'}


def tiny(prime):
    now = process_time(), monotonic()
    words, possible, dihedral = literal_oracle(prime)
    path = GENERATED / f'tiny_f{prime}.drat'
    engine = Engine()
    counts = Counter()
    proof_lines = 0
    theory_lines = 0
    for (i, j), traces in possible.items():
        pair = words[i], words[j]
        for rows in sorted(traces):
            primary = Model(pair, rows, prime)
            other = rebuild(pair, rows, prime)
            expect_unsigned = chart_oracle(pair, rows, prime)
            expect_full = rows in dihedral[i, j]
            for full, expected in ((False, expect_unsigned), (True, expect_full)):
                literal = Literal(primary, full)
                outcome = checked_sat(engine, literal, primary, other, 2, path)
                if outcome['status'] == 'UNKNOWN' and outcome.get('unchecked_solver_status') == 'UNSAT':
                    checked = finite_boolean_cover(literal, other, process_time() + 2)
                    assert checked is not None, (pair, rows, full, outcome)
                    outcome.update(status='UNSAT', proof_check=checked)
                    counts['finite_cover_fallbacks'] += 1
                assert outcome['status'] == ('SAT' if expected else 'UNSAT'), (pair, rows, full, outcome)
                counts[f'{"full" if full else "unsigned"}_{outcome["status"]}'] += 1
                proof_lines += outcome.get('proof_check', {}).get('derived_lines', 0)
            quotient = projected_check(primary, other, 2)
            assert quotient['status'] == ('SAT' if expect_full else 'UNSAT'), (pair, rows, quotient)
            counts[f'quotient_{quotient["status"]}'] += 1
            theory_lines += quotient.get('independent_replay', {}).get('field_clauses', 0)
            counts['unsigned_only'] += expect_unsigned and not expect_full
    write(RESULTS / f'tiny_f{prime}.json', {'field': prime, 'word_pairs': len(possible), 'counts': counts,
                           'verified_derived_clauses': proof_lines, 'verified_theory_clauses': theory_lines, 'solver': engine.version,
                           'modular_checks': modular_checks() if prime == 5 else None, **stamp(now)})
    print(prime, counts, proof_lines, stamp(now), flush=True)


def paired_plant(words, actions, rng):
    """W357's generation schedule, retaining the supplied legal key for the literal check."""
    duplicate = Random()
    duplicate.setstate(rng.getstate())
    p = 83
    top = rng.randrange(p)
    deck = rng.sample(range(p), p)
    heads = {a: (top + rng.randrange(1, p)) % p for a in actions}
    signs = [rng.choice((-1, 1)) for _ in actions]
    moves = {a: (sign, (heads[a] - sign * top) % p) for a, sign in zip(actions, signs)}
    legal = {a: [(sign * x + offset) % p for x in range(p)] for a, (sign, offset) in moves.items()}
    arbitrary = {}
    for a in actions:
        permutation = rng.sample(range(p), p)
        source = permutation.index(heads[a])
        permutation[top], permutation[source] = permutation[source], permutation[top]
        arbitrary[a] = permutation
    dihedral_rows = physical_rows(words, deck, legal, top)
    arbitrary_rows = physical_rows(words, deck, arbitrary, top)
    old = preceding_plant(words, actions, duplicate)
    assert rng.getstate() == duplicate.getstate()
    if not old:
        return None
    assert old[:2] == (dihedral_rows, arbitrary_rows)
    return dihedral_rows, arbitrary_rows, normalized_witness(deck, top, moves, dihedral_rows, p)


def corruption_controls(engine):
    formula = Formula()
    a, b = formula.variable(), formula.variable()
    for row in ((a, b), (-a, b), (a, -b), (-a, -b)):
        formula.clause(*row)
    proof = GENERATED / 'known_valid.drat'
    corruption = GENERATED / 'known_bad.drat'
    assert engine.solve(formula, 2, proof)['status'] == 'UNSAT'
    valid = verify(formula, proof)
    lines = proof.read_text().splitlines()
    assert lines[-1] == '0' and valid['derived_lines'] > 1
    removal = next(i for i, line in enumerate(lines) if line[0] not in 'idc')
    corruption.write_text('\n'.join(lines[:removal] + ['0']) + '\n')
    assert reject(lambda: verify(formula, corruption))
    assert native_verify(formula, proof, process_time() + 3) == valid
    assert reject(lambda: native_verify(formula, corruption, process_time() + 3))
    return valid


def sparse():
    now = process_time(), monotonic()
    words = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
    actions = tuple(dict.fromkeys(action for word in words for action in word))
    rng = Random(SEED)
    engine = Engine()
    bad_proof = corruption_controls(engine)
    records = []
    corrupt_theory = False
    pairs = trials = 0
    for trials in range(1, 65):
        planted = paired_plant(words, actions, rng)
        if planted is None:
            continue
        pairs += 1
        pos, arb, witness = planted
        for label, rows in (('dihedral', pos), ('arbitrary', arb)):
            primary = Model(words, rows, 83)
            other = rebuild(words, rows, 83)
            unsigned = Literal(primary, False)
            full = Literal(primary, True)
            entry = {'pair': pairs, 'moves': label}
            if label == 'dihedral':
                assert unsigned.accept_witness(witness) and full.accept_witness(witness)
                entry['supplied_replay'] = check_witness(words, rows, 83, witness, True)
                if pairs == 1:
                    broken = {'coordinates': witness['coordinates'].copy(), 'start': witness['start'],
                              'moves': witness['moves']}
                    broken['coordinates'][2] = broken['coordinates'][1]
                    assert not full.accept_witness(broken)
                    entry['corrupted_witness_rejected'] = reject(lambda: check_witness(words, rows, 83, broken, True))
            guess, stats = grouped_chart(primary, process_time() + 15)
            entry['candidate'] = stats
            for literal, name in ((unsigned, 'unsigned'), (full, 'full')):
                if name == 'full' and entry['unsigned']['status'] != 'SAT':
                    break
                if name == 'full':
                    guess = complete_fixed(primary, chart)
                if guess is not None:
                    assert literal.accept_witness(guess)
                    check = check_witness(other.words, other.rows, other.prime, guess, literal.full)
                    outcome = {'status': 'SAT', 'method': 'group candidate' if not literal.full else 'fixed-chart XOR',
                               'physical_or_distance_replay': check, 'witness': guess}
                else:
                    timeout = 20 if name == 'unsigned' else 25
                    output = GENERATED / f'pair{pairs}_{label}_{name}.drat'
                    outcome = checked_sat(engine, literal, primary, other, timeout, output,
                                          literal.phases(chart) if literal.full else None,
                                          process_time() + timeout + 25)
                    outcome['method'] = 'Boolean search'
                    if outcome['status'] != 'UNSAT':
                        output.unlink(missing_ok=True)
                chart = outcome.pop('witness', None)
                entry[name] = outcome
            quotient = projected_check(primary, other, 10)
            if label == 'dihedral':
                assert quotient['status'] == 'SAT'
            if quotient['status'] == 'UNSAT' and not corrupt_theory:
                damaged = json.loads(json.dumps(quotient['certificate']))
                term = next(row['terms'][0] for row in damaged['reasons'] if row['terms'])
                term[1] = 1 + term[1] % 82
                corrupt_theory = reject(lambda: verify_projected(other, damaged))
            quotient.pop('witness', None)
            quotient.pop('certificate', None)
            entry['quotient'] = quotient
            records.append(entry)
            print('pair', pairs, label, {arm: entry[arm]['status'] for arm in ('unsigned', 'full', 'quotient') if arm in entry},
                  stats, flush=True)
        if pairs == 8:
            break
    positives = sum(r.get('full', {}).get('status') == 'SAT' for r in records if r['moves'] == 'dihedral')
    assert pairs == 8 and corrupt_theory
    write(RESULTS / 'sparse.json', {'seed': SEED, 'attempts': trials, 'pairs': pairs, 'completed_positives': positives,
          'bad_proof_rejected': True, 'bad_theory_reason_rejected': corrupt_theory,
          'good_control_proof': bad_proof, 'qualified': positives >= 6,
          'entries': records, **stamp(now)})
    print('sparse complete', pairs, positives, stamp(now), flush=True)


def target():
    qualified = json.loads((RESULTS / 'sparse.json').read_text())
    assert qualified['qualified'] and qualified['bad_theory_reason_rejected']
    for prime in (3, 5):
        tiny_receipt = json.loads((RESULTS / f'tiny_f{prime}.json').read_text())
        assert tiny_receipt['counts']['quotient_SAT'] == tiny_receipt['counts']['full_SAT']
    receipt_path = RESULTS / 'target.json'
    assert not receipt_path.exists(), 'the target decision is already recorded'
    resource.setrlimit(resource.RLIMIT_CPU, (2400, 2400))
    file_cap = 512 * 1024 ** 2
    resource.setrlimit(resource.RLIMIT_FSIZE, (file_cap, file_cap))
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    now = process_time() + child_cpu(), monotonic()
    search_end = now[0] + 1790
    replay_end = now[0] + 2390
    primary, _, _, _, _ = eye_models(CATALOGUE)
    recorded = tuple(tuple(row) for row in json.loads((GENERATED / 'incidence.json').read_text()))
    assert primary.words == recorded
    guess, proposal = grouped_chart(primary, min(process_time() + 180, search_end - 20))
    engine = Engine()
    stages = {}
    other = None

    def seal():
        write(receipt_path, {'catalogue': CATALOGUE, 'proposal': proposal, 'stages': stages,
                             'solver': engine.version, **stamp(now)})

    def independent():
        nonlocal other
        if other is None:
            other = rebuild_csv()
            assert (other.words, other.rows, other.steps, other.clauses) == (primary.words, primary.rows,
                                                                          primary.steps, primary.clauses)
        return other

    def arm(literal, chart, seconds, stage, warm=None):
        start = process_time()
        original = GENERATED / f'target_{stage}.cnf'
        write_dimacs(literal.formula, original)
        proof = GENERATED / f'target_{stage}.drat'
        if chart is not None:
            assert literal.accept_witness(chart)
            method = 'fixed-chart XOR' if literal.full else 'group candidate'
            answer = {'status': 'SAT', 'witness': chart}
        elif () in literal.formula.clauses:
            method = 'explicit Boolean contradiction'
            answer = {'status': 'UNSAT'}
        else:
            method = 'Boolean search'
            remaining = seconds - (process_time() - start)
            if remaining <= 2:
                answer = {'status': 'UNKNOWN', 'reason': 'search budget spent'}
            else:
                answer = engine.solve(literal.formula, remaining - 2, proof, warm)
                if answer['status'] == 'SAT':
                    answer['witness'] = literal.decode(answer.pop('assignment'), primary)
        answer.update(method=method, model_cpu_seconds=process_time() - start,
                      formula=digest(original), variables=literal.formula.size, clauses=len(literal.formula.clauses))
        print(stage, answer['status'], answer['method'], stamp(now), flush=True)
        if answer['status'] != 'UNKNOWN':
            alt = independent()
            second = Literal(alt, literal.full)
            assert second.formula.clauses == literal.formula.clauses
            if answer['status'] == 'SAT':
                witness = answer['witness']
                assert second.accept_witness(witness)
                answer['independent_replay'] = check_witness(alt.words, alt.rows, 83, witness, literal.full)
            else:
                try:
                    remaining = replay_end - child_cpu() - (30 if not literal.full else 0)
                    answer['independent_replay'] = ({'explicit_empty_base_clause': True}
                        if () in second.formula.clauses else native_verify(second.formula, proof, remaining))
                except (AssertionError, KeyError, TimeoutError) as error:
                    answer.update(status='UNKNOWN', unchecked_solver_status='UNSAT', reason=str(error)[:250])
        if proof.exists():
            if answer['status'] == 'UNKNOWN' and 'unchecked_solver_status' not in answer:
                answer['unfinished_proof_bytes'] = proof.stat().st_size
                proof.unlink()
            else:
                answer['proof'] = digest(proof)
        return answer

    unsigned = Literal(primary, False)
    stages['unsigned'] = arm(unsigned, guess, search_end - 20 - process_time() - child_cpu(), 'unsigned')
    seal()
    if stages['unsigned']['status'] != 'UNSAT':
        full = Literal(primary, True)
        warm = stages['unsigned'].get('witness')
        completed = None if warm is None else complete_fixed(primary, warm)
        if completed is not None:
            stages['full'] = arm(full, completed, 0, 'full')
        else:
            # This exact quotient is the registered follow-up when the unsigned attempt caps.
            quotient_deadline = min(process_time() + 20, search_end - child_cpu())
            answer = solve_projected(primary, quotient_deadline)
            if answer['status'] == 'SAT':
                alt = independent()
                witness = answer['witness']
                assert full.accept_witness(witness) and Literal(alt, True).accept_witness(witness)
                answer['independent_replay'] = check_witness(alt.words, alt.rows, 83, witness, True)
            elif answer['status'] == 'UNSAT':
                try:
                    answer['independent_replay'] = verify_projected(independent(), answer['certificate'],
                                                                  replay_end - child_cpu())
                except (AssertionError, KeyError, TimeoutError) as error:
                    answer.update(status='UNKNOWN', unchecked_solver_status='UNSAT', reason=str(error)[:250])
            answer['method'] = 'projected Boolean proof with field reasons'
            stages['full_quotient'] = answer
            print('full quotient', answer['status'], answer['stats'], stamp(now), flush=True)
            if answer['status'] == 'UNKNOWN' and warm is not None:
                seconds = search_end - child_cpu() - process_time()
                stages['full'] = arm(full, None, seconds, 'full', full.phases(warm))
        seal()
    assert stamp(now)['cpu_seconds'] < 2400
    print('target complete', {phase: result['status'] for phase, result in stages.items()}, stamp(now), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('incidence', 'f3', 'f5', 'sparse', 'target'))
    stage = parser.parse_args().stage
    if stage == 'incidence':
        skeleton()
    elif stage == 'sparse':
        sparse()
    elif stage == 'target':
        target()
    else:
        tiny(int(stage[-1]))


if __name__ == '__main__':
    main()
