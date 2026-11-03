"""Step 960 owned paths, clocks, accounting and input-only native bridges."""
import os, sys, json, hashlib, datetime, time, subprocess, itertools, math, ctypes as C
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_R = ROOT / 'results/initial_deck_960_20261103'
R = ARCHIVE_R
if os.environ.get('DECK960_REPRO_ID'):
    tag=os.environ['DECK960_REPRO_ID']
    assert len(tag)<=40 and all(c.isalnum() or c=='_' for c in tag), 'BAD_REPRO_ID'
    R=ARCHIVE_R/'generated/reproductions'/tag
    assert os.environ.get('DECK960_REPRO_START_UTC'), 'FRESH_REPRO_CLOCK_REQUIRED'
G = R / 'generated'
START = datetime.datetime.fromisoformat(os.environ.get('DECK960_REPRO_START_UTC','2026-11-03T03:49:20+00:00'))
RULES = ['T1', 'H2', 'H3', 'B3', 'L1', 'B2']
L = [98, 102, 117, 101, 136, 123, 118, 119, 113]
ROUTES = list(itertools.permutations(range(6)))
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS']:
    os.environ[k] = '1'
sys.dont_write_bytecode = True
for p in [R, G, G/'tmp', G/'cache']:
    p.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'), PYTHONDONTWRITEBYTECODE='1')

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False)

def digest(x):
    return hashlib.sha256(canon(x).encode()).hexdigest()

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''):
            h.update(b)
    return h.hexdigest()

def read(p):
    return json.loads(Path(p).read_text())

def write(p, x):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False)+'\n')

def used():
    p = R/'MACHINE.jsonl'
    return sum(json.loads(s)['seconds'] for s in p.read_text().splitlines()) if p.exists() else 0

def clock(stage, **extra):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now-START).total_seconds()
    assert elapsed < 12600, 'AWAKE_CAP'
    status = subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh', 'status'], text=True).strip()
    workers = 2 if ('finished' in status or 'idle' in status or 'no job' in status) else 1
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=elapsed, machine_seconds=used(), slot_status=status, numerical_workers_allowed=workers, **extra)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(canon(row)+'\n')
    print(canon(row), flush=True)
    return workers

def charge(stage, wall, workers=1):
    row = dict(stage=stage, wall_seconds=wall, workers=workers, seconds=wall*workers, total_seconds=used()+wall*workers)
    with (R/'MACHINE.jsonl').open('a') as f:
        f.write(canon(row)+'\n')
    assert row['total_seconds'] <= 9000, '150_MACHINE_MINUTE_CAP'

def arr(xs):
    return (C.c_int*len(xs))(*xs)

def split(xs):
    at = 0
    out = []
    for n in L:
        out.append(list(xs[at:at+n]))
        at += n
    return out

def countwords(labels, A=30):
    return sum(math.comb(A+5-sum(a>b for a,b in zip(ROUTES[r],ROUTES[r][1:])), 6) for r,m,o in labels)

EMIT = C.CFUNCTYPE(None, C.c_void_p, C.c_int, C.c_int, C.c_void_p, C.c_int)
class Engine:
    def __init__(self, path, A, rule):
        self.lib = C.CDLL(str(path))
        P = C.c_void_p
        self.lib.init932.argtypes = [C.c_int,C.c_int]
        self.lib.labels898.argtypes = [P,P,P,P]
        self.lib.expand932.argtypes = [P,C.c_int,C.c_int,P,P]
        self.lib.search932.argtypes = [P,P,C.c_int,P,C.c_int,P,C.c_int,C.c_uint64,C.c_uint64,C.c_double,EMIT,P]
        self.lib.init932(A, RULES.index(rule))
        self.A, self.rule = A, rule
    def labels(self, ct):
        out = (C.c_int*(720*6806*3))()
        st = (C.c_uint64*3)()
        n = self.lib.labels898(arr(sum(ct,[])), None, out, st)
        return [list(out[3*i:3*i+3]) for i in range(n)], list(st)
    def expanded(self, key):
        deck = (C.c_int*83)()
        actions = (C.c_int*(self.A*83))()
        self.lib.expand932(arr(key[:6]), key[6], key[7], deck, actions)
        return list(deck), [list(actions[i*83:(i+1)*83]) for i in range(self.A)]
    def search(self, inp, lo, hi, cap=240):
        hits, errors = [], []
        def emit(w,m,o,p,eq):
            try:
                key = list(C.cast(w,C.POINTER(C.c_int))[:6])+[m,o]
                plain = list(C.cast(p,C.POINTER(C.c_int))[:1027])
                hits.append([key, plain])
            except BaseException as e:
                errors.append(repr(e))
        st = (C.c_uint64*10)()
        t = time.monotonic()
        self.lib.search932(arr(sum(inp['ciphertext'],[])), arr(sum(inp['labels'],[])), len(inp['labels']), arr([-1]*6), inp['A'], None, 0, lo, hi, cap, EMIT(emit), st)
        assert not errors and not st[7] and st[0] == hi-lo, ('FAILED_CONTROL', list(st), errors)
        return dict(lo=lo,hi=hi,stats=list(st),hits=hits,seconds=time.monotonic()-t)

class Independent:
    def __init__(self, path):
        self.lib = C.CDLL(str(path))
        P = C.c_void_p
        self.lib.decode949.argtypes = [C.c_int,C.c_int,P,P,P,P]
        self.lib.encrypt949.argtypes = [C.c_int,C.c_int,P,P,P]
    def decode(self, A, rule, ct, key):
        out, depth = (C.c_int*1027)(), (C.c_int*9)()
        ok = self.lib.decode949(A,RULES.index(rule),arr(sum(ct,[])),arr(key),out,depth)
        return (list(out) if ok else None), list(depth)
    def encrypt(self, A, rule, pt, key):
        out = (C.c_int*1027)()
        self.lib.encrypt949(A,RULES.index(rule),arr(sum(pt,[])),arr(key),out)
        return split(list(out))
