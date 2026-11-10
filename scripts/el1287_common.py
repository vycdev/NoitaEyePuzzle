"""EDITLINK: copied-run measurements for the Noita puzzle; never a decoder."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/el1287'; R=ROOT/'results/editlink_1287_20261111'
START=dt.datetime.fromisoformat('2026-11-10T22:57:06+00:00')
for p in (G/'tmp',G/'cache',G/'books',G/'plants',R): p.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; N=83; A=27
READERS=list(range(0,81,3)); OFF=[sum(L[:b]) for b in range(9)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
# Retain original1279 law indices/key seeds; append the requested W16 companion.
LAWS=['L1249','W4','W8','C0nd','W16']; TEST_LAWS=['L1249','W8','W16','C0nd']
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(stage,round(elapsed,2),kw,flush=True)
    assert elapsed<10800,'THREE_HOUR_LIMIT'
    return row
def defs(path,names,ns):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/eg1279_common.py',{'inverse','compose','Union','partition','Hit','discover'},globals())
exec(compile((ROOT/'scripts/eg1279_priors.py').read_text(),'eg1279_priors.py','exec'))
PAIRS=[(i,j,opening(i,j)) for i in range(9) for j in range(i+1,9)]
def geometry():return read(ROOT/'results/eyegeom_1279_20261110/EYE_GEOMETRY.json')
defs(ROOT/'scripts/eg1279_generator.py',{'corpora','tree_source','source','validate_key','packet','roundtrip'},globals())
defs(ROOT/'scripts/ed1286_common.py',{'intervals','partition_lookup','arrows','measure','sample','spread'},globals())
def amap(x,y):
    f={};v={}
    for a,b in zip(x,y):
        if a in f and f[a]!=b or b in v and v[b]!=a:return None
        f[a]=b;v[b]=a
    return f
def drift(f,g):
    """Exact minimum Hamming distance of two permutation completions.

    In the union of two coloured matchings, every nontrivial component has
    all its domain/target vertices changed. Fill missing half-edges by joining
    open components. It needs max(number of domains,number of targets) cards;
    isolated one-colour/equal edges can agree. Checked against all S4 pairs.
    """
    fi={v:k for k,v in f.items()};gi={v:k for k,v in g.items()}
    domains=set();targets=set()
    for a,b in f.items():
        if a in g and g[a]!=b or b in gi and gi[b]!=a:domains.add(a);targets.add(b)
    for a,b in g.items():
        if a in f and f[a]!=b or b in fi and fi[b]!=a:domains.add(a);targets.add(b)
    return max(len(domains),len(targets)),sorted(domains),sorted(targets)
FIELDS='i j s e t u gap k0 k1 new common agree drift rich0 rich1'.split()
class Candidate(ctypes.Structure):_fields_=[(k,ctypes.c_int) for k in FIELDS]+[('repeat_llr',ctypes.c_double)]
_lib=None
def candidates(ct,minside=6,maxgap=4,minagree=2,n=83,openings=True):
    global _lib
    if _lib is None:
        _lib=ctypes.CDLL(str(G/'link.dylib'))
        _lib.links.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.POINTER(Candidate),ctypes.c_int]
        _lib.links.restype=ctypes.c_int
    lens=list(map(len,ct));assert all(x!=y for row in ct for x,y in zip(row,row[1:])), 'NO_DOUBLES'
    cap=500000;out=(Candidate*cap)()
    nn=_lib.links((ctypes.c_int*sum(lens))(*sum(ct,[])),(ctypes.c_int*len(lens))(*lens),len(lens),n,minside,maxgap,minagree,int(not openings),out,cap)
    assert 0<=nn<cap,('ENUMERATOR_CAP',nn)
    return [dict(**{k:getattr(z,k) for k in FIELDS},repeat_llr=z.repeat_llr) for z in out[:nn]]
def scored(rows,d,m,threshold,maxgap=2):
    out=[]
    for z in rows:
        if z['gap']>maxgap or not 0<z['drift']<=d or min(z['k0'],z['k1'])<m:continue
        p=1-d/N
        score=z['repeat_llr']+z['agree']*math.log(p*N)+(z['common']-z['agree'])*math.log((1-p)*N/(N-1))
        if score>=threshold:out.append(dict(z,score=score,d_cap=d))
    # One link per overlapping same-alignment evidence footprint, chosen by
    # score; packet-level references retain dependencies across alignments.
    out.sort(key=lambda z:(-z['score'],-(z['e']-z['s']+z['u']-z['t']),z['i'],z['j'],z['s'],z['t'],z['gap']))
    kept=[]
    for z in out:
        if any((z['i'],z['j'],z['t']-z['s'])==(q['i'],q['j'],q['t']-q['s']) and max(z['s'],q['s'])<min(z['u']-(z['t']-z['s']),q['u']-(q['t']-q['s'])) for q in kept):continue
        kept.append(z)
    return kept
def link_windows(links):
    ws=[]
    for q in links:
        delta=q['t']-q['s']
        for s,e in ((q['s'],q['e']),(q['e']+q['gap'],q['u']-delta)):
            ws.append(dict(i=q['i'],j=q['j'],s=s,t=s+delta,n=e-s,id=len(ws)))
    return ws
def recall(ws,union=True):
    parents=geometry()['S3']['windows'];found=[]
    for p in parents:
        if not union:
            if any((w['i'],w['j'],w['t']-w['s'])==(p['i'],p['j'],p['t']-p['s']) and min(w['s']+w['n'],p['s']+p['n'])-max(w['s'],p['s'])>=24 for w in ws):found.append(p['id'])
            continue
        # Same1279 >=24-cell overlap. Linked segments contribute their UNION,
        # excluding the gap; this does not pretend edited cells are copies.
        cells=set()
        for w in ws:
            if (w['i'],w['j'],w['t']-w['s'])==(p['i'],p['j'],p['t']-p['s']):cells.update(range(max(w['s'],p['s']),min(w['s']+w['n'],p['s']+p['n'])))
        if len(cells)>=24:found.append(p['id'])
    return found
def truth_link(q,pt):
    for w in link_windows([q]):
        if any(pt[w['i']][w['s']+k]!=pt[w['j']][w['t']+k] for k in range(w['n'])):return False
    delta=q['t']-q['s']
    return any(pt[q['i']][t]!=pt[q['j']][t+delta] for t in range(q['e'],q['e']+q['gap']))
def metrics(ct,base,links,pt=None):
    ext=link_windows(links);ws=[dict(w,id=k) for k,w in enumerate(base+ext)]
    cards=set()
    for w in ext:
        for k in range(w['n']):cards.add((w['i'],w['j'],w['t']-w['s'],ct[w['i']][w['s']+k],ct[w['j']][w['t']+k]))
    found=set(recall(base,False))|set(recall(ext))
    out=dict(links=len(links),linked_direct_arrows=len(cards),baseline_found=len(recall(base,False)),linked_found=len(found),spurious=sum(not truth_link(q,pt) for q in links) if pt else None)
    out['baseline_spurious_windows']=sum(any(pt[w['i']][w['s']+k]!=pt[w['j']][w['t']+k] for k in range(w['n'])) for w in base) if pt else None
    parents=geometry()['S3']['windows']
    out['baseline_extra_windows']=sum(not any((w['i'],w['j'],w['t']-w['s'])==(p['i'],p['j'],p['t']-p['s']) and min(w['s']+w['n'],p['s']+p['n'])-max(w['s'],p['s'])>=24 for p in parents) for w in base)
    # EDITDRIFT detected mode: only accepted local pre/post pairs, not a
    # global assertion that all overlapping candidate copies can coexist.
    pairs=[]
    for q in links:
        a,b=link_windows([q]);f=arrows(ct,a);g=arrows(ct,b);common=sorted(set(f)&set(g))
        pairs.append(dict(arrows=[[x,f[x],g[x]] for x in common],cards=len(common),agreements=sum(f[x]==g[x] for x in common),gap=q['gap']))
    bits=[int(a==b) for p in pairs if p['gap']<=2 for _,a,b in p['arrows']]
    out.update(agreement_cards=len(bits),agreements=sum(bits),agreement=sum(bits)/len(bits) if bits else None)
    return out,bits
def null_shuffle(ct,seed):
    """Frequency/no-double matched; preserve opening-prefix cells exactly."""
    rng=random.Random(seed);cut=[0]*len(ct)
    for i in range(len(ct)):
        for j in range(i+1,len(ct)):
            c=lcp(ct[i],ct[j]);cut[i]=max(cut[i],c);cut[j]=max(cut[j],c)
    out=[r[:] for r in ct]
    for i,row in enumerate(out):
        # Symmetric legal transposition chain; finite mixing, not a claim of
        # independent uniform sampling from all constrained permutations.
        for _ in range(100*len(row)):
            a=rng.randrange(cut[i],len(row));b=rng.randrange(cut[i],len(row))
            row[a],row[b]=row[b],row[a]
            if any(0<=t<len(row)-1 and row[t]==row[t+1] for t in (a-1,a,b-1,b)):row[a],row[b]=row[b],row[a]
        assert collections.Counter(row)==collections.Counter(ct[i]);assert all(a!=b for a,b in zip(row,row[1:]))
    return out
def wrong_offset(rows):
    planted={(w['i'],w['j'],w['t']-w['s']) for w in geometry()['S3']['windows']}
    return [q for q in rows if (q['i'],q['j'],q['t']-q['s']) not in planted and q['t']!=q['s']]
