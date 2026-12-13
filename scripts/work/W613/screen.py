import csv, hashlib, itertools, json, random, subprocess, sys, time
from pathlib import Path
from collections import Counter
sys.path.insert(0,'scripts')
import corpus

D=Path('results/work/W613')
G=Path('generated/work_W613')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
frames=('body','payload','rows')
def read():
    meta=json.load(open('results/rowlayout_1824_20261126/LAYOUT.json'))['messages']
    msg=corpus.load()
    csvrows=list(csv.DictReader(open('data/derived/trigrams.csv')))
    panels=[]; spans=[]
    for name in corpus.NAMES:
        rec=msg[name]
        rows=rec['rows']
        assert corpus.triangles(rows)==rec['trigrams']
        values=[]; cuts=[]
        for j,(a,b) in enumerate(zip(rows[::2],rows[1::2])):
            start=len(values)
            for i in range((len(a)+len(b))//3):
                c=3*(i//2)
                digits=[b[c+2],b[c+1],a[c+2]] if i%2 else [a[c],a[c+1],b[c]]
                code=''.join(map(str,digits)); v=int(code,5)
                r=csvrows.pop(0)
                assert list(r.values())==[name,str(len(values)),str(j),('up','down')[i%2],code,str(v)]
                values.append(v)
            cuts.append([max(0,start-1),len(values)-1])
        assert cuts==[p['body_interval'] for p in meta[name]['pairs']]
        assert values==rec['values'] and values[1]==66
        panels.append(values[1:]); spans.append(cuts)
    ranks=sorted(set(sum(panels,[])))
    assert not csvrows and len(ranks)==83 and sum(map(len,panels))==1027
    return [[ranks.index(v) for v in p] for p in panels],spans

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W613|{arm}|{i}'.encode()).digest(),'big'))

def clean(p):
    return all(x!=y for x,y in zip(p,p[1:]))

def control(P,arm,i):
    r=rng(arm,i)
    hand=set(r.sample(range(83),41)) if arm=='plant' else None
    while True:
        Q=[]
        for p in P:
            if hand is None:
                tail=p[1:]
                while True:
                    r.shuffle(tail); q=p[:1]+tail
                    if clean(q): break
                assert Counter(p)==Counter(q)
            else:
                q=p[:1]
                while len(q)<len(p):
                    v=r.randrange(83)
                    if v!=q[-1] and (len(q)<2 or len({w in hand for w in [*q[-2:],v]})==2):
                        q.append(v)
            assert clean(q)
            Q.append(q)
        if len(set(sum(Q,[])))==83: break
    if hand is not None: check([[p] for p in Q],''.join(str(int(v in hand)) for v in range(83)),42)
    return Q

def pieces(P,S,f):
    return [[p] if f=='body' else [p[1:]] if f=='payload' else [p[a:b] for a,b in cuts] for p,cuts in zip(P,S)]

def clauses(parts,k=3):
    return [[tuple(p[i:i+k]) for p in panel for i in range(len(p)-k+1)] for panel in parts]

def check(parts,b,cap,k=3):
    assert len(b)==83 and max(Counter(b).values())<=cap
    for panel in parts:
        for p in panel:
            t=''.join(b[v] for v in p)
            assert '0'*k not in t and '1'*k not in t

class Solver:
    def __init__(self):
        self.p=subprocess.Popen([G/'nae'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def __call__(self,E,cap,n=83,lim=0):
        self.p.stdin.write(f'{n} {cap} {len(E)} {lim}\n'+''.join(str(len(e))+' '+' '.join(map(str,e))+'\n' for e in E))
        self.p.stdin.flush()
        nodes,b=self.p.stdout.readline().split()
        if b not in '-?':
            assert len(b)==n and max(Counter(b).values())<=cap
            assert all(len({b[v] for v in e})==2 for e in E)
        return b,int(nodes)

# Independent search: keep a bit mask of possible contributors for each
# unmet colour of each edge. Singleton masks are mandatory.
def verify(E,cap,n=83):
    masks=set(sum(1<<v for v in set(e)) for e in E)
    def go(a,b):
        nonlocal nodes
        nodes+=1
        while True:
            if a&b or max(bin(a).count('1'),bin(b).count('1'))>cap: return
            A={m&~b for m in masks if not m&a}
            B={m&~a for m in masks if not m&b}
            if 0 in A or 0 in B: return
            if not A and not B:
                s=['1' if (1<<v)&b else '0' if (1<<v)&a else '.' for v in range(n)]
                for v in range(n):
                    if s[v]=='.': s[v]='0' if s.count('0')<cap else '1'
                return ''.join(s)
            aa=sum(v for v in A if not v&(v-1))
            bb=sum(v for v in B if not v&(v-1))
            if not (aa|bb): break
            a|=aa; b|=bb
        weights=Counter()
        for m in A|B:
            w=8 if not ((m&(m-1)) & ((m&(m-1))-1)) else 1
            while m:
                weights[m&-m]+=w; m&=m-1
        v=max(weights,key=weights.get)
        return go(a|v,b) or go(a,b|v)
    nodes=0
    return go(1,0) or '-',nodes

def tiny(s):
    out=Counter()
    for i in range(400):
        r=rng('tiny',i); n=r.randrange(2,11)
        E=[tuple(r.choices(range(n),k=3)) for _ in range(r.randrange(2*n+1))]
        for cap in (n,(n+1)//2):
            ok=any(max(Counter(x).values())<=cap and all(len({x[v] for v in e})==2 for e in E)
                   for x in itertools.product('01',repeat=n))
            assert (s(E,cap,n)[0]!='-')==ok==(verify(E,cap,n)[0]!='-')
            out[str(ok)]+=1
    return out

def main():
    t=time.monotonic(); s=Solver(); result={'tiny':tiny(s),'eye':{},'control':{}}
    P,S=read()
    for arm,count in [('N',99),('plant',24),('eye',1)]:
        rates=Counter(); logs=[]
        for i in range(count):
            Q=P if arm=='eye' else control(P,arm,i)
            row=[]
            for f in frames:
                parts=pieces(Q,S,f); by=clauses(parts)
                for cap in (83,42):
                    key=f+str(cap)
                    b,nodes=s(sum(by,[]),cap)
                    row.append([nodes,b!='-'])
                    rates[key]+=int(b!='-')
                    if b!='-': check(parts,b,cap)
                    if arm=='plant': assert b!='-'
                    if arm!='eye': continue
                    rec=dict(windows=list(map(len,by)),unique=len(set(tuple(sorted(set(e))) for e in sum(by,[]))),nodes=nodes)
                    if b=='-':
                        core=list(range(9))
                        def sub(indices): return sum([by[j] for j in indices],[])
                        for j in range(9):
                            trial=[v for v in core if v!=j]
                            if s(sub(trial),cap)[0]=='-': core=trial
                        rec['core']=[names[j] for j in core]
                        rec['replay']=[]
                        for j in [None]+core:
                            ix=[v for v in core if v!=j]
                            z,c=verify(sub(ix),cap)
                            assert (z=='-')==(j is None)
                            if z!='-': check([parts[v] for v in ix],z,cap)
                            rec['replay'].append(c)
                    else:
                        forced=[]
                        for a,d in itertools.combinations(range(83),2):
                            # Equality via a common opposite dummy; balance dummy by its complement.
                            same=b[a]==b[d]
                            extra=[(a,d)] if same else [(a,83),(d,83),(83,84)]
                            if s(sum(by,[])+extra,cap+(not same),83+2*(not same))[0]=='-':
                                forced.append([a,d,int(not same)])
                        rec['forced']=forced
                    result['eye'][key]=rec; print(key,rec,flush=True)
            logs.append(row)
        print(arm,rates,flush=True)
        if arm!='eye': result['control'][arm]=dict(fits=rates,rows=logs)
    result['seconds']=time.monotonic()-t
    (D/'screen.json').write_text(json.dumps(result)+'\n')
    print(result['tiny'],result['seconds'])
if __name__=='__main__': main()
