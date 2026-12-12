"""Recompute W536 with physical rows, dictionary histograms and digit substitutions."""
from collections import Counter, defaultdict
from itertools import combinations
from math import sqrt, fsum
from time import perf_counter
import csv, json, sys
from screen import E, OUT, ATLAS, seed, plant

def physical():
    sys.path.insert(0,'scripts')
    import corpus
    doc=json.loads((E/'messages.json').read_text())
    assert doc['orientation_labels']==['center','up','right','down','left']
    codes, names, eyes=[], [],0
    with (E/'trigrams.csv').open() as f:
        csv_rows=list(csv.DictReader(f))
    for name in corpus.NAMES:
        entry=doc['messages'][name]
        names.append(name[0].upper()+name[-1])
        seq=[]
        for r in range(0,len(entry['rows']),2):
            u,v=entry['rows'][r:r+2]
            eyes+=len(u)+len(v)
            tape=[]
            for c in range(max(len(u),len(v))):
                if c%3==0:
                    tape.append([u[c],None,v[c]])
                elif c%3==1:
                    tape[-1][1]=u[c]
                    if c<len(v):
                        tape.append([None,v[c],None])
                else:
                    tape[-1][0],tape[-1][2]=v[c],u[c]
            for t,d in enumerate(tape):
                row=csv_rows.pop(0)
                s=''.join(map(str,d))
                assert (row['message'],int(row['index']),int(row['row_pair']),row['type'],row['digits_base5'],int(row['value']))==(
                    name,len(seq),r//2,('up','down')[t%2],s,int(s,5))
                seq.append(s)
        assert corpus.triangles(entry['rows'])==entry['trigrams']
        assert seq==[''.join(map(str,tr['digits'])) for tr in entry['trigrams']]
        codes.append(seq[1:])
    assert not csv_rows and eyes==3*1036
    chart=sorted(set().union(*map(set,codes)))
    bodies=[[chart.index(s) for s in seq] for seq in codes]
    masks=[set(range(24)) for _ in names]
    for row in json.loads(ATLAS.read_text())['rows']:
        for k in (0,1):
            masks[names.index(row['bodies'][k])].update(range(*row['coordinates'][k]))
    graph=[]
    for k in range(3):
        kinds=[[],[]]
        for i,s in enumerate(chart):
            for d in '1234':
                new=s[:k]+d+s[k+1:]
                if new>s and new in chart:
                    kinds[s[k]!='0'].append((i,chart.index(new)))
        graph.append(kinds)
    return bodies,masks,graph

def sparse(x,masks):
    tables=[[defaultdict(Counter) for _ in range(2)] for _ in range(2)]
    freq=Counter()
    for p,msg in enumerate(x):
        for i,v in enumerate(msg):
            if i in masks[p]:
                continue
            freq[v]+=1
            for d,j in enumerate((i-1,i+1)):
                if 0<=j<len(msg) and j not in masks[p]:
                    tables[d][int(p>4)][v][msg[j]]+=1
    def cos(a,b):
        num=sum(a[k]*b[k] for k in a.keys() & b.keys())
        return num/sqrt(sum(z*z for z in a.values())*sum(z*z for z in b.values())) if num else 0
    mats=[]
    for a,b in tables:
        mat=[[0.]*83 for _ in range(83)]
        for i,j in combinations(range(83),2):
            mat[i][j]=mat[j][i]=(cos(a[i],b[j])+cos(a[j],b[i]))*.5
        mats.append(mat)
    return freq,mats

def replay(x,masks,graph,arm,case,ref,original=None):
    freq,(L,R)=sparse(x,masks)
    order=sorted(range(83),key=lambda v:(freq[v],v))
    groups=[order[i:i+21] for i in range(0,83,21)]
    assert groups==ref['groups']
    total=sum(len(z) for z,p in graph)
    weights=[(i,j,(1 if g==0 else -len(z)/len(p))/total)
             for z,p in graph for g,edges in enumerate([z,p]) for i,j in edges]
    def calc(q):
        l=r=0
        for i,j,w in weights:
            a,b=q[i],q[j]
            l+=L[a][b]*w
            r+=R[a][b]*w
        return l,r
    observed=calc(range(83))
    rng=seed(arm+'-null',case)
    tail=[1,1]
    err=max(abs(a-b) for a,b in zip(observed,ref['observed']))
    n=999 if original else 199
    for i in range(n):
        q=[None]*83
        for g in groups:
            arr=list(g)
            rng.shuffle(arr)
            for src,dst in zip(g,arr):
                q[src]=dst
        values=calc(q)
        for k,v in enumerate(values):
            tail[k]+=v>=observed[k]-1e-13
            if original:
                err=max(err,abs(v-original[i][k]))
    assert [t/(n+1) for t in tail]==ref['p']
    a,b=sorted(tail)
    assert (min(observed)>0 and 40*a<=n+1 and 20*b<=n+1)==ref['hit']
    assert err<1e-13
    return err

if __name__=='__main__':
    start=perf_counter()
    x,masks,graph=physical()
    src=json.loads((OUT/'primary.json').read_text())
    assert [[len(z),len(p)] for z,p in graph]==src['edges']
    err=replay(x,masks,graph,'eye',0,src['eye'],src['null'])
    for arm in ['positive','negative']:
        for c,row in enumerate(src[arm]):
            y,receipt=plant(x,masks,graph,arm,c)
            assert json.loads(json.dumps(receipt))==row['receipt']
            assert all(x[p][i]==y[p][i] for p in range(9) for i in masks[p])
            err=max(err,replay(y,masks,graph,arm,c,row))
    report=dict(max_error=err,seconds=perf_counter()-start,controls=48,eye_surrogates=999)
    print(report)
    (OUT/'replay.json').write_text(json.dumps(report)+'\n')
