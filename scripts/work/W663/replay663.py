"""Reproduce the primary trial from CSV only, using last visits of random walks."""
from collections import Counter
import csv, json, hashlib, random, math, time
from pathlib import Path
from fractions import Fraction

P=Path('results/work/W663')


def rand(law,i):
    return random.Random(int(hashlib.sha256(('W663|%s|%d'%(law,i)).encode()).hexdigest(),16))


def read():
    raw={}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                k=r['message'].upper()
                raw.setdefault(k[0]+k[-1],[]).append(int(r['digits_base5'],5))
    values=sorted(set(v for row in raw.values() for v in row))
    assert len(values)==83 and list(raw)=='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
    masked={p:[j<24 for j in range(len(s))] for p,s in raw.items()}
    for row in json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())['rows']:
        for p,(i,j) in zip(row['bodies'],row['coordinates']):
            masked[p][i:j]=[True]*(j-i)
    result=[]
    spans=[]
    for p,s in raw.items():
        t=[values.index(v) for v in s]
        assert t[0]==66
        ids=[j for j in range(len(t)) if not masked[p][j]]
        first=[i for i in ids if i-1 not in ids]
        ends=[i+1 for i in ids if i+1 not in ids]
        assert 5*max(Counter(t[j] for j in ids).values())<=len(ids)
        result.append((t,ids,list(zip(first,ends))))
        spans.extend([p,a,b] for a,b in zip(first,ends))
    assert spans==[r['span'] for r in json.loads((P/'census.json').read_text())['rows']]
    return result


def base(panels,law,i):
    g=rand(law,i)
    packet=[]
    for t,ids,bounds in panels:
        y=list(t)
        if law!='eye':
            while True:
                positions=list(ids)
                mix(positions,g)
                for j,k in zip(ids,positions): y[j]=t[k]
                if all(y[j-1]!=y[j] for j in range(1,len(y))):break
        packet.extend(y[a:b] for a,b in bounds)
    return packet


def mix(row,g):
    for n in range(len(row),1,-1):
        j=g.randrange(n)
        row[n-1],row[j]=row[j],row[n-1]


class Walk:
    def __init__(self,s):
        self.by={}
        self.s=s
        for j in range(len(s)-1):self.by.setdefault(s[j],[]).append(j)
        self.order=sorted(self.by)
        self.edges=sorted(zip(s,s[1:]))

    def draw(self,g):
        t=self.s
        last={}
        ready={t[-1]}
        for u in self.order:
            if u in ready:continue
            v=u
            while v not in ready:
                moves=self.by[v]
                j=moves[g.randrange(len(moves))]
                last[v]=j
                v=t[j+1]
            # Follow last visits, ignoring departures from erased cycles.
            while u not in ready:
                ready.add(u)
                u=t[last[u]+1]
        q={}
        for u,ids in self.by.items():
            row=[j for j in ids if u==t[-1] or j!=last[u]]
            mix(row,g)
            row.reverse()
            if u!=t[-1]:row.append(last[u])
            q[u]=iter(row)
        seq=[t[0]]
        for _ in range(len(t)-1):seq.append(t[1+next(q[seq[-1]])])
        assert seq[-1]==t[-1] and sorted(zip(seq,seq[1:]))==self.edges
        return seq


def evaluate(packet):
    parts=[]
    gaps=0
    score=Fraction(0)
    for s in packet:
        locations={}
        for j in range(1,len(s)):
            locations.setdefault((s[j-1],s[j]),[]).append(j)
        n=sum(max(row)-min(row) for row in locations.values() if len(row)>1)
        gaps+=len(s)-1-len(locations)
        parts.append(n)
        if n:score+=Fraction(n,len(s)-1)
    return score,parts,gaps


def sample(packet,law,i,n):
    g=rand(law,i)
    walks=list(map(Walk,packet))
    for j in range(n):
        seq=[obj.draw(g) for obj in walks]
        yield j,seq,evaluate(seq)[0]


def check(panels,law,i,orig):
    packet=base(panels,'base' if law=='pos' else law,i)
    j=None
    if law=='pos':
        j,packet,t=max(sample(packet,'pick',i,256),key=lambda x:x[2])
    score,parts,gaps=evaluate(packet)
    den=math.lcm(*(max(1,len(s)-1) for s in packet))
    n=999 if law=='eye' else 199
    counts=Counter(x for _,_,x in sample(packet,law+'D',i,n))
    ge=sum(m for x,m in counts.items() if x>=score)
    result=dict(selected=j,T=str(score),local=parts,gaps=gaps,ge=ge,ties=counts[score],
                B=n,p=(ge+1)/(n+1),call=ge<(n+1)//20,min=min(counts)*den,max=max(counts)*den,
                distinct=len(counts),den=den)
    assert result==orig,(law,i,result,orig)
    return n+256*(law=='pos')


if __name__=='__main__':
    start=time.monotonic()
    t=json.loads((P/'trial.json').read_text())
    panels=read()
    n=0
    for arm in ('pos','neg'):
        for i,row in enumerate(t[arm]):n+=check(panels,arm,i,row)
        print(arm,n,time.monotonic()-start,flush=True)
    n+=check(panels,'eye',0,t['eye'])
    bins=Counter()
    for pair,m in json.loads((P/'reverse.json').read_text())['joint']:
        bins[sum(pair)]+=m
    assert dict(bins)==dict(json.loads((P/'exact.json').read_text())['eye']['spans'][0]['hist'])
    result=dict(packets=n,spans=19*n,cases=49,bins=len(bins),seconds=time.monotonic()-start)
    print(result)
    (P/'replay.json').write_text(json.dumps(result)+'\n')
