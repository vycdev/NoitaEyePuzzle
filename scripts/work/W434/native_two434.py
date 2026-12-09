"""Use the existing W378 finite-domain engine for two-chart completions."""

import argparse
from collections import defaultdict
from importlib.util import module_from_spec, spec_from_file_location
from random import Random
import resource
import subprocess
from time import monotonic, process_time

from reflected434 import ROOT, Reflected, erase, independent_inventory, reconstruct
from run434 import PRIME, RESULTS, digest, gather_rows, load, registered, save
from two_charts434 import (SEED, Tagged, check_decks, paired_control, representatives,
                          unpacked)


SOURCE = ROOT / 'scripts/work/W378/complete.cpp'
GENERATED = ROOT / 'generated/work_W434'
BINARY = GENERATED / 'native_complete'
spec = spec_from_file_location('w378_completion', ROOT / 'scripts/work/W378/model.py')
helper = module_from_spec(spec)
spec.loader.exec_module(helper)


def total_cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def compile_engine():
    subprocess.run(['c++', '-O3', '-std=c++17', str(SOURCE), '-o', str(BINARY)],
                   cwd=ROOT, timeout=30, check=True)


class Projected:
    def __init__(self, forms, prime):
        self.forms = forms
        self.prime = prime
        self.active, self.deferred, _ = helper.peel(forms, prime)
        self.clauses = helper.constraint_forms(forms, self.active, prime)
        self.core, self.variables_to_restore = helper.peel_constraints(self.clauses, prime)
        self.variables = sorted({v for clause in self.core for v, _ in clause})
        self.normalized, _ = helper.normalization(self.core, self.variables)

    def complete(self, seed, local, exact):
        p = self.prime
        variables = self.variables
        idx = {v: i for i, v in enumerate(variables)}
        if self.core:
            data = [f'{p} {len(variables)} {len(self.core)} {len(self.normalized)}',
                    ' '.join('-1' for _ in variables),
                    ' '.join(str(idx[v]) for v in self.normalized.values())]
            data.extend(' '.join([str(len(row)), *(f'{idx[v]} {c}' for v, c in row)]) for row in self.core)
            output = subprocess.run([str(BINARY), str(local), str(exact), str(seed)],
                                    input='\n'.join(data) + '\n', text=True, cwd=ROOT,
                                    capture_output=True, timeout=local + exact + 15, check=True).stdout.splitlines()
            status, steps, nodes, best, seconds = output[0].split()
            stats = {'status': status, 'steps': int(steps), 'exact_nodes': int(nodes),
                     'best_violations': int(best), 'native_cpu_seconds': float(seconds)}
            if status != 'FEASIBLE':
                assert status in ('EXHAUSTED', 'UNKNOWN')
                return None, stats
            found = list(map(int, output[1].split()))
            assert len(found) == len(variables) and all(0 <= v < p for v in found)
        else:
            found = []
            stats = {'status': 'FEASIBLE', 'steps': 0, 'exact_nodes': 0,
                     'best_violations': 0, 'native_cpu_seconds': 0}
        parameters = dict(zip(variables, found))
        for variable, conditions in reversed(self.variables_to_restore):
            forbidden = set()
            for row in conditions:
                slope = dict(row)[variable]
                constant = sum(c * parameters.get(v, 0) for v, c in row if v != variable)
                forbidden.add(-constant * pow(slope, -1, p) % p)
            parameters[variable] = next(v for v in range(p) if v not in forbidden)
        assert all(helper.value(dict(row), parameters, p) for row in self.clauses)
        occupied = defaultdict(set)
        for card in self.active:
            position = helper.value(self.forms[card], parameters, p)
            assert position not in occupied[card[0]]
            occupied[card[0]].add(position)
        for card, variable in reversed(self.deferred):
            site = next(v for v in range(p) if v not in occupied[card[0]])
            form = self.forms[card]
            difference = site - helper.value(form, parameters, p)
            offset = difference * pow(form[variable], -1, p)
            parameters[variable] = (parameters.get(variable, 0) + offset) % p
            occupied[card[0]].add(site)
        coordinates = {card: helper.value(form, parameters, p) for card, form in self.forms.items()}
        assert len({(g, coordinates[g, c]) for g, c in coordinates}) == len(coordinates)
        return coordinates, stats


