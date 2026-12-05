"""Fresh full-menu replication with affine and fit-invisible matched packets."""

import argparse
from collections import Counter, defaultdict
import json
from subprocess import PIPE, Popen
import sys

from w335 import BULK, FIT, P, RESULTS, ROOT, charts, coordinates, pin, read_edits, read_json, write_json
from common import relabel
from screen import make_table
from w317_replay import literal
import audit335
import follow335
import plant335
from scripts.work.W317.fixture import trade_table

FOLDER = BULK / 'replicate'
SEED = 20261225335
ARM_CONFIG = {'full_worlds': (False, False), 'full_shifts': (False, True)}
BASE_GROUP = plant335.make_group
BASE_TRUTH = audit335.truth_value
STRATA = ('strict', 'visible', 'affine', 'invisible')


def groups(rng, changes):
    listed = [list(BASE_GROUP(rng, i, changes)) for i in range(24)]
    output = []
    for group in listed:
        legal, _, visible = group
        legal[1]['stratum'] = 'strict'
        visible[1]['stratum'] = 'visible'
        public, details = legal
        shared = {key: details[key] for key in ('group', 'axes', 'swap', 'true_repair', 'site', 'reporting_shift')}
        axes, chart = shared['axes'], shared['swap']
        parent = make_table('linear_sum', axes, None, P)
        (a, b), (c, d), _ = axes
        observed = {((a*x+b) % P, (c*y+d) % P) for x, y in FIT}
        touched = {((u-r) % P, (v-s) % P) for u, v in observed for r, s in changes}
        invisible = [shift for shift in coordinates() if shift not in touched]
        shift = rng.choice(invisible)
        alternative = trade_table(axes, changes, shift)
        assert all(alternative[x][y] == parent[x][y] for x, y in FIT)
        assert sum(u != v for first, second in zip(alternative, parent) for u, v in zip(first, second)) == 40
        assert all(len(set(line)) == P for axis in (alternative, zip(*alternative)) for line in axis)
        affine_public = {'cells': public['cells'], 'labels': relabel([parent[x][y] for x, y in FIT], chart)}
        affine = {**shared, 'arm': 'affine', 'stratum': 'affine', 'law': 'affine_parent',
                  'table': parent, 'raw_held': None}
        invisible_trade = {**shared, 'arm': 'invisible', 'stratum': 'invisible', 'law': 'trade',
                           'table': alternative, 'raw_held': None, 'shift': shift, 'contact': (),
                           'eligible_shifts': len(invisible)}
        output.append([legal, visible, (dict(affine_public), affine), (dict(affine_public), invisible_trade)])
    return output


def generate():
    trials = []

    def fill(rng, i, edits):
        if not trials:
            trials.extend(groups(rng, edits))
        return trials[i]

    plant335.make_group = fill
    follow335.generate()
    write_json(FOLDER / 'replication_settings.json', {'sources': [pin(ROOT / 'scripts/work/W335/replicate335.py')],
                                                       'seed': SEED, 'arms': list(ARM_CONFIG), 'strata': STRATA})


def canonical_truth(answer, edits, x, y):
    if answer['law'] == 'affine_parent':
        (a, b), (c, d), (e, f) = answer['axes']
        return (e*(a*x+b+c*y+d)+f) % P
    return BASE_TRUTH(answer, edits, x, y)


def solve():
    commitment = read_json(FOLDER / 'commitment.json')
    public = read_json(FOLDER / 'input.json', commitment['input_sha256'])
    with Popen([sys.executable, '-B', __file__, 'serve'], stdin=PIPE, stdout=PIPE, text=True) as server:
        def request(ticket, arm, point):
            server.stdin.write(json.dumps([ticket, arm, point])+'\n')
            server.stdin.flush()
            return int(server.stdout.readline())

        records = follow335.run(public, request)
        server.stdin.close()
        assert server.wait() == 0
    output = {'input_sha256': commitment['input_sha256'], 'answer_sha256': commitment['answers_sha256'],
              'records': records}
    digest = write_json(FOLDER / 'sealed.json', output)
    write_json(FOLDER / 'sealed_commitment.json', {'sha256': digest})
    print(f'Replication sealed {len(records)} packets at {digest}')


def measure(ticket, answer, frame, verified, edits):
    normalized, exact = audit335.verify_truth(ticket, answer, edits)
    result = {'id': ticket['id'], 'stratum': answer['stratum'], 'group': answer['group'],
              'fit_cpu_seconds': frame.get('fit_cpu_seconds'), 'verification': verified}
    if frame.get('capped') or verified.get('capped'):
        return {**result, 'capped': 'fit'}
    source_chart = charts(P).index(tuple(answer['swap']))
    parent = None
    if answer['law'] != 'trade':
        for i, (form, groups_) in enumerate(frame['fit_cubics']):
            if all(literal(form, x, y) == normalized[x][y] for x, y in coordinates()):
                assert source_chart in next((indices for repair, indices in groups_ if repair == answer['true_repair']), ())
                parent = i
                break
    for arm in ARM_CONFIG:
        seal = frame[arm]
        if seal.get('capped') or verified[arm].get('capped'):
            result[arm] = {'capped': True, 'cpu_seconds': seal.get('cpu_seconds')}
            continue
        answers = seal['dialogue']
        assert all(exact(*divmod(row['probe'], P)) == row['answer'] for row in answers)
        terminal = answers[-1]['state']
        domains = terminal['domains']
        if answer['law'] == 'trade':
            assert terminal['trades']['worlds'] > 0
        first_empty = (0 if not seal['initial']['cubics']['worlds'] else next(
            (i for i, step in enumerate(answers, 1) if not step['state']['cubics']['worlds']), None))
        result[arm] = {'true_legal': parent is not None and source_chart in seal['charts'][parent],
                       'accepts': bool(terminal['cubics']['worlds']), 'first_no_cubic': first_empty,
                       'correct': sum(domain == [z] for domain, z in zip(domains, answer['reserve'])),
                       'wrong': sum(len(domain) == 1 and domain != [z] for domain, z in zip(domains, answer['reserve'])),
                       'domains': domains, 'cpu_seconds': seal['cpu_seconds'],
                       'probes': [[row['probe'], row['answer']] for row in answers]}
    return result


