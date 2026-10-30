#!/usr/bin/env python3
"""Step 390 independent finite K0 census. Only stdlib; deterministic, serial."""
import collections, hashlib, itertools, json, math, os, pathlib, sys
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent
WORDS=['00000000','11111111','01010101','00110011','00001111']
N=5

def parity(p): return sum(p[i]>p[j] for i in range(N) for j in range(i+1,N))%2
def legal(p,a): return sorted(p)==list(range(N)) and all(p[b]!=a for b in (0,1))
def keys():
    ps=list(itertools.permutations(range(N)))
    a=[p for p in ps if legal(p,0)]; b=[p for p in ps if legal(p,1)]
    return [(x,y) for x in a for y in b if parity(x)==parity(y)]
def sigma(d,e):
    q=[None]*N
    for x,y in zip(d,e): q[x]=y
    assert sorted(q)==list(range(N))
    return tuple(q)
def typ(q):
    seen=set(); lengths=[]
    for x in range(N):
        if x not in seen:
            y=x; k=0
            while y not in seen: seen.add(y); k+=1; y=q[y]
            lengths.append(k)
    return sorted(lengths)
def gather(k,w,initial=tuple(range(N))):
    assert all(legal(k[a],a) for a in (0,1)) and parity(k[0])==parity(k[1])
    ds=[tuple(initial[k[a][s]] for s in range(N)) for a in (0,1)]
    sig=sigma(*ds); streams=[[],[]]; checks=[]
    for ch in w:
        a=int(ch)
        for j in (0,1): streams[j].append(ds[j][a])
        ds=[tuple(d[k[a][s]] for s in range(N)) for d in ds]
        checks.append(sigma(*ds)==sig)
    return streams, sig, checks
def scatter(k,w,initial=tuple(range(N))):
    assert all(legal(k[a],a) for a in (0,1)) and parity(k[0])==parity(k[1])
    # Inverse location vectors indexed by face, updated by scattering each old location.
    inv=[0]*N
    for s,f in enumerate(initial): inv[f]=s
    loc=[]
    for a in (0,1):
        ki=[k[a].index(s) for s in range(N)]
        loc.append([ki[inv[f]] for f in range(N)])
    def decks(): return [tuple(v.index(s) for s in range(N)) for v in loc]
    sig=sigma(*decks()); out=[[],[]]; checks=[]
    for ch in w:
        a=int(ch)
        for j in (0,1): out[j].append(loc[j].index(a))
        ki=[k[a].index(s) for s in range(N)]
        loc=[[ki[s] for s in v] for v in loc]
        checks.append(sigma(*decks())==sig)
    return out,sig,checks

def mapping(x,y):
    assert len(x)==len(y)
    m={}; inv={}
    for a,b in zip(x,y):
        if (a in m and m[a]!=b) or (b in inv and inv[b]!=a): raise ValueError('not a partial injection')
        m[a]=b; inv[b]=a
    return m

def direct(x,y):
    m=mapping(x,y); lag=next((i+1 for i,(a,b) in enumerate(zip(x,y)) if a==b),len(x)+1)
    cycles=set()
    for start in m:
        path=[]; v=start
        while v in m and v not in path: path.append(v); v=m[v]
        if v in path:
            cycle=path[path.index(v):]
            if len(cycle)>1: cycles.add(tuple(sorted(cycle)))
    return [lag,len(cycles),len({a for a,b in zip(x,y) if a==b})]
def graph(x,y):
    # independently construct outgoing and incoming adjacency and remove open chains.
    out={}; incoming={}
    for a,b in zip(x,y):
        if a in out and out[a]!=b: raise ValueError('outdegree')
        if b in incoming and incoming[b]!=a: raise ValueError('indegree')
        out[a]=b; incoming[b]=a
    remain=set(out)
    for node in list(out):
        if node not in incoming:
            v=node
            while v in remain:
                remain.remove(v); v=out[v]
    cycles=0
    while remain:
        v=next(iter(remain)); length=0
        while v in remain: remain.remove(v); length+=1; v=out[v]
        if length>1: cycles+=1
    return [next((i for i in range(1,len(x)+1) if x[i-1]==y[i-1]),len(x)+1),cycles,len([a for a in out if out[a]==a])]
