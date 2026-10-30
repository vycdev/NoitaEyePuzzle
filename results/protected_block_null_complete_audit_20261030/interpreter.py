"""Step444 path interpreter adapted from step428; attribution in ATTRIBUTION.json."""
import hashlib
import json
from collections import Counter

OPEN = [24, 24, 24, 5, 9, 5, 20, 20, 20]
METHOD = ('synthetic detected blocks, frozen common-label block permutation + histogram-conditioned '
          'residual shuffle;2048 feasible transposition proposals, not a mixing-certified stationary sample')


class TraceError(ValueError):
    pass


class CapError(ValueError):
    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


class RNG:
    def __init__(self, trial, identity):
        tags = json.dumps([370000000, 'block-null', trial, identity], separators=(',', ':'), ensure_ascii=False)
        self.s = int.from_bytes(hashlib.sha256(tags.encode()).digest()[:4], 'little')

    def below(self, n):
        mask = (1 << 32) - 1
        self.s = (self.s + 0x6D2B79F5) & mask
        t = ((self.s ^ (self.s >> 15)) * (1 | self.s)) & mask
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & mask)) & mask) ^ t
        word = (t ^ (t >> 14)) & mask
        return (word * n) // (1 << 32)


class Reader:
    def __init__(self, packet, trace):
        self.trace, self.at = trace, 0
        self.rng = RNG(packet['trial'], packet['id'])

    def below(self, n):
        if self.at == len(self.trace):
            raise TraceError('omitted RNG call')
        nn, value = self.trace[self.at]
        self.at += 1
        if nn != n or value != self.rng.below(n):
            raise TraceError('RNG bound/value/order mismatch at ' + str(self.at))
        return value

    def finish(self):
        if self.at != len(self.trace):
            raise TraceError('unconsumed/repeated RNG calls')


def masks(packet, openings):
    fixed = [[t <= openings[i] for t in range(len(s))] for i, s in enumerate(packet['S'])]
    block = [[False] * len(s) for s in packet['S']]
    for h in packet['H']:
        for i, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
            assert 0 <= start <= start + h['length'] <= len(block[i])
            for t in range(start, start + h['length']):
                block[i][t] = True
    must = {v for i, s in enumerate(packet['S']) for t, v in enumerate(s) if fixed[i][t] and block[i][t]}
    return fixed, block, must


def bases(packet, P, openings=OPEN):
    fixed, block, must = masks(packet, openings)
    rows = []
    for i, s in enumerate(packet['S']):
        remain = Counter(s)
        row = []
        for t, v in enumerate(s):
            a = v if fixed[i][t] else P[v] if block[i][t] else None
            row.append(a)
            if a is not None:
                remain[a] -= 1
        if any(n < 0 for n in remain.values()):
            return None
        if any(a is not None and a == row[t-1] for t, a in enumerate(row) if t):
            return None
        rows.append(row)
    return rows


def independent_partial(packet, P, openings):
    """Separate position-map validator, not the replay's array-building predicate."""
    for i, s in enumerate(packet['S']):
        known = {t: s[t] for t in range(min(len(s), openings[i]+1))}
        cover = set()
        for h in packet['H']:
            for body, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
                if body == i:
                    cover.update(range(start, start+h['length']))
        for t in cover:
            if t not in known:
                known[t] = P[s[t]]
        counts = Counter(known.values())
        hist = Counter(s)
        if any(n > hist[a] for a, n in counts.items()):
            return False
        if any(t+1 in known and v == known[t+1] for t, v in known.items()):
            return False
    return True


def replay(packet, trace, config=None, audit_proposals=True):
    c = config or {'N': 83, 'OPEN': OPEN, 'steps': 2048, 'cap': 100000}
    N, op = c['N'], c['OPEN']
    r = Reader(packet, trace)
    fixed, block, must = masks(packet, op)
    P = c.get('initialP', list(range(N))).copy()
    assert sorted(P) == list(range(N)) and all(P[v] == v for v in must)
    accepted = 0
    categories = Counter()
    decisions = hashlib.sha256()
    for _ in range(c['steps']):
        a, b = r.below(N), r.below(N)
        ok = False
        if a != b and a not in must and b not in must:
            C = P.copy()
            C[a], C[b] = C[b], C[a]
            B = bases(packet, C, op)
            if audit_proposals:
                assert (B is not None) == independent_partial(packet, C, op)
            if B is not None:
                P = C
                accepted += 1
                ok = True
            categories['accepted' if ok else 'infeasible'] += 1
        else:
            categories['self' if a == b else 'must_touching'] += 1
        decisions.update(bytes([int(ok)]))
    T = bases(packet, P, op)
    assert T is not None
    attempts, free_count = [], 0
    for i, row in enumerate(T):
        remain = Counter(packet['S'][i])
        free = []
        for t, v in enumerate(row):
            if v is None:
                free.append(t)
            else:
                remain[v] -= 1
        pool = [a for a in range(N) for _ in range(remain[a])]
        free_count += len(free)
        for attempt in range(1, c['cap']+1):
            values = pool.copy()
            for j in range(len(values)-1, 0, -1):
                k = r.below(j+1)
                values[j], values[k] = values[k], values[j]
            out = row.copy()
            for t, v in zip(free, values):
                out[t] = v
            if all(a != b for a, b in zip(out, out[1:])):
                T[i] = out
                attempts.append(attempt)
                break
        else:
            r.finish()
            raise CapError('block-null rejection cap', {'calls': r.at, 'cap_body': i,
                           'attempts_before_cap': attempts, 'cap_attempts': c['cap'],
                           'unvisited_bodies': len(T)-i-1, 'accepted': accepted, 'P': P,
                           'proposals': c['steps'], 'proposal_categories': dict(categories),
                           'proposal_decisions_sha256': decisions.hexdigest()})
    r.finish()
    method = METHOD if config is None else METHOD.replace('2048', str(c['steps']))
    receipt = {'method': method, 'P': P, 'accepted': accepted, 'proposals': c['steps'],
               'free_positions': free_count, 'attempts': attempts, 'protected_blocks': len(packet['H']),
               'changed': sum(a != b for s, t in zip(packet['S'], T) for a, b in zip(s, t))}
    return {'S': T, 'null_receipt': receipt}, {'calls': r.at, 'proposal_calls': 2*c['steps'],
             'residual_calls': r.at-2*c['steps'], 'proposal_categories': dict(categories),
             'proposal_decisions_sha256': decisions.hexdigest()}


def validate(packet, output, config=None):
    """Independent invariant validator: works only from source, final output and P."""
    c = config or {'N': 83, 'OPEN': OPEN}
    S, T, P = packet['S'], output['S'], output['null_receipt']['P']
    assert sorted(P) == list(range(c['N'])), 'permutation'
    assert len(T) == len(S), 'body count'
    for i, (s, t) in enumerate(zip(S, T)):
        assert len(s) == len(t), 'length'
        assert all(isinstance(a, int) and 0 <= a < c['N'] for a in t), 'alphabet'
        assert Counter(s) == Counter(t), 'histogram'
        assert all(a != b for a, b in zip(t, t[1:])), 'adjacency'
        for pos in range(min(len(s), c['OPEN'][i]+1)):
            assert s[pos] == t[pos], 'opening'
    for h in packet['H']:
        for i, start in ((h['i'], h['start']), (h['j'], h['other_start'])):
            for pos in range(start, start+h['length']):
                assert T[i][pos] == P[S[i][pos]], 'block'
                if pos <= c['OPEN'][i]:
                    assert P[S[i][pos]] == S[i][pos], 'fixed label'
    return True
