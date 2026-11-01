"""Independent synthetic contracts. No historical executable or data import."""
import argparse
import copy
import faulthandler
import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import signal
import sys
import time

D = Path(__file__).resolve().parent
G = D / 'generated'
os.environ['TMPDIR'] = str(G/'tmp')
os.environ['XDG_CACHE_HOME'] = str(G/'cache')
FIELDS = ('key', 'wire', 'decoded', 'replay', 'image', 'second', 'second_wire', 'end')
CELLS = ((7, 3), (83, 27), (83, 30))


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'))


class Meter:
    def __init__(self):
        self.v = dict(constructions=0, labels=0, transitions=0, pairs=0,
                      incidences=0, graphs=0, records=0, checks=0, bytes=0)

    def add(self, k, n=1):
        self.v[k] += n

    def construct(self, n, N):
        self.add('constructions')
        # Includes a whole naming table and eight full coordinate traversals,
        # plus fixed framing. Candidate equations are additionally charged.
        self.add('labels', N + 8*n + 16)

    def step(self, n=1):
        self.add('transitions', n)

    def write(self, path, data):
        raw = data.encode()
        path.write_bytes(raw)
        self.add('bytes', len(raw))


M = Meter()


def named(x, N, name):
    return x if name == 'identity' else N-1-x


def recipes(screen, small=None):
    out = []
    for N, A in (CELLS if small is None else ((7, 3),)):
        if small is not None:
            words = [tuple(x) for x in small]
        elif screen == 'S1':
            words = [w for n in range(3) for w in itertools.product(range(3), repeat=n)]
            words += [w+(2, 2, 2, 2) for w in itertools.product(range(2), repeat=3)]
            if A > 3:
                words.append((A-1,))
        elif A == 3:
            words = [w for n in range(4) for w in itertools.product(range(3), repeat=n)]
        else:
            words = [(), (0,), (1,), (2,), (A-1,), (1, 0, 0), (1, 0, 1),
                     (1, 1, 0), (1, 1, 1)]
        for name in ('identity', 'reversal'):
            for law in (('FULL', 'B1') if screen == 'S1' else ('GOOD', 'BAD')):
                for w in words:
                    M.construct(len(w), N)  # Recipe/source expansion is paid too.
                    out.append([screen, N, A, name, law, list(w)])
    assert len({canonical(k) for k in out}) == len(out)
    if small is None:
        assert len(out) == (260 if screen == 'S1' else 232)
    return out