def qualify():
    started, wall = total_cpu(), monotonic()
    compile_engine()
    source, shape = reconstruct()
    masks, _ = registered(shape)
    rng = Random(SEED)
    cases = []
    replay_cpu = 0.0
    for i in range(8):
        groups, reset, _, moves, reflected, _ = paired_control(source.words, rng)
        rows = erase(gather_rows(source.words, reflected, moves, PRIME), masks['union'])
        base = Reflected(source.words, rows, PRIME)
        model = Tagged(base, groups)
        negatives = sum(1 << base.action_index[a] for a, (s, _) in moves.items() if s < 0)
        signature = sum((bin(base.raw_mask(tie) & negatives).count('1') % 2) << j
                        for j, tie in enumerate(base.basis))
        system = model.system(reset, signature)
        contradiction, forms = model.projected(system)
        assert contradiction is None
        projected = Projected(forms, PRIME)
        remaining = max(0, 89 - (total_cpu() - started))
        local, exact = min(3, remaining / 2), min(4, remaining / 2)
        values, stats = projected.complete((SEED + i) % (1 << 32), local, exact)
        output = {'groups': groups, 'reset': reset, 'signature': signature, 'stats': stats,
                  'core_inequalities': len(projected.core)}
        if values is not None:
            clock = process_time()
            output['replayed'] = check_decks(base, model.witness(system, values, reset, signature))
            replay_cpu += process_time() - clock
        cases.append(output)
        print('native two-chart control', i + 1, stats['status'], flush=True)
    save('native_controls', {'cases': cases, 'passed': sum('replayed' in row for row in cases) >= 6,
                             'source_sha256': digest(SOURCE), 'binary_sha256': digest(BINARY),
                             'replay_cpu_seconds': replay_cpu,
                             'search_cpu_seconds': total_cpu() - started - replay_cpu,
                             'wall_seconds': monotonic() - wall})


def target():
    started, wall = total_cpu(), monotonic()
    qualification = load(RESULTS / 'native_controls.json')
    earlier = load(RESULTS / 'two_audit.json')['arms']['union']
    if not qualification['passed'] or earlier['status'] != 'UNKNOWN':
        save('native_union', {'state': 'SKIPPED', 'earlier': earlier['status'],
                              'qualification_passed': qualification['passed']})
        return
    assert digest(SOURCE) == qualification['source_sha256'] and digest(BINARY) == qualification['binary_sha256']
    source, shape = reconstruct()
    masks, _ = registered(shape)
    mask = masks['union']
    rows = erase(source.rows, mask)
    base = Reflected(source.words, rows, PRIME)
    prior = unpacked(load(RESULTS / 'two_union.json')['outcome'])
    reps, _ = representatives(len(rows), tuple(prior['active']))
    covered = {(tuple(groups), orientation, sig) for (groups, orientation), sig, _ in prior['records']}
    checkable = {}
    ranking = []
    for (groups, reset_flags), (labels, reset) in sorted(reps.items()):
        model = Tagged(base, labels)
        for sig in range(base.signatures):
            key = groups, reset_flags, sig
            if key in covered:
                continue
            field = model.system(reset, sig)
            reason, forms = model.projected(field)
            if reason:
                continue
            projected = Projected(forms, PRIME)
            ranking.append((len(projected.core), key))
            checkable[key] = model, field, projected, reset
    assert len(ranking) == prior['completion']['collision_free_representatives']
    print('native two-chart completion faces', len(ranking), flush=True)
    records, witness, used = [], None, []
    deadline = started + 595
    indexed = sorted(ranking)
    for pass_number in (0, 1):
        visits = range(len(indexed)) if pass_number == 0 else [
            i for _, i in sorted(used)[:8]]
        for i in visits:
            remaining = deadline - total_cpu()
            if remaining <= 1:
                break
            _, key = indexed[i]
            model, system, projected, reset = checkable[key]
            cap = min(.35 if pass_number == 0 else 10, remaining / 2)
            values, numbers = projected.complete((SEED + i) % (1 << 32), cap, cap)
            item = {'representative': key, 'pass': pass_number, 'core': len(projected.core), **numbers}
            records.append(item)
            if values is not None:
                witness = model.witness(system, values, reset, key[-1])
                break
            if pass_number == 0:
                used.append((numbers['best_violations'], i))
            if len(records) % 40 == 0:
                print('native two-chart attempts', len(records), 'CPU', round(total_cpu() - started, 2), flush=True)
        if witness is not None:
            break
    replay = None
    search_cpu = total_cpu() - started
    if witness is not None:
        other, independent_shape, _ = independent_inventory()
        independent_masks, _ = registered(independent_shape)
        assert tuple(other.words) == tuple(source.words) and independent_masks['union'] == mask
        independent = Reflected(other.words, erase(other.rows, mask), PRIME)
        replay = check_decks(independent, witness)
    save('native_union', {'records': records, 'search_cpu_seconds': search_cpu,
                          'replay_cpu_seconds': total_cpu() - started - search_cpu,
                          'wall_seconds': monotonic() - wall, 'witness': witness, 'replay': replay,
                          'state': 'SAT' if replay else 'UNKNOWN'})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('controls', 'target'))
    stage = parser.parse_args().stage
    qualify() if stage == 'controls' else target()
