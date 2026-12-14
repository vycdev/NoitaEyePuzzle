"""Finite provenance tests, with no game or saved data required."""
import csv
import hashlib
import json
import subprocess
import time
import zlib
from pathlib import Path
import numpy as np
from count import A, S, P, INV, native, save

XOR = 0x0e4bc7e0
EXAMPLES = Path('results/eye_placement_trace_20261025/EXAMPLE_LOCATIONS.csv')
WIKI = Path('results/rng_seeded_decks_20261024/WIKI_COORDINATES.json')
BUILDS = {4279396,4258732,4293634,4279315,4246174,4709555,5291361,5754433,
          5875997,5886923,6590931,13987331,14220662,13451050,10656369,15345724,
          15345458,17130612,17129670}
with EXAMPLES.open() as f:
    rows = list(csv.DictReader(f))
SPECIAL = BUILDS | {XOR,881100,20190924,20201015,20250125} | {int(row['seed']) for row in rows}
WORLDS = sorted(set(range(10000)) | SPECIAL)
PAIRS = sorted({(int(row['x']),int(row['y'])) for row in rows} |
               set(map(tuple,json.loads(WIKI.read_text())['pairs'])) |
               {(0,0),(53296,16960),(70,48),(17920,0),(-17920,0),(1,2)})
PRE = {S*pow(A,-k,P)%P:k for k in range(10)}


def rewind():
    # Sequential inverse followed by independent forward multiplication at
    # every offset (including the join at the target). Check order of A.
    assert pow(A,P-1,P)==1 and (2*3**2*7*11*31*151*331)==P-1
    assert all(pow(A,(P-1)//q,P)!=1 for q in (2,3,7,11,31,151,331))
    n = 10_000_000
    v = np.empty(n+1, dtype='<i8')
    v[0] = x = S
    for i in range(1,n+1):
        x = (x*INV)%P
        v[i] = x
    for i in range(0,n,100000):
        assert np.array_equal(v[i:i+100000],(A*v[i+1:i+100001])%P)
    def extract(mask):
        return [[int(i),int(v[i])] for i in np.flatnonzero(mask)]
    powers = {2**b+d for b in range(32) for d in (-1,0,1)}
    meaningful = SPECIAL | {A,48271,0x93262e6f,1027,83,101,70,48}
    tiny = extract(v<=10000)
    assert all(pow(A,i,P)*x%P==S for i,x in tiny)
    return dict(inverse=INV,first_ten_states=v[:10].tolist(),steps=n,
        sha256_i64le=hashlib.sha256(v).hexdigest(),
        minimum=[int(np.argmin(v)),int(min(v))],at_most_10000=tiny,
        power_neighborhood=extract(np.isin(v,list(powers))),
        special=extract(np.isin(v,list(meaningful))),
        expected_small_if_random_start=10000*n/(P-1))


def javascript(worlds, positions):
    data = json.dumps(dict(worlds=worlds,positions=positions)).encode()
    return np.frombuffer(subprocess.check_output(
        ['node','scripts/work/W671/port.mjs','coordinates'],input=data),
        dtype='<u4').reshape(len(worlds),len(positions))


def controls():
    checks = json.loads(Path('results/native_rng_source_20261016/CONTROL.json').read_text())['checks']
    cs = [r for r in checks if r['kind']=='published_draws']
    js = javascript([c['ws'] for c in cs],[[c['x'],c['y']] for c in cs])
    out=[]
    for i,c in enumerate(cs):
        r=native.NativeRng(c['ws'],c['x'],c['y'])
        state=int(js[i,i])
        pairs=[(1,100),(1,1000),(0,100000),(0,1000)]
        theirs = [a+(b-a+1)*(state*pow(A,k,P)%P)//P for k,(a,b) in enumerate(pairs,1)]
        ours = [r.draw(a,b) for a,b in pairs]
        assert ours==c['expected']
        out.append(dict(ws=c['ws'],x=c['x'],y=c['y'],expected=ours,
                        telescope=theirs,agree=ours==theirs))
    return out


def coordinates():
    a = javascript(WORLDS,PAIRS)
    b = np.array([[native.seed_state(w,x,y) for x,y in PAIRS] for w in WORLDS],dtype='<u4')
    hits = []
    audit = {}
    for port,states in [('Telescope',a),('native_port',b)]:
        audit[port] = dict(sha256_u32le=hashlib.sha256(states).hexdigest(),
                           distinct=int(np.unique(states).size))
        for r,c in np.argwhere(np.isin(states,list(PRE))):
            s=int(states[r,c])
            assert s*pow(A,PRE[s],P)%P==S
            hits.append([port,WORLDS[r],PAIRS[c],s,PRE[s]])
    return dict(special_worlds=sorted(SPECIAL),world_count=len(WORLDS),
          positions=PAIRS,per_port=a.size,port_disagreement=int((a!=b).sum()),
          audit=audit,hits=hits,expected_hits_upper_if_random_target=2*a.size*10/(P-1))


def simple_seeds():
    # World values raw, after halving, with and without native placement XOR.
    checks = []
    for ws in WORLDS:
        for x in (ws,ws^XOR):
            s = x//2 if x>=P else x
            checks.extend([(ws,x,'raw',x),(ws,x,'bounded',s),(ws,x,'initialized',native.step(s))])
    return dict(checked=len(checks),hits=[(w,x,k,s,PRE[s]) for w,x,k,s in checks if s in PRE])


def hashes():
    entries = []
    for base in ('noita','nolla','nolla games','eye','eyes','eye messages','silmä','silmät','sampo'):
        for word in (base,base.upper(),base.title()):
            data = word.encode()
            f,d,j = 2166136261,5381,0
            for b in data:
                f = ((f^b)*16777619)&0xffffffff
                d = (d*33+b)&0xffffffff
                j = (j*31+b)&0xffffffff
            for name,h in [('crc32',zlib.crc32(data)),('fnv1a',f),('djb2',d),('31',j)]:
                entries.extend([(word,name,x) for x in (h,h&P,h%P)])
    return dict(checked=len(entries),distinct=len({e[-1] for e in entries}),
        hits=[(w,k,x,PRE[x]) for w,k,x in entries if x in PRE])


if __name__=='__main__':
    start=time.monotonic()
    report=dict(rewind=rewind(),controls=controls(),coordinates=coordinates(),
                world_checks=simple_seeds(),hashes=hashes())
    report['elapsed_s']=time.monotonic()-start
    save('provenance.json',report)
    for k,v in report.items():
        if k=='coordinates': v={x:y for x,y in v.items() if x!='positions'}
        if k=='controls': v=sum(x['agree'] for x in v)
        print(k,v)