def check_pair(anchor, trade):
    output = {}
    for arm in ARM_CONFIG:
        if any(record.get('capped') or record[arm].get('capped') for record in (anchor, trade)):
            output[arm] = {'capped': True}
            continue
        a, t = anchor[arm], trade[arm]
        for i, ((where, expected), (at, actual)) in enumerate(zip(a['probes'], t['probes']), 1):
            assert where == at
            if expected != actual:
                output[arm] = {'first_different_reply': i, 'coordinate': divmod(at, P),
                               'parent_reply': expected, 'trade_reply': actual}
                break
        else:
            assert t['accepts'] == a['accepts']
            output[arm] = {'first_different_reply': None}
    return output


def summarize(rows, arm):
    groups_ = defaultdict(list)
    for row in rows:
        groups_[row['stratum']].append(row)
    output = {}
    for name_, group in groups_.items():
        valid = [item[arm] for item in group if not item.get('capped') and not item[arm].get('capped')]
        output[name_] = {'count': len(group), 'completed': len(valid), 'capped': len(group)-len(valid),
                         'accepted': sum(row['accepts'] for row in valid),
                         'true_legal': sum(row['true_legal'] for row in valid),
                         'eight_correct': sum(row['correct'] >= 8 for row in valid),
                         'correct': sum(row['correct'] for row in valid), 'wrong': sum(row['wrong'] for row in valid),
                         'first_rejection': dict(Counter(str(row['first_no_cubic']) for row in valid))}
    return output


def reveal():
    committed = read_json(FOLDER / 'commitment.json')
    sealed_hash = read_json(FOLDER / 'sealed_commitment.json')['sha256']
    verified_hash = read_json(FOLDER / 'audit_commitment.json')['sha256']
    sealed = read_json(FOLDER / 'sealed.json', sealed_hash)
    verified = read_json(FOLDER / 'audit.json', verified_hash)
    assert sealed['input_sha256'] == committed['input_sha256']
    assert sealed['answer_sha256'] == committed['answers_sha256']
    assert verified['sealed_sha256'] == sealed_hash
    public = read_json(FOLDER / 'input.json', committed['input_sha256'])
    truth = read_json(FOLDER / 'answers.json', committed['answers_sha256'])
    assert len(public['packets']) == len(truth) == 96
    edits = read_edits()
    audit335.truth_value = canonical_truth
    rows = [measure(packet, truth[packet['id']], sealed['records'][packet['id']], verified['records'][packet['id']], edits)
            for packet in public['packets']]
    look = {item['id']: item for item in public['packets']}
    paths = {}
    for group in range(1, 25):
        cases = {row['stratum']: row for row in rows if row['group'] == group}
        assert set(cases) == set(STRATA)
        p, q = (look[cases[key]['id']] for key in ('affine', 'invisible'))
        assert all(p[label] == q[label] for label in ('axes', 'cells', 'labels'))
        settings = [truth[cases[k]['id']] for k in STRATA]
        assert all(len({json.dumps(t[field]) for t in settings}) == 1 for field in ('axes', 'swap', 'site', 'reporting_shift'))
        paths[group] = check_pair(cases['affine'], cases['invisible'])
    summary = {arm: summarize(rows, arm) for arm in ARM_CONFIG}
    for arm in ARM_CONFIG:
        summary[arm]['invisible_first_hit'] = dict(Counter(str(row[arm].get('first_different_reply'))
                                                         for row in paths.values() if not row[arm].get('capped')))
    new = summary['full_shifts']
    passed = (new['strict']['true_legal'] == new['affine']['true_legal'] == 24
              and new['strict']['eight_correct'] >= 18 and new['visible']['accepted']+new['visible']['capped'] <= 2
              and sum(new[key]['wrong'] for key in ('strict', 'visible', 'affine')) == 0)
    result = {'qualified': passed, 'summary': summary, 'packets': rows, 'paired_paths': paths,
              'commitment': committed, 'sealed_sha256': sealed_hash, 'audit_sha256': verified_hash,
              'replication_settings': read_json(FOLDER / 'replication_settings.json')}
    write_json(RESULTS / 'replication.json', result)
    print(json.dumps({'qualified': passed, 'summary': summary}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('generate', 'serve', 'solve', 'replay', 'reveal'))
    args = parser.parse_args()
    follow335.ROOT_BULK = FOLDER
    follow335.SEED = SEED
    follow335.ARMS = ARM_CONFIG
    follow335.set_plant_context()
    funcs = {'generate': generate, 'serve': plant335.serve, 'solve': solve,
             'replay': follow335.replay, 'reveal': reveal}
    funcs[args.stage]()
