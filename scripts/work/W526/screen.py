"""Run from repository root with python3 -B scripts/work/W526/screen.py."""
import csv, hashlib, json, random, sys, time
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import corpus

OUT = Path('results/work/W526')
LAYOUT = Path('results/rowlayout_1824_20261126/LAYOUT.json')
LABELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
MID = 'SAUNASYSTEMON'
HEAD = 'ONGELMAT'
END = HEAD[:-1]
MODES = ('literal','initial')

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W526|{arm}|{i}'.encode()).digest(),'big'))

def load():
    data = corpus.load()
    layout = json.loads(LAYOUT.read_text())['messages']
    bodies, starts = {}, {}
    with open('data/derived/trigrams.csv') as f:
        rows = csv.reader(f)
        next(rows)
        for label,name,n in zip(LABELS,corpus.NAMES,[98,102,117,101,136,123,118,119,113]):
            m,l = data[name],layout[name]
            tr = corpus.triangles(m['rows'])
            assert tr==m['trigrams'] and m['values']==[x['value'] for x in tr]
            assert l['row_widths']==list(map(len,m['rows']))
            assert l['full_glyphs']==len(tr)==n+1==l['body_glyphs']+1
            for x in tr:
                assert next(rows)==[name,str(x['index']),str(x['row_pair']),x['type'],
                                    ''.join(map(str,x['digits'])),str(x['value'])]
            cuts = [0]
            for i,p in enumerate(l['pairs']):
                end = cuts[-1]+sum(x['row_pair']==i for x in tr)
                assert p['rows']==[2*i,2*i+1] and p['full_interval']==[cuts[-1],end]
                assert p['body_interval']==[max(0,cuts[-1]-1),end-1]
                cuts.append(end)
            assert cuts[-1]==n+1
            starts[label] = cuts[1]-1
            b = m['values'][1:]
            assert b[0]==66 and clean(b)
            bodies[label]=b
        assert next(rows,None) is None
    chart = sorted(set().union(*bodies.values()))
    assert len(chart)==83
    return {k:[chart.index(v) for v in b] for k,b in bodies.items()}, starts

def clean(b):
    return all(x!=y for x,y in zip(b,b[1:]))

def tokens(mode,middle=MID,last=END):
    words = (HEAD,middle[:5],middle[5:11],middle[11:],last)
    return [(x,mode=='initial' and i==0) for w in words for i,x in enumerate(w)]

def conflict(t,w):
    f,g = {},{}
    for i,(a,b) in enumerate(zip(t,w)):
        j = f.setdefault(a,i)
        if w[j]!=b:
            return [j,i,'split']
        j = g.setdefault(b,i)
        if t[j]!=a:
            return [j,i,'merge']

def trial(t,w):
    assert len(w)==len(t)==28
    err = conflict(t,w)
    bound = sum(x in t[:8] for x in t[8:])
    forecast = sum(x in t[:8] for x in t[21:])
    return (bound if not err and forecast>=5 else 0),err

def search(bodies,starts,middle=MID,detail=None):
    hits = []
    patterns = [tokens(m,middle) for m in MODES]
    for k,b in bodies.items():
        best = 0
        for s in (9,starts[k]):
            w = b[1:9]+b[s:s+20]
            for m,t in zip(MODES,patterns):
                score,err = trial(t,w)
                best = max(best,score)
                if detail is not None:
                    clocks = list(range(1,9))+list(range(s,s+20))
                    detail.append(dict(panel=k,start=s,mode=m,score=score,
                        stem_clocks=[i+1 for i in range(7) if w[i]==w[21+i]],
                        first=None if not err else [clocks[err[0]],clocks[err[1]],err[2]],
                        heading_ok=not conflict(t[:8],w[:8]),
                        prefix_ok=not conflict(t[:21],w[:21])))
        if best:
            hits.append(best)
    return len(hits),sum(hits)

def controls(bodies,starts):
    counts=Counter()
    for k,b in bodies.items():
        for s in (9,starts[k]):
            for mode in MODES:
                r=rng('plant',counts['positive'])
                t=tokens(mode)
                alphabet=list(range(83))
                alphabet.remove(b[0])
                r.shuffle(alphabet)
                code=dict(zip(dict.fromkeys(t),alphabet))
                w=[code[x] for x in t]
                p=[b[0]]
                for i in range(1,len(b)):
                    if i<=8:
                        x=w[i-1]
                    elif s<=i<s+20:
                        x=w[8+i-s]
                    else:
                        x=r.choice([v for v in alphabet if v!=p[-1] and v!=w[8]])
                    p.append(x)
                assert clean(p) and p[1:9]+p[s:s+20]==w
                expected=15
                assert trial(t,w)==(expected,None)
                assert search({k:p},starts)==(1,expected)
                counts['positive']+=1
                for name,tt,ww in [('altered',tokens(mode,last='ONGELME'),w),
                                   ('middle',t,w[:12]+[alphabet[-1]]+w[13:]),
                                   ('merge',t,[w[1] if x==w[2] else x for x in w])]:
                    assert trial(tt,ww)[0]==0
                    counts[name]+=1
    return counts

def null(bodies,arm,i):
    r=rng(arm,i)
    if arm=='T':
        a=list(MID)
        r.shuffle(a)
        return bodies,''.join(a),0
    out={}
    attempts=0
    for k,b in bodies.items():
        while True:
            a=b[1:]
            r.shuffle(a)
            attempts+=1
            p=b[:1]+a
            if clean(p):
                out[k]=p
                break
    return out,MID,attempts

def main():
    start=time.monotonic()
    b,s=load()
    result=dict(starts=s,controls=controls(b,s),trials=[])
    observed=search(b,s,detail=result['trials'])
    result['score']=observed
    for arm in 'NT':
        hist=Counter()
        attempts=0
        digest=hashlib.sha256()
        for i in range(999):
            x,t,n=null(b,arm,i)
            attempts+=n
            score=search(x,s,t)
            digest.update(bytes(sum(x.values(),[]))+t.encode()+bytes(score))
            hist[score]+=1
        tail=(1+sum(v for k,v in hist.items() if k>=observed))/1000
        result[arm]=dict(hist={str(k):v for k,v in hist.items()},tail=tail,
                         attempts=attempts,sha256=digest.hexdigest())
    result['seconds']=time.monotonic()-start
    (OUT/'primary.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='trials'})
    print(Counter((a['heading_ok'],a['prefix_ok'],len(a['stem_clocks'])) for a in result['trials']))

if __name__=='__main__':
    main()
