"""Resumable frozen1015 puzzle menu runner; no source selection or Eye fitting.

Only --resume runs the pending Eye menu, in the separately authorized long job.
--replay-list accepts authenticated, already-completed1015 packets for controls.
Every completed call is durable, including capped ranks. Interrupted attempts
are kept separately. A complete output left by a crashed controller is adopted
without executing that call again.
"""
import sys
sys.dont_write_bytecode = True
import argparse
import collections
import datetime
import hashlib
import json
import os
import selectors
import signal
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/longjob_handover_1045_20261105'
OLD = ROOT/'results/tolerant_windows_1015_20261104'
BASE = ROOT/'results/tt1015_remainder_1045/generated'
ABC = {27: 'abcdefghijklmnopqrstuvwxyz ', 30: 'abcdefghijklmnopqrstuvwxyzäöå '}
SHAPE = [30, 30, 30, 6, 11, 6, 25, 25, 25]
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
GROUPS = {27: ['vw', 'ck'], 30: ['vw', 'ck', 'aäå', 'oö']}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(o):
    return hashlib.sha256(canon(o).encode()).hexdigest()


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(Path(p).read_text())


def atomic(p, value):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix+'.tmp')
    with tmp.open('w') as f:
        f.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n')
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def require(test, message):
    if not test:
        raise ValueError('REFUSED1045: '+message)


def parse_packet(raw):
    words = raw.split()
    require(len(words) >= 11, 'short packet')
    vals = [int(x) for x in words[:4]]
    N, A, B, WA = vals
    cap = float(words[4])
    limit, mode, fault, skip, e, orth = map(int, words[5:11])
    i = 11
    domains = []
    for _ in range(4):
        n = int(words[i]); i += 1
        domains.append(list(map(int, words[i:i+n]))); i += n
    fixed = list(map(int, words[i:i+83])); i += 83
    ct, crib = [], []
    for _ in range(B):
        n, m = map(int, words[i:i+2]); i += 2
        ct.append(list(map(int, words[i:i+n]))); i += n
        crib.append(list(map(int, words[i:i+m]))); i += m
    require(i == len(words), 'trailing packet data')
    return dict(N=N, A=A, B=B, WA=WA, cap=cap, limit=limit, mode=mode,
                fault=fault, skip=skip, e=e, orth=orth, domains=domains,
                fixed=fixed, ct=ct, crib=crib)


def validate_packet(raw, A):
    p = parse_packet(raw)
    require(p['N'] == 83 and p['A'] == A and p['B'] == 9 and p['WA'] == A,
            'framing or alphabet')
    require(p['cap'] == 60 and p['limit'] == 10000 and p['mode'] == 0 and
            p['fault'] == 0 and p['skip'] == -1 and p['e'] == 1 and p['orth'] == 1,
            'cap/solver/e/orthography differs from frozen1015')
    require(p['domains'] == [list(range(A)), list(range(A)), [0], [0]] and
            p['fixed'] == [-1]*83, 'keyword domain/naming')
    require(list(map(len, p['ct'])) == LENGTHS and list(map(len, p['crib'])) == SHAPE,
            'body/crib lengths')
    require(all(type(c) is int and 0 <= c < 83 for b in p['ct'] for c in b) and
            all(0 <= c < A for b in p['crib'] for c in b), 'symbol range')
    return p


def packet(A, ct, crib):
    args = [83, A, 9, A, 60, 10000, 0, 0, -1, 1, 1]
    for d in [list(range(A)), list(range(A)), [0], [0]]:
        args += [len(d)]+d
    args += [-1]*83
    for b, c in zip(ct, crib):
        args += [len(b), len(c)]+b+c
    return ' '.join(map(str, args))+'\n'


def semantic_output(rows):
    """Exact puzzle transcript, excluding the engine's measured-time fields.

    The raw SHA256 is always retained too. A semantic match does not waive the
    task's separate requirement that the historical raw output hashes match.
    """
    return [{k: v for k, v in row.items() if k not in ('seconds', 'joint_seconds')}
            for row in rows]


def paid(a, b, A):
    return int(a != b and not any(ABC[A][a] in g and ABC[A][b] in g for g in GROUPS[A]))