def c_recipes(screen, small):
    """Independent radix expansion, rather than producer itertools traversal."""
    keys = []
    for N, A in (CELLS if small is None else ((7, 3),)):
        if small is not None:
            words = [list(w) for w in small]
        else:
            words = []
            maxlen = 2 if screen == 'S1' else 3
            if screen == 'S1' or A == 3:
                for length in range(maxlen+1):
                    for rank in range(3**length):
                        w, v = [0]*length, rank
                        for i in range(length-1, -1, -1):
                            w[i], v = v % 3, v//3
                        words.append(w)
            if screen == 'S1':
                for rank in range(8):
                    words.append([(rank >> 2) & 1, (rank >> 1) & 1, rank & 1, 2, 2, 2, 2])
                if A != 3:
                    words.append([A-1])
            elif A != 3:
                words = [[], [0], [1], [2], [A-1]]
                words += [[1, i//2, i % 2] for i in range(4)]
        for name in ('identity', 'reversal'):
            for law in (('FULL', 'B1') if screen == 'S1' else ('GOOD', 'BAD')):
                for source in words:
                    M.construct(len(source), N)
                    keys.append([screen, N, A, name, law, source.copy()])
    return keys


# Route A: immutable arena nodes. Pop-bottom deliberately reconstructs the
# actual remaining linked chain; it does not edit a reported annotation.
def a_forward(k, source, mutant='none'):
    screen, N, A, name, law, _ = k
    M.construct(len(source), N)
    if any(a is None or not 0 <= a < A for a in source):
        return [], [], ['INVALID_SOURCE']
    p, node, bit, state = 0, -1, None, 0
    arena, wire, image = [], [], []
    for a in source:
        M.step()
        if screen == 'S1':
            top = (arena[node][0] if node >= 0 else 0) if law == 'FULL' else (bit or 0)
            p = (p+1+a+A*top) % N
            if law == 'B1':
                if a < 2:
                    bit = a
                elif a == 2:
                    bit = None
            elif a < 2:
                arena.append((1-a if mutant == 'M1' else a, node))
                node = len(arena)-1
            elif a == 2 and node >= 0:
                if mutant == 'M2':
                    chain, q = [], node
                    while q >= 0:
                        M.step()
                        chain.append(arena[q][0])
                        q = arena[q][1]
                    node = -1
                    for b in reversed(chain[:-1]):
                        M.step()
                        arena.append((b, node))
                        node = len(arena)-1
                else:
                    node = arena[node][1]
        else:
            b = 1-a if state and a < 2 else a
            image.append(b)
            p = (p+1+b) % N
            effective = 'BAD' if mutant == 'M1' and law == 'GOOD' else law
            state = state ^ (a >= 2) if effective == 'GOOD' else int(a == 1)
        wire.append(named(p, N, name))
    if screen == 'S1':
        stack = []
        if law == 'B1':
            stack = [] if bit is None else [bit]
        else:
            while node >= 0:
                M.step()
                stack.append(arena[node][0])
                node = arena[node][1]
        end = [p, stack]
    else:
        end = [p, int(state)]
    return wire, image, end


# Route A inverse uses sentinel integer1; low bit is the newest pushed bit.
# It is not the linked forward algorithm.
def a_inverse(k, wire, mutant='none'):
    screen, N, A, name, law, _ = k
    M.construct(len(wire), N)
    z, p, state, out = 1, 0, 0, []
    for label in wire:
        M.step()
        q = named(label, N, name)
        d = (q-p) % N - 1
        if screen == 'S1':
            a = d - A*(z % 2 if z != 1 else 0)
        else:
            a = 1-d if state and d in (0, 1) else d
        a = a if 0 <= a < A else None
        out.append(a)
        if a is not None:
            if screen == 'S1':
                if a < 2:
                    z = 2+a if law == 'B1' else 2*z+a
                elif a == 2:
                    z = z//2 if law == 'FULL' else 1
                    z = max(1, z)
            else:
                use = d if mutant == 'M2' and law == 'BAD' else a
                state = state ^ (use >= 2) if law == 'GOOD' else int(use == 1)
        p = q
    return out


# Route B: no forward stack storage. Each entering top is derived by reverse
# cancellation of the entire prefix; B1 stops at the latest push/pop event.
def b_top(prefix, law):
    debt = 0
    for a in reversed(prefix):
        M.step()
        if a is None:
            continue
        if law == 'B1':
            if a <= 2:
                return a if a < 2 else 0
        elif a == 2:
            debt += 1
        elif a < 2:
            if debt == 0:
                return a
            debt -= 1
    return 0


def b_stack(source, law):
    if law == 'B1':
        for a in reversed(source):
            M.step()
            if a <= 2:
                return [a] if a < 2 else []
        return []
    debt, out = 0, []
    for a in reversed(source):
        M.step()
        if a == 2:
            debt += 1
        elif a < 2:
            if debt:
                debt -= 1
            else:
                out.append(a)
    return out


def b_state(prefix, law):
    M.step(len(prefix))
    if law == 'GOOD':
        return sum(a is not None and a >= 2 for a in prefix) % 2
    return int(bool(prefix) and prefix[-1] == 1)


def b_forward(k, source):
    screen, N, A, name, law, _ = k
    M.construct(len(source), N)
    if any(a is None or not 0 <= a < A for a in source):
        return [], [], ['INVALID_SOURCE']
    total, wire, image = 0, [], []
    for i, a in enumerate(source):
        M.step()
        if screen == 'S1':
            total += 1+a+A*b_top(source[:i], law)
        else:
            s = b_state(source[:i], law)
            b = a if a >= 2 or s == 0 else (a+1) % 2
            image.append(b)
            total += 1+b
        wire.append(named(total % N, N, name))
    end = [total % N, b_stack(source, law) if screen == 'S1' else b_state(source, law)]
    return wire, image, end


def b_inverse(k, wire):
    screen, N, A, name, law, _ = k
    M.construct(len(wire), N)
    decoded, previous = [], 0
    for label in wire:
        M.step()
        q = named(label, N, name)
        value = (q+N-previous-1) % N
        if screen == 'S1':
            value -= A*b_top(decoded, law)
        elif b_state(decoded, law) and value in (0, 1):
            value ^= 1
        decoded.append(value if 0 <= value < A else None)
        previous = q
    return decoded


# Consumer C: top-first string forward state and literal two-state tables.
# It is not a call into A/B. The inverse tests all source candidates.
def c_forward(k, source):
    screen, N, A, name, law, _ = k
    M.construct(len(source), N)
    if any(a is None or not 0 <= a < A for a in source):
        return [], [], ['INVALID_SOURCE']
    stack, s, p, wire, image = '', 0, 0, [], []
    for a in source:
        M.step()
        if screen == 'S1':
            p = (p+1+a+(A if stack.startswith('1') else 0)) % N
            if a in (0, 1):
                stack = str(a) + (stack if law == 'FULL' else '')
            elif a == 2:
                stack = stack[1:]
        else:
            table = ((0, 1), (1, 0))
            b = table[s][a] if a < 2 else a
            image.append(b)
            p = (p+b+1) % N
            if law == 'GOOD':
                s = ((0, 1), (1, 0))[s][int(a >= 2)]
            else:
                s = (0, 1, 0)[a] if a < 3 else 0
        wire.append(p if name == 'identity' else N-1-p)
    return wire, image, [p, list(map(int, stack)) if screen == 'S1' else s]


def c_inverse(k, wire):
    screen, N, A, name, law, _ = k
    M.construct(len(wire), N)
    stack, state, p, decoded = '', 0, 0, []
    for label in wire:
        q = label if name == 'identity' else N-label-1
        candidates = []
        for a in range(A):
            M.step()
            M.add('labels')
            if screen == 'S1':
                increment = 1+a+(A if stack[:1] == '1' else 0)
            else:
                b = ((0, 1), (1, 0))[state][a] if a < 2 else a
                increment = 1+b
            if (p+increment) % N == q:
                candidates.append(a)
        a = candidates[0] if len(candidates) == 1 else None
        decoded.append(a)
        if a is not None:
            if screen == 'S1':
                if a < 2:
                    stack = str(a)+(stack if law == 'FULL' else '')
                elif a == 2:
                    stack = stack[1:]
            elif law == 'GOOD':
                state = (state+int(a > 1)) % 2
            else:
                state = int(a == 1)
        p = q
    return decoded


def make_row(k, algorithm, mutant='none'):
    w = k[-1]
    if algorithm == 'A':
        forward = lambda x: a_forward(k, x, mutant)
        inverse = lambda x: a_inverse(k, x, mutant)
    elif algorithm == 'B':
        forward = lambda x: b_forward(k, x)
        inverse = lambda x: b_inverse(k, x)
    else:
        forward = lambda x: c_forward(k, x)
        inverse = lambda x: c_inverse(k, x)
    wire, image, end = forward(w)
    decoded = inverse(wire)
    replay, _, _ = forward(decoded)
    second, second_wire = [], []
    if k[0] == 'S2':
        second_wire, second, _ = forward(image)
    return dict(key=k, wire=wire, decoded=decoded, replay=replay,
                image=image, second=second, second_wire=second_wire, end=end)


def observe(rows):
    stats = dict(rows=len(rows), empty=0, inverse_fail=0, replay_fail=0,
                 length_fail=0, doubles=0, good_fail=0, bad_obstruction=0,
                 witness_obstruction=0)
    for r in rows:
        M.add('records')
        k = r['key']
        screen, N, A, name, law, w = k
        stats['empty'] += not w
        stats['inverse_fail'] += r['decoded'] != w
        stats['replay_fail'] += r['replay'] != r['wire']
        stats['length_fail'] += len(r['wire']) != len(w)
        prev = named(0, N, name)
        for q in r['wire']:
            M.step()
            stats['doubles'] += q == prev
            prev = q
        if screen == 'S2':
            stats['good_fail'] += law == 'GOOD' and r['second'] != w
            stats['bad_obstruction'] += law == 'BAD' and r['second'] != w
            stats['witness_obstruction'] += law == 'BAD' and w == [1, 0, 0] and r['second'] != w
        M.add('checks', 7)
    return stats


def summary(rows):
    s = observe(rows)
    lookup = {canonical(r['key']): r for r in rows}
    s.update(law_pairs=0, changed_pairs=0, first_fail=0, name_pairs=0,
             covariance_fail=0, changed_by_cell={})
    for r in rows:
        M.add('records')
        k = r['key']
        screen, N, A, name, law, source = k
        base = 'FULL' if screen == 'S1' else 'GOOD'
        if law == base:
            other = k.copy()
            other[4] = 'B1' if screen == 'S1' else 'BAD'
            mate = lookup.get(canonical(other))
            M.add('pairs')
            if mate is not None:
                s['law_pairs'] += 1
                changed = r['wire'] != mate['wire']
                s['changed_pairs'] += changed
                cell = canonical([N, A, name])
                s['changed_by_cell'].setdefault(cell, 0)
                s['changed_by_cell'][cell] += changed
                s['first_fail'] += bool(source) and r['wire'][:1] != mate['wire'][:1]
        if name == 'identity':
            other = k.copy()
            other[3] = 'reversal'
            mate = lookup.get(canonical(other))
            M.add('pairs')
            if mate is not None:
                s['name_pairs'] += 1
                s['covariance_fail'] += [N-1-q for q in r['wire']] != mate['wire']
    return s


def decide(s, status):
    if status == 'INCOMPLETE':
        return 'INCOMPLETE'
    errors = sum(s[x] for x in ('inverse_fail', 'replay_fail', 'length_fail',
                               'doubles', 'good_fail', 'covariance_fail'))
    if errors:
        return 'REJECT'
    return 'COMPLETE_EFFECT' if s['changed_pairs'] else 'COMPLETE_ZERO_CONTRAST'


def render(rows, status, s, decision):
    return '\n'.join(['# Complete contract catalogue', '|record|', '|---|',
                      'STATUS '+status, 'SUMMARY '+canonical(s), 'DECISION '+decision]
                     + ['|'+canonical(r)+'|' for r in rows] + ['END '+str(len(rows)), ''])


def parse_entire(report):
    lines, rows, errors, meta = report.splitlines(), [], [], {}
    for i, line in enumerate(lines):
        M.add('records')
        if i < 3:
            if line != ('# Complete contract catalogue', '|record|', '|---|')[i]:
                errors.append(['header', i])
        elif line.startswith('STATUS '):
            meta['status'] = line[7:]
        elif line.startswith('SUMMARY '):
            try:
                meta['summary'] = json.loads(line[8:])
            except (ValueError, TypeError):
                errors.append(['summary', i])
        elif line.startswith('DECISION '):
            meta['decision'] = line[9:]
        elif line.startswith('END '):
            try:
                meta['end'] = int(line[4:])
            except ValueError:
                errors.append(['end', i])
        elif line.startswith('|') and line.endswith('|'):
            try:
                r = json.loads(line[1:-1])
                if set(r) != set(FIELDS) or not isinstance(r['key'], list) or len(r['key']) != 6:
                    raise ValueError('row schema')
                rows.append(r)
            except (ValueError, TypeError):
                errors.append(['row', i])
        else:
            errors.append(['line', i])
    if set(meta) != {'status', 'summary', 'decision', 'end'}:
        errors.append(['metadata'])
    if meta.get('end') != len(rows):
        errors.append(['count'])
    if meta.get('status') not in ('COMPLETE', 'INCOMPLETE'):
        errors.append(['status'])
    return rows, meta, errors


def consume(report, screen, small, intended_status):
    rows, meta, errors = parse_entire(report)
    # Reconstruct EVERY expected row, including rows omitted from the report.
    keys = c_recipes(screen, small)
    expected = [make_row(k, 'C') for k in keys]
    observed_summary = summary(rows)
    expected_summary = summary(expected)
    buckets = {}
    for r in rows:
        M.add('records')
        buckets.setdefault(canonical(r['key']), []).append(r)
    mismatch_rows, field_errors, unchanged, empty_ok, checked, physical = 0, 0, 0, 0, 0, 0
    for e in expected:
        M.add('records')
        found = buckets.pop(canonical(e['key']), [])
        if len(found) != 1:
            errors.append(['identity', e['key']])
        r = found[0] if found else {}
        unequal = 0
        for field in FIELDS:
            M.add('checks')
            checked += 1
            unequal += r.get(field) != e[field]
        field_errors += unequal
        mismatch_rows += unequal != 0
        physical += any(r.get(f) != e[f] for f in ('wire', 'decoded', 'image', 'second_wire'))
        unchanged += unequal == 0
        empty_ok += not e['key'][-1] and unequal == 0
    if buckets:
        errors.append(['unexpected identities', len(buckets)])
    if len(rows) != len(keys):
        errors.append(['domain size'])
    expected_decision = decide(observed_summary, intended_status)
    if meta.get('summary') != observed_summary:
        errors.append(['summary verdict'])
    if meta.get('decision') != expected_decision:
        errors.append(['decision verdict'])
    if meta.get('status') != intended_status:
        errors.append(['status verdict'])
    return dict(accepted=not errors and not field_errors and expected_decision != 'REJECT',
                rows=len(rows), expected_rows=len(keys), mismatched=mismatch_rows,
                unchanged=unchanged, empty_unchanged=empty_ok, field_errors=field_errors,
                physical_mismatched=physical,
                field_checks=checked, integrity_errors=errors,
                observed=observed_summary, expected=expected_summary,
                decision=expected_decision), rows


def route(directory, screen, algorithm, mutant='none', small=None,
          status='COMPLETE', fault=None):
    directory.mkdir(parents=True, exist_ok=False)
    keys = recipes(screen, small)
    rows = [make_row(k, algorithm, mutant) for k in keys]
    if fault == 'wire':
        r = next(r for r in rows if r['wire'])
        r['wire'][0] = (r['wire'][0]+1) % r['key'][1]
    elif fault in ('decoded', 'replay', 'end', 'second'):
        r = next(r for r in rows if r['key'][-1])
        field = 'second' if fault == 'second' and screen == 'S2' else ('image' if fault == 'second' else fault)
        r[field] = [-999]
    s = summary(rows)
    decision = decide(s, status)
    report = render(rows, status, s, decision)
    if fault == 'verdict':
        report = report.replace('DECISION '+decision, 'DECISION FORGED', 1)
    elif fault == 'summary':
        forged = dict(s, rows=s['rows']+1)
        report = report.replace('SUMMARY '+canonical(s), 'SUMMARY '+canonical(forged), 1)
    elif fault == 'omit':
        lines = report.splitlines()
        del lines[6+len(rows)//2]
        report = '\n'.join(lines)+'\n'
    elif fault == 'duplicate':
        lines = report.splitlines()
        lines.insert(-1, lines[6])
        report = '\n'.join(lines)+'\n'
    elif fault == 'format':
        report = report.replace('|'+canonical(rows[0])+'|', '|BROKEN|', 1)
    consumer, parsed = consume(report, screen, small, status)
    streams = {'semantic.json': rows, 'decision.json': dict(status=status, summary=s, decision=decision),
               'parsed.json': parsed, 'consumer.json': consumer}
    for name, obj in streams.items():
        M.write(directory/name, canonical(obj)+'\n')
    M.write(directory/'report.md', report)
    receipt = dict(screen=screen, algorithm=algorithm, mutant=mutant, fault=fault,
                   status=status, consumer=consumer)
    return receipt


def require_lawful(r, full=False):
    c = r['consumer']
    assert c['accepted'], canonical(c)
    if full:
        s = c['observed']
        assert c['rows'] == (260 if r['screen'] == 'S1' else 232)
        assert s['empty'] == 12 and s['covariance_fail'] == 0
        if r['screen'] == 'S1':
            assert len(s['changed_by_cell']) == 6 and all(x > 0 for x in s['changed_by_cell'].values())
        else:
            assert s['witness_obstruction'] == 6 and s['good_fail'] == s['first_fail'] == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('controls', 'cold_a', 'cold_b', 'mutants', 'main_a', 'main_b', 'probe'))
    parser.add_argument('--cpu', type=int, default=20)
    args = parser.parse_args()
    faulthandler.enable()
    for kind in (signal.ITIMER_REAL, signal.ITIMER_VIRTUAL, signal.ITIMER_PROF):
        signal.setitimer(kind, 0)
    signal.alarm(0)
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu, args.cpu+1))
    print('ENTRY848 '+args.stage, flush=True)
    if args.stage == 'probe':
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(23))
        print('READY848', flush=True)
        signal.pause()
        return
    root = G/args.stage
    root.mkdir(parents=True, exist_ok=False)
    receipts = []
    if args.stage == 'controls':
        lawsets = [('empty', [()], 'COMPLETE'),
                   ('zero', [(), (0,), (2,)], 'COMPLETE'),
                   ('unchanged', [(), (0,), (1,), (2,)], 'COMPLETE'),
                   ('covariance', [(), (1, 0, 0), (0, 1, 2, 2)], 'COMPLETE'),
                   ('capped', [(), (0,), (1, 0, 0), (0, 1, 2, 2)], 'INCOMPLETE')]
        for screen in ('S1', 'S2'):
            for label, small, status in lawsets:
                r = route(root/(screen+'_'+label), screen, 'A', small=small, status=status)
                require_lawful(r)
                receipts.append(r)
            for fault in ('wire', 'decoded', 'replay', 'end', 'second', 'verdict',
                          'summary', 'omit', 'duplicate', 'format'):
                r = route(root/(screen+'_'+fault), screen, 'A',
                          small=[(), (0,), (1, 0, 0), (0, 1, 2, 2)], fault=fault)
                assert not r['consumer']['accepted'], fault
                receipts.append(r)
    elif args.stage == 'mutants':
        for mutant in ('M1', 'M2'):
            for screen in ('S1', 'S2'):
                r = route(root/(screen+'_'+mutant), screen, 'A', mutant=mutant)
                c = r['consumer']
                assert not c['accepted'] and c['mismatched'] > 0 and c['unchanged'] > 0
                assert c['physical_mismatched'] > 0
                assert not c['integrity_errors'] and c['empty_unchanged'] == 12
                assert c['field_checks'] == 8*c['expected_rows']
                receipts.append(r)
    else:
        algorithm = 'A' if args.stage.endswith('_a') else 'B'
        for screen in ('S1', 'S2'):
            r = route(root/screen, screen, algorithm)
            require_lawful(r, True)
            receipts.append(r)
    M.add('bytes', 100000)  # Conservative receipt serialization allowance.
    result = dict(stage=args.stage, receipts=receipts, meter=M.v,
                  cpu=time.process_time(), complete=True)
    (root/'receipt.json').write_text(canonical(result)+'\n')
    print(canonical(dict(stage=args.stage, meter=M.v, complete=True)), flush=True)


if __name__ == '__main__':
    main()
