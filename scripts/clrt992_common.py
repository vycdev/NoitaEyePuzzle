"""Owned independent puzzle controls and serialization. No production engine imports."""
import datetime
import hashlib
import itertools
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
R = ROOT / 'results/cl_fn_redteam_992_20261104'
G = R / 'generated'
SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')
S981 = SOURCE / 'leading_free_naming_981_20261103/generated'
S984 = SOURCE / 'leading_free_naming_menu_984_20261103/generated'
START = datetime.datetime.fromisoformat('2026-11-04T00:18:32+00:00')
for key in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS']:
    os.environ[key] = '1'
os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
os.environ['TMPDIR'] = str(G / 'tmp')
(G / 'tmp').mkdir(exist_ok=True)

def read(p):
    return json.loads(Path(p).read_text())

def write(p, value):
    Path(p).write_text(json.dumps(value, indent=2, sort_keys=True) + '\n')

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def checkpoint(stage, **kw):
    now = datetime.datetime.now(datetime.timezone.utc)
    status = subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'), 'status'], text=True).strip()
    row = dict(stage=stage, utc=now.isoformat(), awake_seconds=(now-START).total_seconds(), longjob_status=status, **kw)
    with (R/'CLOCK992.jsonl').open('a') as f:
        f.write(json.dumps(row) + '\n')
    print(json.dumps(row), flush=True)
    assert (now-START).total_seconds() < 4*3600, 'AWAKE_TIME_LIMIT'
    return row

def historical(p):
    """Read the old serialized synthetic packet, without reading solver code."""
    tok = iter(Path(p).read_text().split())
    n,a,b,v = [int(next(tok)) for _ in range(4)]
    cap = float(next(tok))
    limit,enum,oldflag,oldfault = [int(next(tok)) for _ in range(4)]
    domains = []
    for _ in range(4):
        domains.append([int(next(tok)) for _ in range(int(next(tok)))])
    q = [int(next(tok)) for _ in range(n)]
    cipher,crib = [],[]
    for _ in range(b):
        length, known = int(next(tok)), int(next(tok))
        cipher.append([int(next(tok)) for _ in range(length)])
        crib.append([int(next(tok)) for _ in range(known)])
    assert list(tok) == []
    return dict(n=n,a=a,cipher=cipher,crib=crib,domains=domains,q=q,cap=cap,limit=limit,enum=enum)

def solve(name, cipher, crib, n=83, a=27, domains=None, q=None, cap=60, limit=100000, enum=0):
    domains = domains if domains is not None else [list(range(a)) for _ in range(4)]
    q = q if q is not None else [-1]*n
    data=[n,a,len(cipher),cap,limit,enum]
    for domain in domains:
        data += [len(domain), *domain]
    data += q
    for c,p in zip(cipher,crib):
        data += [len(c),len(p),*c,*p]
    ip=G/(name+'.in');op=G/(name+'.jsonl')
    ip.write_text(' '.join(map(str,data))+'\n')
    t=time.monotonic()
    with ip.open() as src, op.open('w') as dst:
        subprocess.run([str(G/'engine')],stdin=src,stdout=dst,check=True,timeout=cap+20)
    rows=[json.loads(line) for line in op.read_text().splitlines()]
    summary=rows[-1];assert summary['type']=='summary'
    summary['wall_seconds']=time.monotonic()-t
    summary['name']=name
    summary['input_sha256']=sha(ip);summary['output_sha256']=sha(op)
    with (G/'CALLS992.jsonl').open('a') as f:
        f.write(json.dumps(summary)+'\n')
    return rows[:-1],summary

def replay_old(name,p,**overrides):
    args=historical(p);args.update(overrides)
    return solve(name,**args)

def physical_actions(n,a,keyword):
    """Physical-card destination maps; independently constructed from ranks."""
    readers=list(range(0,3*a,3))
    groups=[readers,[s for s in range(n) if s not in readers]]
    result=[]
    for letter in range(a):
        w=keyword[letter%4]; permutation=list(range(n))
        for group in groups:
            size=len(group)
            if not size: continue
            ranked=sorted(range(size),key=lambda r:((r+letter+3*w)%5,(r+2*w+letter//3)%size))
            for j,rank in enumerate(ranked):
                permutation[group[rank]]=group[ranked[(j+1+letter%3)%size]]
        # Each OLD physical site moves to the inverse of the pull map.
        destination=[None]*n
        for new in range(n):
            destination[permutation[(new+1)%n]]=new
        assert sorted(destination)==list(range(n))
        result.append(destination)
    return result

def encrypt(plaintext,keyword,q,n=83,a=27):
    assert sorted(q)==list(range(n))
    moves=physical_actions(n,a,keyword);out=[]
    for text in plaintext:
        positions=list(q);body=[]
        for letter in text:
            body.append(positions.index(3*letter))
            positions=[moves[letter][site] for site in positions]
        out.append(body)
    return out

def decode(cipher,keyword,q,n=83,a=27):
    assert sorted(q)==list(range(n))
    moves=physical_actions(n,a,keyword);out=[]
    for body in cipher:
        positions=list(q);text=[]
        for label in body:
            site=positions[label]
            assert site%3==0 and site//3<a,'NOT_A_READER'
            letter=site//3;text.append(letter)
            positions=[moves[letter][site] for site in positions]
        out.append(text)
    assert encrypt(out,keyword,q,n,a)==cipher
    return out

def keyset(rows):
    return {(tuple(x['keyword']),tuple(x['q'])) for x in rows}
