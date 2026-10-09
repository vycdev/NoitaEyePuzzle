"""Prepare separated fresh fixtures and evaluate only sealed worker outputs."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import secrets
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
LENGTHS = [115, 115] + [114]*6


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    with Path(path).open('x', encoding='utf-8') as handle:
        json.dump(value, handle, sort_keys=True, indent=2)
        handle.write('\n')


def fixture(seed):
    rng = random.Random(seed)
    x = list(range(83))
    rng.shuffle(x)
    scale = pow((x[1]-x[0]) % 83, -1, 83)
    shift = x[0]
    x = [((v-shift)*scale) % 83 for v in x]
    q = sorted(rng.sample(range(1, 83), 27))
    at = {coord: label for label, coord in enumerate(x)}

    def body(length):
        pos = rng.randrange(83)
        out, plain = [at[pos]], []
        for _ in range(length-1):
            action = rng.choice(q)
            plain.append(action)
            pos = (pos+action) % 83
            out.append(at[pos])
        return out, plain

    rows = [body(n) for n in LENGTHS]
    withheld, held_plain = body(114)
    return {'seed': seed, 'key': x, 'Q': q,
            'bodies': [r[0] for r in rows], 'plaintext_steps': [r[1] for r in rows],
            'withheld': withheld, 'withheld_steps': held_plain}


def prepare(base, frozen_path, seed_list):
    if ROOT == base or ROOT in base.parents:
        raise ValueError('Exchange must be outside the repository')
    frozen = json.loads(frozen_path.read_text())
    for name, sha in frozen['source_sha256'].items():
        if digest(ROOT / name) != sha:
            raise ValueError('Source differs from freeze: '+name)
    base.mkdir(parents=True, exist_ok=False)
    public, private = base/'solver', base/'evaluator'
    public.mkdir(); private.mkdir()
    shutil.copyfile(ROOT/'scripts/exact_wheel.py', public/'worker.py')
    seeds = seed_list if seed_list is not None else [secrets.randbits(64) for _ in range(4)]
    if len(seeds) != 4 or len(set(seeds)) != 4:
        raise ValueError('Four distinct fresh seeds required')
    answers, inputs = {}, {}
    for i, seed in enumerate(seeds):
        name = f'p{i}'
        truth = fixture(seed)
        answers[name] = truth
        packet = {'schema': 'synthetic-exact-wheel-v1', 'case': name,
                  'm': 83, 'k': 27, 'bodies': truth['bodies']}
        path = public/(name+'.json')
        save(path, packet)
        inputs[path.name] = digest(path)
    save(private/'truth.json', answers)
    receipt = {'status': 'PREPARED', 'freeze_sha256': digest(frozen_path),
               'worker_sha256': digest(public/'worker.py'), 'inputs_sha256': inputs,
               'truth_sha256': digest(private/'truth.json'),
               'isolation': 'Separate minimal solver/evaluator folders; no OS permission barrier or technical blinding claim.'}
    save(base/'PREPARED.json', receipt)
    print(json.dumps({'status': 'PREPARED', 'exchange': str(base), 'inputs_sha256': inputs}))


def seal(base):
    receipt = json.loads((base/'PREPARED.json').read_text())
    if digest(base/'solver/worker.py') != receipt['worker_sha256']:
        raise ValueError('Worker changed after preparation')
    for name, sha in receipt['inputs_sha256'].items():
        if digest(base/'solver'/name) != sha:
            raise ValueError('Packet changed')
    outputs = {f'p{i}.result.json': digest(base/'solver'/f'p{i}.result.json') for i in range(4)}
    save(base/'SEALED.json', {'outputs_sha256': outputs})
    print(json.dumps({'status': 'SEALED', 'outputs_sha256': outputs}))


def run_workers(base, deps):
    prepared = json.loads((base/'PREPARED.json').read_text())
    public = base/'solver'
    if digest(public/'worker.py') != prepared['worker_sha256']:
        raise ValueError('Frozen worker changed')
    if any((public/f'p{i}.result.json').exists() for i in range(4)):
        raise ValueError('Existing outputs: do not restart the gate')
    for i in range(4):
        name = f'p{i}'
        packet = public/(name+'.json')
        if digest(packet) != prepared['inputs_sha256'][packet.name]:
            raise ValueError('Frozen packet changed')
        target = public/(name+'.result.json')
        print(name+' START', flush=True)
        try:
            process = subprocess.run([sys.executable, 'worker.py', 'solve', '--deps', str(deps.resolve()),
                                      '--input', packet.name, '--output', target.name], cwd=public,
                                     capture_output=True, text=True, timeout=120,
                                     creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            (public/(name+'.log')).write_text(process.stdout+process.stderr, encoding='utf-8')
            if process.returncode:
                raise RuntimeError('Worker exit '+str(process.returncode))
        except (subprocess.TimeoutExpired, RuntimeError) as error:
            if target.exists():
                raise RuntimeError('Failed worker left output; preserve for audit') from error
            save(target, {'case': name, 'status': 'PROCESS_CAP_OR_ERROR', 'key': None,
                          'uniqueness_status': 'NOT_RUN', 'unique': False,
                          'input_sha256': digest(packet), 'error_type': type(error).__name__})
        selected = json.loads(target.read_text())
        print(name+' '+selected['status']+' '+selected['uniqueness_status'], flush=True)


def evaluate(base, output):
    # All outputs must exist and match the seal before any answer is loaded.
    seal_data = json.loads((base/'SEALED.json').read_text())
    for name, sha in seal_data['outputs_sha256'].items():
        if digest(base/'solver'/name) != sha:
            raise ValueError('Selected output changed')
    if len(seal_data['outputs_sha256']) != 4:
        raise ValueError('Incomplete seal')
    prepared = json.loads((base/'PREPARED.json').read_text())
    if digest(base/'evaluator/truth.json') != prepared['truth_sha256']:
        raise ValueError('Truth changed')
    truth = json.loads((base/'evaluator/truth.json').read_text())
    rows = []
    for i in range(4):
        name = f'p{i}'
        actual = truth[name]
        result = json.loads((base/'solver'/f'{name}.result.json').read_text())
        if result['input_sha256'] != prepared['inputs_sha256'][name+'.json']:
            raise ValueError('Wrong packet in solver result')
        key = result['key']
        exact_key = key == actual['key']
        plain_exact = False
        correct_units = 0
        held_correct = 0
        if key is not None:
            recovered = [[(key[v]-key[u]) % 83 for u, v in zip(body, body[1:])]
                         for body in actual['bodies']]
            correct_units = sum(a == b for p, q in zip(recovered, actual['plaintext_steps']) for a, b in zip(p, q))
            plain_exact = recovered == actual['plaintext_steps']
            at = {v: u for u, v in enumerate(key)}
            pos = key[actual['withheld'][0]]
            predicted = []
            for action in actual['withheld_steps']:
                pos = (pos+action) % 83
                predicted.append(at[pos])
            held_correct = sum(a == b for a, b in zip(predicted, actual['withheld'][1:]))
        passed = (result['status'] in ('FEASIBLE', 'OPTIMAL')
                  and result['uniqueness_status'] == 'INFEASIBLE'
                  and result['unique'] is True and exact_key
                  and plain_exact and held_correct == 113)
        rows.append({'case': name, 'solver_status': result['status'],
                     'uniqueness_status': result['uniqueness_status'],
                     'normalized_key_exact': exact_key, 'passed': passed,
                     'numeric_plaintext_exact': plain_exact,
                     'correct_numeric_units': correct_units, 'numeric_units': 906,
                     'withheld_output_correct': held_correct, 'withheld_outputs': 113,
                     'all_labels_observed': len(set(sum(actual['bodies'], []))) == 83,
                     'all_steps_observed': set(sum(actual['plaintext_steps'], [])) == set(actual['Q'])})
    passes = sum(r['passed'] for r in rows)
    save(output, {'status': 'PASS_RECOVERY_GATE' if passes >= 3 else 'FAIL_RECOVERY_GATE',
                  'exact_unique_recoveries': passes, 'cases': rows,
                  'reproduction_seeds': [truth[f'p{i}']['seed'] for i in range(4)],
                  'inputs_sha256': prepared['inputs_sha256'],
                  'outputs_sha256': seal_data['outputs_sha256'],
                  'truth_sha256': prepared['truth_sha256'],
                  'decision': 'Proceed to independent matched-null gate only' if passes >= 3 else 'Stop this solver version; no actual-data run or tuning on these plants.',
                  'scope': 'Synthetic numeric-step recovery, not letters or Eye plaintext. No Eye input read.'})
    print(json.dumps({'status': 'PASS_RECOVERY_GATE' if passes >= 3 else 'FAIL_RECOVERY_GATE', 'exact_unique_recoveries': passes}))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['prepare', 'run', 'seal', 'evaluate'])
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--freeze', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--seeds', type=int, nargs=4)
    parser.add_argument('--deps', type=Path)
    args = parser.parse_args()
    base = args.base.resolve()
    if args.mode == 'prepare':
        prepare(base, args.freeze, args.seeds)
    elif args.mode == 'run':
        run_workers(base, args.deps)
    elif args.mode == 'seal':
        seal(base)
    else:
        evaluate(base, args.output)


if __name__ == '__main__':
    main()
