"""LAWPLACE2 puzzle calibration; reuse frozen1329 definitions without old writes."""
import os
import sys
sys.dont_write_bytecode = True
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
              'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
              'RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_name] = '1'
import ast
import functools
import datetime as dt
import hashlib
import json
import random
import shutil
import time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/lp1331'
R = ROOT/'results/lawplace2_1331_20261116'
OLD_G = ROOT/'generated/lp1329'
OLD_R = ROOT/'results/lawplace_1329_20261116'
START = dt.datetime.fromisoformat('2026-11-16T17:22:00+00:00')
for _p in (G/'tmp',G/'cache',G/'packets',G/'metrics',G/'books',R):
    _p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')

def read(p):
    return json.loads(Path(p).read_text())

def write(p,obj):
    Path(p).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')

def pin(p):
    p = Path(p)
    b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def dump(name,obj):
    write(R/(name+'.json'),obj)

def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def clock(stage,**details):
    elapsed = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    row = dict(stage=stage,utc=utc(),charged_awake_seconds=elapsed,
               free_bytes=shutil.disk_usage(ROOT).free,**details)
    with (R/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed < 7200, 'TWO_HOUR_LIMIT'
    assert row['free_bytes'] > 6*1024**3, 'DISK_FLOOR'
    return row

def load_1329():
    """Execute unchanged definitions; omit only old directory/environment writes."""
    path = ROOT/'scripts/lp1329_common.py'
    tree = ast.parse(path.read_text())
    nodes = []
    for node in tree.body:
        if isinstance(node,ast.For) and ast.unparse(node.target)=='path':
            continue
        if isinstance(node,ast.Expr) and ("write_text" in ast.unparse(node) or
                                          ast.unparse(node).startswith('os.environ.update')):
            continue
        nodes.append(node)
    ns = dict(__file__=str(path),__name__='lp1329_readonly')
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns

OLD = load_1329()
LAWS,LANGS,STATS = OLD['LAWS'],OLD['LANGS'],OLD['STATS']
statistic,accept = OLD['statistic'],OLD['accept']

def intervals(rows,quantiles=(.005,.995)):
    return {law:{lang:{s:np.quantile([r[s] for r in rows
        if r['law']==law and r['language']==lang],quantiles,method='linear').tolist()
        for s in STATS} for lang in LANGS} for law in LAWS}

def calibration_rows():
    return [dict(law=law,language=lang,**r) for law in LAWS for lang in LANGS
            for r in read(OLD_G/'metrics'/f'cal_{lang}_{law}.json')]

def outside(v,rectangle):
    return {s:dict(value=v[s],interval=rectangle[s],
        direction='below' if v[s]<rectangle[s][0] else 'above',
        distance=rectangle[s][0]-v[s] if v[s]<rectangle[s][0] else v[s]-rectangle[s][1])
        for s in STATS if not rectangle[s][0]<=v[s]<=rectangle[s][1]}

def seed_for(phase,lang,law,index):
    return 1331000000000+phase*10**9+LANGS.index(lang)*10**8+LAWS.index(law)*10**6+index

def normalize_body(path):
    import re,unicodedata
    s = unicodedata.normalize('NFKD',Path(path).read_text().lower())
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub('[^a-z]+',' ',s).strip()
    return [26 if c==' ' else ord(c)-97 for c in s]

def corpus(books):
    return _corpus(json.dumps(books,sort_keys=True))

@functools.lru_cache(None)
def _corpus(serialized):
    books = json.loads(serialized)
    out = {lang:[] for lang in LANGS}
    for b in books:
        assert pin(ROOT/b['body']['path'])==b['body']
        body = normalize_body(ROOT/b['body']['path'])
        assert len(body)>5000
        out[b['language']].append((b['id'],body))
    return out

def plant(lang,law,seed,index,books):
    """Only book routing changes; the1329 plant, source and key samplers are exact."""
    ns = OLD.copy()
    bank = corpus(books)
    # Frozen1329 plant selects index%2: route one selected book into both slots.
    selected = bank[lang][index%len(bank[lang])]
    ns['corpora'] = lambda phase: {lang:[selected,selected]}
    OLD['defs'](ROOT/'scripts/lp1329_common.py',{'plant'},ns)
    return ns['plant'](lang,law,seed,index,'lawplace2')

def verify():
    p = read(R/'PROTOCOL.json')
    assert pin(R/'PROTOCOL.json')==read(R/'PROTOCOL_SEAL.json')['protocol']
    for q in p['pins']:
        assert pin(ROOT/q['path'])==q
    return p