def digest(b): return hashlib.sha256(b).hexdigest()
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def histogram(rows):
    h={w:[collections.Counter() for _ in range(3)] for w in WORDS}
    for r in rows:
        vals=graph(*r['streams'])
        for i,v in enumerate(vals): h[r['word']][i][str(v)]+=1
    return {w:[dict(sorted(c.items(),key=lambda x:int(x[0]))) for c in h[w]] for w in WORDS}
def tv(a,b):
    na=sum(a.values()); nb=sum(b.values()); assert na==nb and na>0
    return Fraction(sum(abs(a.get(k,0)-b.get(k,0)) for k in set(a)|set(b)),2*na)
def tables(h):
    z=[]
    for i in range(3):
        vals=[(a,b,tv(h[a][i],h[b][i])) for a,b in itertools.combinations(WORDS,2)]
        mx=max(v for _,_,v in vals)
        z.append({'pairs':[{'words':[a,b],'numerator':v.numerator,'denominator':v.denominator} for a,b,v in vals], 'maximum':[mx.numerator,mx.denominator], 'ties':[[a,b] for a,b,v in vals if v==mx]})
    return z

def row(k,w):
    streams,sig,checks=gather(k,w); alt=scatter(k,w)
    assert (streams,sig,checks)==alt and all(checks)
    assert all(all(s[i]!=s[i+1] for i in range(7)) for s in streams)
    assert all(streams[j][0] != j for j in (0,1))
    d=direct(*streams); assert d==graph(*streams)
    # Conjugate full face map and initial state.
    rel=(2,4,1,0,3); rs,ss,cc=gather(k,w,rel)
    assert rs==[[rel[f] for f in s] for s in streams]
    assert all(ss[rel[f]]==rel[sig[f]] for f in range(N)) and cc==checks
    assert direct(*rs)==d
    return {'key':[list(v) for v in k], 'word':w,'streams':streams,'sigma':list(sig),'checks':checks,'stats':d,'cycle_type':typ(sig),'fixed':sum(i==v for i,v in enumerate(sig))}
def encode(rows): return ''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows).encode()
def validate(data,expected_keys,expected_digest=None,expected_hist=None):
    if expected_digest is not None and digest(data)!=expected_digest: raise ValueError('hash')
    rows=[json.loads(line) for line in data.splitlines()]; ks=keys()[:expected_keys]
    if len(rows)!=len(ks)*len(WORDS): raise ValueError('count')
    for r,(k,w) in zip(rows,itertools.product(ks,WORDS)):
        if r!=row(k,w): raise ValueError('physical/key/word mismatch')
    h=histogram(rows)
    if expected_hist is not None and h!=expected_hist: raise ValueError('histogram')
    return rows,h

def branch(status): return {'agreement':'AGREEMENT','discrepancy':'DISCREPANCY','incomplete':'INCOMPLETE'}[status]
def rehearsal():
    fixtures=[([],[],[1,0,0]),([0,1],[1,2],[3,0,0]),([0,1,2],[0,3,2],[1,0,2]),([0,1,2],[1,3,2],[3,0,1]),([0,1],[0,1],[1,0,2]),([0,0],[0,0],[1,0,1]),([0,1],[1,2],[3,0,0]),([0,1],[1,0],[3,1,0]),([0,1,2,3],[1,0,3,2],[5,2,0]),([0,1,0],[1,0,1],[4,1,0])]
    for x,y,v in fixtures: assert direct(x,y)==graph(x,y)==v,(x,y,v,direct(x,y),graph(x,y))
    for f in (direct,graph):
        for x,y in [([0,0],[1,2]),([0,1],[2,2])]:
            try: f(x,y); raise AssertionError('accepted invalid arrow')
            except ValueError: pass
    try: gather(((0,0,1,2,3),(1,2,3,4,0)),WORDS[0]); raise AssertionError('bad action')
    except AssertionError as e:
        if str(e)=='bad action': raise
    k=keys()[0]; rows=[row(k,w) for w in WORDS]; data=encode(rows); h=histogram(rows)
    validate(data,1,digest(data),h)
    def rejected(data2, sha, hist=h):
        try: validate(data2,1,sha,hist)
        except (ValueError,AssertionError,KeyError,IndexError,TypeError): return True
        return False
    def mutate(fn):
        rr=json.loads(json.dumps(rows)); fn(rr); return encode(rr)
    changed=mutate(lambda rr: rr[0]['streams'][0].__setitem__(0,4))
    keychange=mutate(lambda rr: rr[0]['key'][0].reverse())
    wordchange=mutate(lambda rr: rr[0].__setitem__('word',WORDS[1]))
    dup=mutate(lambda rr: rr.__setitem__(1,rr[0]))
    omit=encode(rows[:-1]); badh=json.loads(json.dumps(h)); badh[WORDS[0]][0]['99']=1
    faults={'rehashed_stream':rejected(changed,digest(changed)), 'altered_key':rejected(keychange,digest(keychange)), 'altered_word':rejected(wordchange,digest(wordchange)), 'duplicate':rejected(dup,digest(dup)), 'omission':rejected(omit,digest(omit)), 'histogram':rejected(data,digest(data),badh), 'unrehashed':rejected(changed,digest(data))}
    assert all(faults.values())
    assert tv({'0':2,'1':2},{'0':2,'1':2})==0
    assert tv({'0':2,'1':2},{'0':1,'1':3})==Fraction(1,4)
    assert [branch(x) for x in ('agreement','discrepancy','incomplete')]==['AGREEMENT','DISCREPANCY','INCOMPLETE']
    return {'fixtures':len(fixtures),'faults':faults,'null_tv':'0/1','count_transfer_tv':'1/4','report_branches':['AGREEMENT','DISCREPANCY','INCOMPLETE']}

