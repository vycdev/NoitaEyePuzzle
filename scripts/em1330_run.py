"""Task-owned timed controller and replay for EXACTMOVES step 1330.

Runtime: PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages
generated/as1325/python/bin/python3 -B scripts/em1330_run.py stage0 | stage1
"""
import os
import sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
import datetime as dt
import hashlib
import itertools
import json
import random
import resource
import shutil
import subprocess
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/em1330'
R = ROOT/'results/exactmoves_1330_20261116'
for d in ('tmp','cache','inputs','outputs'):
    (G/d).mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'))
from em1330_model import Model, encrypt, decrypt, legal, readers, estimate


def read(p):
    return json.loads(Path(p).read_text())


def write(p, data):
    p = Path(p)
    tmp = G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    tmp.replace(p)


def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest())


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def event(n, data):
    with (R/(n+'.jsonl')).open('a') as f:
        f.write(json.dumps(dict(utc=utc(), **data))+'\n')


def clock(stage, launch=False):
    elapsed = time.monotonic()-read(R/'START.json')['start_monotonic']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', dict(stage=stage, elapsed_awake_seconds=elapsed, free_bytes=free))
    assert elapsed < 10800, 'three-hour task cap'
    if launch:
        assert free >= 6*1024**3, 'disk below 6GiB'
    return elapsed


def priority():
    try:
        os.nice(10)
        import ctypes
        qos = getattr(ctypes.CDLL(None), 'pthread_set_qos_class_self_np', None)
        if qos:
            qos(9, 0)
    except OSError:
        pass


def certificate(packet, key, law):
    pt = packet['crib']
    return dict(legal=legal(key, packet['n'], packet['a'], law),
                exact_encrypt=encrypt(pt, key, packet['n'], packet['a']) == packet['ciphertext'],
                exact_decrypt=decrypt(packet['ciphertext'], key, packet['n'], packet['a']) == pt,
                messages=len(pt), characters=sum(map(len, pt)))


