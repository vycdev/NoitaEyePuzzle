"""Shared immutable recipes/schema only. No physical encoder or observer."""
import copy
import itertools
import json

TINY = ((4, 1, 1, 2, 2), (5, 1, 2, 2, 3),
        (6, 2, 2, 3, 3), (7, 2, 3, 3, 4))

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True)

def config(cell, reset=(0, 0)):
    n, a, b, m, q = cell
    return {'N': n, 'A': [a, b], 'M': [m, q],
            'C': [list(range(m)), list(range(m, m + q))],
            'reset': list(reset), 'pred': reset[0]}

def indexed(word):
    k = [0, 0]
    ans = []
    for v, a in word:
        ans.append([v, a, k[v]])
        k[v] += 1
    return ans

def trace(ident, cfg, word):
    return {'id': ident, 'kind': 'trace', 'cfg': cfg, 'word': indexed(word)}

def copy_specs():
    out = []
    for ci, cell in enumerate(TINY):
        n, a, b, m, q = cell
        blocks = [[], [(0, 0)], [(1, 0)], [(0, 0), (0, a - 1)],
                  [(1, 0), (1, b - 1)],
                  [(0, 0), (1, 0), (0, a - 1), (1, b - 1)]]
        for ri, (r, s) in enumerate((((0, 0), (1, q - 1)),
                                    ((m - 1, 1), (m - 1, 1)))):
            for bi, block in enumerate(blocks):
                out.append({'id': f'copy-{ci}-{ri}-{bi}', 'kind': 'copy',
                            'word': indexed(block), 'cfg': config(cell, r),
                            'other': config(cell, s)})
    return out

def full_specs():
    out = []
    for ci, cell in enumerate(TINY):
        letters = [(0, a) for a in range(cell[1])]
        letters += [(1, a) for a in range(cell[2])]
        for length in range(5):
            for wi, word in enumerate(itertools.product(letters, repeat=length)):
                out.append(trace(f'tiny-{ci}-{length}-{wi}', config(cell), word))
    for a in (27, 30):
        cfg = config((83, a, a, 41, 42))
        period = [v for unused in range(41) for v in (0, 1)] + [1]
        counts = [0, 0]
        longword = []
        for v in period:
            longword.append((v, counts[v] % a))
            counts[v] += 1
        recipes = [[], [(0, 0)], [(0, 0), (1, 0), (0, a - 1), (1, a - 1)], longword]
        for ri, word in enumerate(recipes):
            out.append(trace(f'native-{a}-{ri}', copy.deepcopy(cfg), word))
    return out + copy_specs()

def mini_specs(overlap=False):
    cfg = config(TINY[0])
    words = [[], [(0, 0)], [(1, 0)], [(0, 0), (0, 0)],
             [(0, 0), (1, 0)], [(1, 0), (0, 0)], [(1, 0), (1, 0)],
             [(0, 0), (1, 0), (0, 0), (1, 0)]]
    rows = [trace(f'mini-{i}', copy.deepcopy(cfg), w) for i, w in enumerate(words)]
    copies = copy_specs()
    rows += [copies[0], copies[5]]
    if overlap:
        c = {'N': 2, 'A': [1, 1], 'M': [2, 2], 'C': [[0, 1], [0, 1]],
             'reset': [0, 0], 'pred': 0}
        rows.append(trace('overlapping-toggle-witness', c, [(0, 0), (1, 0)]))
    return rows

def specs(domain, relabel=False):
    rows = full_specs() if domain == 'full' else mini_specs(domain == 'overlap')
    if relabel:
        for row in rows:
            for key in ('cfg', 'other'):
                if key in row:
                    cfg = row[key]
                    cfg['C'] = [[cfg['N'] - 1 - x for x in c] for c in cfg['C']]
                    cfg['pred'] = cfg['N'] - 1 - cfg['pred']
    return rows

def access(cfg, word):
    return {'schedule': [x[0] for x in word], 'reset': cfg['reset'][:]}

def claims():
    return {'arbitrary_service_bound': None, 'period_event_gaps': [3, 2],
            'extra_decode_events': 0, 'supplied_schedule_is_free': False,
            'unknown_naming_is_free': False, 'full_occupancy_certified': False,
            'source_arrival_time_claim': False, 'cadence_credit': False,
            'eye_access': False, 'owner_gate_used': False}

def metadata(domain, relabel=False, complete=True):
    return {'format': 'independent-stream847-v1', 'domain': domain,
            'relabel': relabel, 'complete': complete,
            'expected_ids': [x['id'] for x in specs(domain, relabel)],
            'claims': claims()}

def bodies(row):
    return [('body', row['cfg'])] + ([('copy_body', row['other'])]
                                    if row['kind'] == 'copy' else [])

def summary(rows, complete):
    counts = {}
    for row in rows:
        for issue in row['issues']:
            counts[issue] = counts.get(issue, 0) + 1
    return {'rows': len(rows), 'issues': dict(sorted(counts.items())),
            'bad_rows': sum(bool(x['issues']) for x in rows),
            'decision': 'INCOMPLETE' if not complete else ('FAIL' if counts else 'PASS')}

class Meter:
    def __init__(self):
        self.v = dict(observations=0, events=0, transitions=0, prefix_incidences=0,
                      pairs=0, graphs=0, labels=0, parser_rows=0, parser_bytes=0,
                      serialized_bytes=0)

    def add(self, **kwargs):
        for k, v in kwargs.items():
            self.v[k] += v

    def body(self, length):
        #80 conservative label-coordinate visits/event, charged once per body,
        #in addition to explicitly charged prefix reads and equality pairs.
        self.add(observations=1, events=length, labels=80 * length)

    def visit(self):
        self.add(observations=1)

    def limits(self):
        return (self.v['observations'] <= 5000 and self.v['labels'] <= 600000
                and self.v['transitions'] <= 100000
                and self.v['prefix_incidences'] <= 150000
                and self.v['pairs'] <= 12000 and self.v['graphs'] == 0
                and self.v['parser_bytes'] <= 16 * 1024 * 1024)