def run(out,n):
    out.mkdir(parents=True,exist_ok=False)
    ks=keys(); counts={str(p):sum(parity(x)==p for x,y in ks) for p in (0,1)}
    assert len(ks)==2592
    rows=[row(k,w) for k,w in itertools.product(ks[:n],WORDS)]
    data=encode(rows); (out/'streams.jsonl').write_bytes(data)
    rr,h=validate((out/'streams.jsonl').read_bytes(),n,digest(data))
    # Direct sequence reducer separately produces the same complete histograms.
    hd={w:[collections.Counter() for _ in range(3)] for w in WORDS}
    for r in rr:
        for i,v in enumerate(direct(*r['streams'])): hd[r['word']][i][str(v)]+=1
    assert all(dict(hd[w][i])==h[w][i] for w in WORDS for i in range(3))
    witness=next(k for k in ks[:n] if len({tuple(row(k,w)['stats']) for w in WORDS})>1)
    wr=[row(witness,w) for w in WORDS]; allwords=[row(witness,''.join(w))['stats'] for w in itertools.product('01',repeat=8)]
    # S=U0, T0=identity, T1=S^-1 U1.
    s,t=witness; factor=[s.index(t[i]) for i in range(N)]; distance=N-len(typ(factor)); assert parity(factor)==0 and distance<=4
    result={'keys':n,'parity_counts_full':counts,'word_labels':WORDS,'tick_checks':len(rows)*8,'histograms':h,'tvs':tables(h),'witness':{'S':s,'T0':list(range(N)),'T1':factor,'T1_distance':distance,'records':wr,'all_256_ranges':[[min(v[i] for v in allwords),max(v[i] for v in allwords)] for i in range(3)]},'streams_sha256':digest(data)}
    dump(out/'results.json',result)
    # report rendered pre-comparison, and shared by clean regeneration.
    (out/'sealed_report.txt').write_text(render(result))
    dump(out/'manifest.json',{name:digest((out/name).read_bytes()) for name in ('streams.jsonl','results.json','sealed_report.txt')})
    return result

def render(r, status='incomplete'):
    lines=['Verdict: '+branch(status), 'Independent K0 structural census (scientific seal)',f"Domain: {r['keys']} keys; parity counts {r['parity_counts_full']}; five words; {r['tick_checks']} sigma checks."]
    for i,t in enumerate(r['tvs'],1):
        lines.append(f"S{i}: maximum {t['maximum'][0]}/{t['maximum'][1]}, ties {t['ties']}")
        for v in t['pairs']: lines.append(f"  {v['words'][0]} vs {v['words'][1]}: {v['numerator']}/{v['denominator']}")
    lines.append('Witness '+json.dumps(r['witness'],sort_keys=True))
    return '\n'.join(lines)+'\n'
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='rehearsal': dump(P/'REHEARSAL.json',rehearsal())
    elif cmd in ('rehearse_a','rehearse_b','pilot','main','rebuild'): run(P/'generated'/cmd,1 if cmd.startswith('rehearse') else (64 if cmd=='pilot' else 2592))
    else: raise ValueError(cmd)