def limited(model, deadline, output, extra):
    status = None
    iterations = 0
    while time.monotonic() < deadline:
        # Small conflict slices retain learned clauses while bounding checkpoints.
        model.s.conf_budget(128)
        status = model.s.solve_limited()
        iterations += 1
        data = dict(**extra, utc=utc(), status='SAT' if status else 'UNSAT' if status is False else 'CAPPED',
                    iterations=iterations, model=model.stats(), peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        write(output, data)
        if status is not None:
            return status, data
    return status, data


def child_solve(config):
    priority()
    cfg = read(config)
    beg = time.monotonic()
    packet = read(ROOT/cfg['packet'])
    names = cfg.get('names')
    planning = estimate(packet, cfg['law'], names is not None)
    write(R/(cfg['tag']+'_SIZE.json'), planning)
    assert planning['allowed'], 'model exceeds 12GiB planning cap'
    # This Mac rejects finite AS/DATA limits despite reporting infinity.
    # The conservative pre-build planning check enforces the requested rule;
    # record actual RSS at every search checkpoint rather than changing limits.
    model = Model(packet, cfg['law'], names)
    build = time.monotonic()-beg
    out = G/'outputs'/(cfg['tag']+'.json')
    extra = dict(tag=cfg['tag'], law=cfg['law'], names_supplied=names is not None,
                 build_seconds=build, launch_utc=cfg['launch_utc'], solver='CaDiCaL1.9.5/PySAT1.9.dev17')
    write(out, dict(**extra, status='BUILT', model=model.stats()))
    if cfg.get('witness'):
        # Stage0 only: freeze every key edge to the supplied development answer.
        key = read(ROOT/cfg['witness'])['key']
        for lit in model.key_literals(key):
            model.add([lit])
    if cfg.get('block_key'):
        # Positional naming gauge is trivial here. P0 is the full +1 cycle;
        # a relabeling preserving T0 must commute with it, and fixing even
        # reader0 forces that relabeling to be identity. Block key edges only,
        # never deck or cardinality auxiliaries.
        key = read(ROOT/cfg['block_key'])
        model.add([-lit for lit in model.key_literals(key)])
        extra['uniqueness_modulo'] = 'legal positional relabelings fixing readers; trivial because T0 fixes the full rotation'
    status, data = limited(model, beg+cfg['cap']-8, out, extra)
    data['elapsed_seconds'] = time.monotonic()-beg
    if status is True:
        key = model.decode_key()
        write(G/'outputs'/(cfg['tag']+'_KEY.json'), key)
        data['certificate'] = certificate(packet, key, cfg['law'])
        assert all(data['certificate'][k] for k in ('legal','exact_encrypt','exact_decrypt'))
    write(out, data)
    model.close()


def batch(configs):
    """At most two single-threaded puzzle workers; controller sleeps while waiting."""
    pending, active, records = list(configs), [], []
    try:
        while pending or active:
            while pending and len(active) < 2:
                cfg = pending.pop(0)
                clock('launch_'+cfg['tag'], launch=True)
                assert cfg['cap']+clock('reserve_'+cfg['tag']) < 10700
                cfg['launch_utc'] = utc()
                path = G/'inputs'/(cfg['tag']+'_CONFIG.json')
                write(path, cfg)
                fd = (G/'tmp'/(cfg['tag']+'.log')).open('w')
                args = [sys.executable, '-B', __file__, 'child', str(path)]
                c = subprocess.Popen(args, stdout=fd, stderr=subprocess.STDOUT, cwd=ROOT)
                active.append((c, cfg, fd, time.monotonic()))
                event('CHILDREN', dict(event='launch', pid=c.pid, tag=cfg['tag'], cap=cfg['cap']))
            for c, cfg, fd, beg in active[:]:
                if c.poll() is None and time.monotonic()-beg >= cfg['cap']:
                    c.kill()
                if c.poll() is not None:
                    c.wait()
                    fd.close()
                    elapsed = time.monotonic()-beg
                    event('CHILDREN', dict(event='reap', pid=c.pid, tag=cfg['tag'], returncode=c.returncode,
                                           reaped=True, elapsed_seconds=elapsed))
                    path = G/'outputs'/(cfg['tag']+'.json')
                    data = read(path) if path.exists() else dict(status='NO_OUTPUT')
                    data.update(child_returncode=c.returncode, launch_to_reap_seconds=elapsed,
                                outer_timeout=c.returncode == -9)
                    write(R/(cfg['tag']+'.json'), data)
                    records.append(data)
                    active.remove((c, cfg, fd, beg))
                    print(json.dumps(dict(tag=cfg['tag'], status=data['status'], seconds=elapsed)), flush=True)
            if active:
                time.sleep(0.5)
    finally:
        for c, cfg, fd, beg in active:
            if c.poll() is None:
                c.kill()
            c.wait()
            fd.close()
            event('CHILDREN', dict(event='exception_reap', pid=c.pid, tag=cfg['tag'], reaped=True))
    return records


def brute(packet, law, names):
    n, a = packet['n'], packet['a']
    rs = readers(n, a)
    perms = list(itertools.permutations(range(n)))
    rows = [[p for p in perms if (law == 'free' or sum(r != v for r, v in enumerate(p)) <= int(law[1:]))
             and all((p[r]+1) % n != rs[j] for r in rs)] for j in range(1, a)]
    out = set()
    trials = 0
    for q in [tuple(names)] if names is not None else perms:
        for T in itertools.product(*rows):
            trials += 1
            key = dict(q=list(q), T=[list(range(n))]+[list(p) for p in T])
            # Early reject message-wise; all candidates obey exactly the same law.
            if all(encrypt([pt], key, n, a)[0] == ct for pt, ct in zip(packet['crib'], packet['ciphertext'])):
                out.add(tuple(q)+tuple(v for p in T for v in p))
    return out, trials


def tiny_checks():
    priority()
    rng = random.Random(133000)
    tests = []
    for law in ('free', 'W3'):
        n, a = 5, 3
        rs = readers(n, a)
        T = [list(range(n))]
        for j in range(1, a):
            while True:
                p = list(range(n))
                rng.shuffle(p)
                if (law == 'free' or sum(r != v for r, v in enumerate(p)) <= 3) and all((p[r]+1) % n != rs[j] for r in rs):
                    T.append(p)
                    break
        q = list(range(n))
        rng.shuffle(q)
        key = dict(q=q, T=T)
        text = [[rng.randrange(a) for _ in range(8)] for _ in range(3)]
        ct = encrypt(text, key, n, a)
        assert decrypt(ct, key, n, a) == text
        for supplied in (True, False):
            packet = dict(n=n, a=a, crib=text, ciphertext=ct)
            wanted, trials = brute(packet, law, q if supplied else None)
            model = Model(packet, law, q if supplied else None)
            got = set()
            while model.s.solve():
                found = model.decode_key()
                assert all(certificate(packet, found, law)[k] for k in ('legal','exact_encrypt','exact_decrypt'))
                flat = tuple(found['q'])+tuple(v for p in found['T'][1:] for v in p)
                assert flat not in got
                got.add(flat)
                model.s.add_clause([-v for v in model.key_literals(found)])
            assert got == wanted, (law, supplied, len(got), len(wanted))
            tests.append(dict(n=n, a=a, law=law, names_supplied=supplied, brute_keys=trials,
                              exact_solution_keys=len(got), exact_set_agreement=True, model=model.stats()))
            model.close()
    write(G/'outputs/TINY.json', dict(pass_all=True, tests=tests,
          equivalence='Full raw key sets agree, a stronger check than quotienting unobserved-position relabelings.'))


def stage0():
    clock('stage0_before')
    cfg = dict(tag='TINY', cap=180)
    fd = (G/'tmp/TINY.log').open('w')
    clock('launch_TINY', launch=True)
    c = subprocess.Popen([sys.executable, '-B', __file__, 'tiny'], stdout=fd, stderr=subprocess.STDOUT)
    event('CHILDREN', dict(event='launch', tag='TINY', pid=c.pid, cap=180))
    try:
        rc = c.wait(timeout=180)
    finally:
        if c.poll() is None:
            c.kill()
        c.wait()
        fd.close()
        event('CHILDREN', dict(event='reap', tag='TINY', pid=c.pid, reaped=True, returncode=c.returncode))
    assert rc == 0, (G/'tmp/TINY.log').read_text()
    tiny = read(G/'outputs/TINY.json')
    write(R/'TINY.json', tiny)
    plants = read(ROOT/'results/assignround_1325_20261116/PLANTS_pilot.json')['plants']
    configs = []
    receipts = []
    for p in plants:
        packet = read(ROOT/p['input']['path'])
        answer = read(ROOT/p['answer']['path'])
        assert packet['crib'] == answer['plaintext']
        cert = certificate(packet, answer['key'], p['law'])
        assert all(cert[k] for k in ('legal','exact_encrypt','exact_decrypt'))
        receipts.append(dict(tag=p['tag'], input=pin(ROOT/p['input']['path']),
                             answer=pin(ROOT/p['answer']['path']), roundtrip=cert,
                             planning=estimate(packet, p['law'], True)))
        configs.append(dict(tag='WITNESS_'+p['tag'], packet=p['input']['path'], law=p['law'],
                            names=answer['key']['q'], witness=p['answer']['path'], cap=180))
    checks = batch(configs)
    assert all(p['status'] == 'SAT' and p['child_returncode'] == 0 for p in checks), checks
    write(R/'STAGE0.json', dict(pass_all=True, tiny=tiny, plants=receipts,
          witnesses=checks, choice='CaDiCaL exact SAT: binary deck states avoid cubic label tables.\nPermutation edges plus guarded bit equalities exactly implement every reset/emission/move; no language score.',
          protocol='1325 readers supplied: floor(29*j/27); emit then pull deck[(T[x][r]+1)%29]; T[0]=identity; no-double law; shared reset q.',
          stages_have_separate_time_caps=True))
    clock('checkpoint_stage0')


def stage1():
    clock('stage1_before')
    assert read(R/'STAGE0.json')['pass_all']
    plants = read(ROOT/'results/assignround_1325_20261116/PLANTS_pilot.json')['plants']
    configs = []
    for p in plants:
        answer = read(ROOT/p['answer']['path'])
        configs.append(dict(tag='NAMES_'+p['tag'], packet=p['input']['path'], law=p['law'],
                            names=answer['key']['q'], cap=1200))
    records = batch(configs)
    solved = sum(r['status'] == 'SAT' and all(r['certificate'][k] for k in ('legal','exact_encrypt','exact_decrypt')) for r in records)
    unique_cfg = []
    for cfg, result in zip(configs, sorted(records, key=lambda r: next(i for i, c in enumerate(configs) if c['tag'] == r['tag']))):
        if result['status'] == 'SAT':
            unique_cfg.append(dict(**{k: v for k, v in cfg.items() if k not in ('tag','cap')},
                                   tag='UNIQUE_'+cfg['tag'], cap=600,
                                   block_key='generated/em1330/outputs/'+cfg['tag']+'_KEY.json'))
    uniqueness = batch(unique_cfg)
    write(R/'STAGE1.json', dict(solved=solved, cases=4, passes=solved >= 3, records=records,
                               gate='>=3/4 exact legal nine-message re-encryptions',
                               uniqueness=uniqueness,
                               status='complete' if solved else 'no found key to block'))
    clock('checkpoint_stage1')


if __name__ == '__main__':
    command = sys.argv[1]
    if command == 'child':
        child_solve(sys.argv[2])
    elif command == 'tiny':
        tiny_checks()
    else:
        {'stage0': stage0, 'stage1': stage1}[command]()