def physical_module():
    import importlib.util
    p = ROOT/'scripts/tol1001_physical.py'
    expected = next(x['expected'] for x in read(R/'HASHES1015.json')['files']
                    if x['path'] == 'scripts/tol1001_physical.py')
    require(sha(p) == expected, 'independent physical checker hash')
    spec = importlib.util.spec_from_file_location('physical1045', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def check_witness(h, p, physical):
    A = p['A']
    require(sorted(h.get('q', [])) == list(range(83)) and len(h.get('w', [])) == 4 and
            all(h['w'][i] in p['domains'][i] for i in range(4)), 'illegal emitted key')
    require(list(map(len, h.get('text', []))) == LENGTHS and
            all(type(c) is int and 0 <= c < A for b in h['text'] for c in b), 'emitted text shape')
    require(physical.encrypt('M61_A4', h['w'], h['q'], h['text'], A) == p['ct'],
            'independent nine-body re-encryption')
    require(physical.decode('M61_A4', h['w'], h['q'], p['ct'], A) == h['text'],
            'independent nine-body decode')
    cc = [[b, t, a, h['text'][b][t], paid(a, h['text'][b][t], A)]
          for b, row in enumerate(p['crib']) for t, a in enumerate(row) if a != h['text'][b][t]]
    err = [sum(c[4] for c in cc if c[0] == b) for b in range(9)]
    require(cc == h.get('corrections') and err == h.get('errors') and max(err) <= 1,
            'emitted tolerant correction certificate')
    rs, initial, moves = physical.physical_key('M61_A4', h['w'], h['q'], A)
    choices = []
    if len({b[0] for b in h['text']}) == 1:
        a = h['text'][0][0]
        _, chart, _ = physical.physical_key('M61_A4', h['w'], list(range(83)), A)
        invchart = [chart.index(i) for i in range(83)]
        for beta in range(A):
            if moves[beta][rs[beta]] != moves[a][rs[a]]:
                continue
            invmove = [moves[beta].index(i) for i in range(83)]
            q = [invchart[invmove[moves[a][v]]] for v in initial]
            text = [[beta]+b[1:] for b in h['text']]
            require(physical.encrypt('M61_A4', h['w'], q, text, A) == p['ct'],
                    'leading-equivalence replay')
            totals = [sum(paid(x, y, A) for x, y in zip(c, t)) for c, t in zip(p['crib'], text)]
            choices.append(dict(letter=ABC[A][beta], letter_id=beta,
                                key_sha256=digest([h['w'], q]),
                                within_crib_budget=max(totals) <= 1, paid_path_totals=totals))
    return dict(w=h['w'], q=h['q'], text=h['text'],
                full_bodies=[''.join(ABC[A][c] for c in b) for b in h['text']],
                corrected_crib=cc, paid_positions=[c for c in cc if c[4]], paid_path_totals=err,
                reencrypted_all_nine=True, characters=sum(LENGTHS),
                equivalence_class=dict(class_id='1008_LEADING' if choices else 'SINGLE_RETURNED_WITNESS',
                                       leading_choices=choices, fixed_suffix_sha256=digest([b[1:] for b in h['text']])))


def preflight():
    hashes = read(R/'HASHES1015.json')
    require(hashes['status'] == 'PASS', 'HASH_MISMATCH_1015')
    for x in hashes['files']:
        require(sha(ROOT/x['path']) == x['expected'], 'pinned file '+x['path'])
    draft = read(OLD/'REQUEST_DRAFT_1015.json')
    require(draft['model'] == 'M61_A4' and draft['seconds_per_call'] == 60, 'draft settings')
    full = read(ROOT/draft['bulk_path'])
    admission = read(OLD/'GATE_ADMISSION1015.json')
    require(sha(OLD/'GATE1015.json') == admission['gate_sha256'] and
            sha(OLD/'GATE_RESULT1015.json') == admission['gate_result_sha256'], 'gate admission')
    jobs = []
    for compact, arm in zip(draft['arms'], full):
        require({k: v for k, v in arm.items() if k not in ('remaining', 'remaining_null_jobs')} == compact,
                'compact/bulk arm mismatch')
        require(arm['id'] in admission['authorized'] and arm['gate_eligible'] and
                not arm['null_validation_failed'], 'arm not gate admitted')
        require(arm['cap_seconds'] == 60 and arm['e'] == 1 and arm['orth'] is True,
                'arm cap/e/orthography')
        require(arm['capped_ranks_are_not_automatically_retried'], 'capped rank policy')
        require(not arm['remaining_null_jobs'], 'this pinned draft has no pending null calls')
        m = read(ROOT/arm['menu_path'])
        menu = [(kind, i, entry) for kind in ('real', 'D1', 'D2') for i, entry in enumerate(m[kind])]
        ranks = []
        capped = {x['rank'] for x in arm['capped_submitted_ranks']}
        for item in arm['remaining']:
            rank = item['rank']; kind, index, entry = menu[rank-1]
            require(rank not in capped and (item['kind'], item['index']) == (kind, index), 'rank/index/cap')
            ranks.append(rank)
            jobs.append(dict(name=f'EYE1015_{arm["id"]}_r{rank:05d}', A=arm['A'], arm=arm['id'],
                             kind=kind, rank=rank, index=index, entry_id=entry['id']))
        require(ranks == sorted(set(ranks)) and len(ranks) == arm['remaining_menu_calls'] ==
                arm['eligible_remaining_calls'], 'pending call counts/order')
    require(len(full) == 2 and len(jobs) == 3904, 'frozen total')
    return draft, jobs


def production_plan():
    draft, jobs = preflight()
    controls = read(R/'RUNNER_CONTROLS1045.json')
    require(controls['status'] == 'PASS' and controls['request_allowed'], 'FAILED_CONTROL; no Eye remainder')
    require(controls['runner_sha256'] == sha(Path(__file__)), 'runner differs from tested version')
    for name, expected in controls['receipts'].items():
        require(sha(R/name) == expected, 'control receipt '+name)
    nulls = read(R/'HISTORICAL_NULLS1045.json')
    require(nulls['status'] == 'PASS' and nulls['calls'] == 800, 'historical Eye-parent null validation')
    ct = read(ROOT/draft['eye_packet_path'])['ciphertext']
    menus = {a['id']: read(ROOT/a['menu_path']) for a in draft['arms']}
    for j in jobs:
        entry = menus[j['arm']][j['kind']][j['index']]
        crib = [[ABC[j['A']].index(c) for c in s[:n]] for s, n in zip(entry['prefixes'], SHAPE)]
        j['raw_input'] = packet(j['A'], ct, crib)
    return jobs


def replay_plan(path):
    spec = read(path)
    require(spec.get('mode') == 'COMPLETED1015_REPLAY', 'not a historical replay list')
    calls = {r['name']: r for r in map(json.loads, (OLD/'generated/calls1015.jsonl').read_text().splitlines())}
    jobs = []
    eyes = set()
    for i, item in enumerate(spec['calls']):
        name = item['source_name']; old = calls[name]
        require(sha(ROOT/item['input_path']) == item['input_sha256'] == old['input_sha256'] and
                sha(ROOT/item['output_path']) == item['output_sha256'] == old['output_sha256'],
                'replay source hash')
        raw = (ROOT/item['input_path']).read_text()
        validate_packet(raw, old['A'])
        if name.startswith('EYE'):
            eyes.add(name)
        jobs.append(dict(name=f'replay_{i:06d}_{name}', source_name=name, A=old['A'],
                         kind='replay', arm='REPLAY', raw_input=raw,
                         reference_output_path=item['output_path'], reference_output_sha256=item['output_sha256']))
    require(len(eyes) <= 12, 'at most12 already-run Eye calls')
    return jobs


class Runner:
    def __init__(self, jobs, work, workers, replay):
        self.jobs, self.work, self.workers, self.replay = jobs, work, workers, replay
        self.physical = physical_module()
        self.stop = False
        self.failed = None
        self.started = time.monotonic()
        self.active = {}
        self.selector = selectors.DefaultSelector()
        self.done = {}
        for p in ('calls', 'attempts', 'tmp', 'cache'):
            (work/p).mkdir(parents=True, exist_ok=True)
        self.plan_hash = digest([{k: v for k, v in j.items() if k != 'raw_input'} |
                                 {'input_sha256': hashlib.sha256(j['raw_input'].encode()).hexdigest()} for j in jobs])
        frozen = dict(plan_sha256=self.plan_hash, jobs=len(jobs), replay=replay,
                      engine_sha256=sha(OLD/'generated/engine'), manifest_sha256=sha(R/'HASHES1015.json'))
        state = work/'STATE.json'
        if state.exists():
            require(read(state) == frozen, 'resume plan/code/input change')
        else:
            atomic(state, frozen)
        for i, j in enumerate(jobs):
            self.load_or_adopt(i, j)
        signal.signal(signal.SIGTERM, self.on_signal)
        signal.signal(signal.SIGINT, self.on_signal)

    def on_signal(self, signum, _):
        self.stop = True
        # Signal only numerical children launched by this exact controller.
        for a in list(self.active.values()):
            if a['proc'].poll() is None:
                a['proc'].terminate()

    def load_or_adopt(self, i, j):
        p = self.work/'calls'/f'{i:06d}.json'
        if p.exists():
            row = read(p)
            require(row['name'] == j['name'] and row['plan_sha256'] == self.plan_hash, 'durable call identity')
            require(sha(self.work/row['output_path']) == row['output_sha256'], 'durable output hash')
            self.done[i] = row
            return
        attempts = sorted((self.work/'attempts').glob(f'{i:06d}_*.start.json'))
        for start in attempts:
            meta = read(start); out = self.work/meta['output_path']
            if not out.exists():
                continue
            rows = self.parse_output(out)
            if rows and rows[-1].get('summary'):
                self.complete(i, j, out, rows, elapsed=None, adopted=True)
                return
            if any('q' in x for x in rows):
                pp = validate_packet(j['raw_input'], j['A'])
                hs = [check_witness(x, pp, self.physical) for x in rows if 'q' in x]
                atomic(self.work/'attempts'/f'{i:06d}_PARTIAL_KEYS.json', dict(call=j['name'], emitted=hs))
                if not self.replay:
                    self.stop = True

    @staticmethod
    def parse_output(path):
        rows = []
        for line in path.read_text().splitlines():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                break
        return rows

    def progress(self, status):
        rows = [self.done[i] for i in sorted(self.done)]
        candidates = [dict(call=r['name'], kind=r['kind'], arm=r['arm'], **h)
                      for r in rows for h in r['emitted']]
        partial = [read(p) for p in sorted((self.work/'attempts').glob('*_PARTIAL_KEYS.json'))]
        for entry in partial:
            candidates += [dict(call=entry['call'], interrupted=True, **h) for h in entry['emitted']]
        groups = {}
        for arm in sorted({j['arm'] for j in self.jobs}):
            rr = [r for r in rows if r['arm'] == arm]
            groups[arm] = dict(done=len(rr), remaining=sum(j['arm'] == arm for j in self.jobs)-len(rr),
                               caps=sum(not r['exhaustive'] for r in rr),
                               keys=sum(r['hits'] for r in rr),
                               kinds=dict(collections.Counter(r['kind'] for r in rr)))
        obj = dict(utc=utc(), status=status, replay=self.replay, plan_sha256=self.plan_hash,
                   done=len(rows), remaining=len(self.jobs)-len(rows), total=len(self.jobs),
                   caps=sum(not r['exhaustive'] for r in rows), emitted_keys_and_texts=candidates,
                   completed_calls=[r['name'] for r in rows],
                   capped_ranks=[dict(call=r['name'], arm=r['arm'], rank=r.get('rank'))
                                 for r in rows if not r['exhaustive']],
                   active=[self.jobs[i]['name'] for i in self.active], workers=self.workers,
                   this_controller_wall_seconds=time.monotonic()-self.started,
                   groups=groups, failed_control=self.failed)
        atomic(self.work/'PROGRESS.json', obj)
        return obj

    def complete(self, i, j, out, rows, elapsed, adopted=False):
        p = validate_packet(j['raw_input'], j['A'])
        s = rows[-1]
        require(s.get('summary') and type(s.get('exhaustive')) is bool, 'missing engine summary')
        hits = [x for x in rows if 'q' in x]
        require(s['hits'] == len(hits), 'witness count')
        emitted = [check_witness(h, p, self.physical) for h in hits]
        row = {k: v for k, v in j.items() if k not in ('raw_input', 'reference_output_path')}
        row.update(plan_sha256=self.plan_hash, status=s['status'], exhaustive=s['exhaustive'],
                   hits=len(hits), emitted=emitted, raw_witnesses_sha256=digest(hits),
                   semantic_output_sha256=digest(semantic_output(rows)),
                   output_path=str(out.relative_to(self.work)), output_sha256=sha(out),
                   wall_seconds=elapsed, adopted_complete_output=adopted,
                   input_sha256=hashlib.sha256(j['raw_input'].encode()).hexdigest())
        if self.replay:
            ref = self.parse_output(ROOT/j['reference_output_path'])
            row['replay_comparison'] = dict(status_match=s['status'] == ref[-1]['status'],
                exhaustive_match=s['exhaustive'] == ref[-1]['exhaustive'],
                keys_and_text_match=hits == [x for x in ref if 'q' in x],
                semantic_output_hash_match=digest(semantic_output(rows)) == digest(semantic_output(ref)),
                raw_output_hash_match=sha(out) == j['reference_output_sha256'])
        atomic(self.work/'calls'/f'{i:06d}.json', row)
        self.done[i] = row
        if not self.replay and hits:
            self.stop = True
            if j['kind'] == 'null':
                self.failed = 'EYE_PARENT_NULL_KEY'
        if not self.replay and j['kind'] == 'null' and (s['status'] != 'EMPTY' or not s['exhaustive']):
            self.failed = 'EYE_PARENT_NULL_NOT_EXHAUSTIVE_EMPTY'; self.stop = True

    def launch(self, i):
        j = self.jobs[i]
        validate_packet(j['raw_input'], j['A'])
        number = len(list((self.work/'attempts').glob(f'{i:06d}_*.start.json')))
        stem = f'{i:06d}_{number:04d}'
        ip, op = self.work/'attempts'/(stem+'.in'), self.work/'attempts'/(stem+'.jsonl')
        ip.write_text(j['raw_input'])
        atomic(self.work/'attempts'/(stem+'.start.json'), dict(utc=utc(), call=j['name'],
               input_sha256=sha(ip), output_path=str(op.relative_to(self.work))))
        env = dict(os.environ)
        for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                  'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
            env[k] = '1'
        for k in ('TMPDIR', 'TMP', 'TEMP'):
            env[k] = str(self.work/'tmp')
        env['XDG_CACHE_HOME'] = str(self.work/'cache')
        fi = ip.open('rb')
        proc = subprocess.Popen([str(OLD/'generated/engine'),
                    str(OLD/f'generated/tables/{j["A"]}_M61_A4.actions')],
                    stdin=fi, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        fi.close()
        # Engine output is drained by readiness events, with no numerical Python threads.
        a = dict(proc=proc, file=op.open('wb'), output=op, started=time.monotonic(), stdout=False,
                 stderr=False, error=b'', interrupted=False, timed_out=False)
        self.active[i] = a
        self.selector.register(proc.stdout, selectors.EVENT_READ, (i, 'stdout'))
        self.selector.register(proc.stderr, selectors.EVENT_READ, (i, 'stderr'))

    def run(self):
        self.progress('RUNNING')
        while True:
            # Recovered candidates also stop a production resume before any new launch.
            if not self.replay and any(r['hits'] for r in self.done.values()):
                self.stop = True
            if not self.replay and any((self.work/'attempts').glob('*_PARTIAL_KEYS.json')):
                self.stop = True
            if not self.stop:
                for i in range(len(self.jobs)):
                    if len(self.active) >= self.workers:
                        break
                    if i not in self.done and i not in self.active:
                        # Preserve the frozen alphabet order even with two workers.
                        if any(self.jobs[k]['arm'] != self.jobs[i]['arm'] for k in self.active):
                            break
                        self.launch(i)
            if not self.active:
                break
            # All calls cap at60s. Checkpoints every30s, as well as every completion.
            events = self.selector.select(timeout=30)
            for key, _ in events:
                i, stream = key.data
                a = self.active[i]
                block = os.read(key.fileobj.fileno(), 131072)
                if block:
                    if stream == 'stdout':
                        a['file'].write(block)
                        a['file'].flush()
                    else:
                        a['error'] += block
                else:
                    self.selector.unregister(key.fileobj)
                    key.fileobj.close()
                    a[stream] = True
            for i, a in list(self.active.items()):
                if time.monotonic()-a['started'] > 75 and a['proc'].poll() is None:
                    a['timed_out'] = True
                    a['proc'].kill()
                if a['stdout'] and a['stderr']:
                    rc = a['proc'].wait()
                    a['file'].flush(); os.fsync(a['file'].fileno()); a['file'].close()
                    rows = self.parse_output(a['output'])
                    if rows and rows[-1].get('summary'):
                        require(rc == 0, 'engine exited unsuccessfully after summary')
                        self.complete(i, self.jobs[i], a['output'], rows, time.monotonic()-a['started'])
                    elif not self.stop:
                        # An external timeout is recorded as a final UNKNOWN cap, never retried.
                        if a['timed_out']:
                            rows.append(dict(summary=True, hits=sum('q' in x for x in rows),
                                             status='UNKNOWN_EXTERNAL_CAP', exhaustive=False))
                            with a['output'].open('a') as f:
                                f.write(canon(rows[-1])+'\n')
                            self.complete(i, self.jobs[i], a['output'], rows, time.monotonic()-a['started'])
                        else:
                            raise ValueError(f'REFUSED1045: engine failure {rc}: '+a['error'].decode(errors='replace'))
                    # Interrupted outputs remain in attempts; recover any emitted partial keys.
                    elif any('q' in x for x in rows):
                        pp = validate_packet(self.jobs[i]['raw_input'], self.jobs[i]['A'])
                        hs = [check_witness(x, pp, self.physical) for x in rows if 'q' in x]
                        atomic(self.work/'attempts'/f'{i:06d}_PARTIAL_KEYS.json', dict(call=self.jobs[i]['name'], emitted=hs))
                    del self.active[i]
            if self.stop:
                for a in self.active.values():
                    if a['proc'].poll() is None:
                        a['proc'].terminate()
            self.progress('STOPPING' if self.stop else 'RUNNING')
        self.selector.close()
        candidates = (any(r['hits'] for r in self.done.values()) or
                      any((self.work/'attempts').glob('*_PARTIAL_KEYS.json')))
        status = ('FAILED_CONTROL' if self.failed else
                  'REPLAY_COMPLETE' if self.replay and len(self.done) == len(self.jobs) else
                  'CANDIDATE_NEEDS_FULL_BODY_REVIEW' if not self.replay and candidates else
                  'MENU_FINISHED_WITH_UNKNOWN_CAPS' if len(self.done) == len(self.jobs) and
                  any(not r['exhaustive'] for r in self.done.values()) else
                  'EYE_EMPTY' if len(self.done) == len(self.jobs) else 'CHECKPOINTED_STOP')
        result = self.progress(status)
        result['historical_nulls'] = read(R/'HISTORICAL_NULLS1045.json') if not self.replay else None
        result['readability'] = 'PENDING_FULL_BODY_REVIEW' if candidates and not self.replay else 'NO_NEW_EYE_TEXT'
        result['final_state_sha256'] = digest([dict(name=r['name'], status=r['status'],
                       exhaustive=r['exhaustive'], keys=r['raw_witnesses_sha256'],
                       output=r['semantic_output_sha256']) for i, r in sorted(self.done.items())])
        atomic(self.work/'RESULT.json', result)
        print(canon({k: result[k] for k in ('status', 'done', 'remaining', 'caps', 'final_state_sha256')}), flush=True)
        return result

    def cleanup(self):
        for a in self.active.values():
            if a['proc'].poll() is None:
                a['proc'].kill()
            a['proc'].wait()
            a['file'].close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--resume', action='store_true')
    ap.add_argument('--preflight', action='store_true')
    ap.add_argument('--replay-list', type=Path)
    ap.add_argument('--workdir', type=Path, default=BASE)
    a = ap.parse_args()
    workers = int(os.environ.get('LONGJOB_WORKERS', '1'))
    require(workers in (1, 2), 'LONGJOB_WORKERS must be1or2')
    preflight()
    if a.preflight:
        print('PREFLIGHT_PASS:3904 frozen pending calls; no engine executed')
        return
    require(a.resume or a.replay_list, 'explicit --resume or historical replay list required')
    work = a.workdir.resolve()
    require(work.is_relative_to(BASE), 'workdir must stay in task-owned generated storage')
    if not a.replay_list:
        require(work == BASE, 'production workdir')
    jobs = replay_plan(a.replay_list) if a.replay_list else production_plan()
    for j in jobs:
        validate_packet(j['raw_input'], j['A'])
    runner = Runner(jobs, work, workers, bool(a.replay_list))
    try:
        runner.run()
    finally:
        runner.cleanup()


if __name__ == '__main__':
    main()
