from screen import *

def orientations(v,j):
    rows=[]
    for bits in product(*[range(1+(h-l>1)) for l,h in runs[j]]):
        q=v.copy()
        for bit,(l,h) in zip(bits,runs[j]):
            if bit:q[l:h]=reversed(q[l:h])
        if clean(q):
            a={(q[i],q[i+1]) for i in starts[j]}
            rows.append(a)
    return rows

def sign(edges):
    return {(a,b):int((a,b) in edges)-int((b,a) in edges)
            for a,b in {tuple(sorted(t)) for t in edges}}

def run():
    t=perf_counter()
    p=load()
    o=[orientations(v,j) for j,v in enumerate(p)]
    records=[]
    for i in range(0,9,2):
        for j in range(1,8,2):
            for a in starts[i]:
                for b in starts[j]:
                    e=p[i][a:a+2]
                    w=p[j][b:b+2]
                    if sorted(e)==sorted(w):
                        records.append([names[i],a,names[j],b,e,'F' if e==w else 'R'])
    table={}
    alt={}
    conv=Counter({0:1})
    for i in range(0,8,2):
        for j in range(1,8,2):
            counts=Counter()
            for u,e in enumerate(o[i]):
                for v,w in enumerate(o[j]):
                    d=len(e&{(b,a) for a,b in w})-len(e&w)
                    table[i,j,u,v]=d
                    x,y=sign(e),sign(w)
                    alt[i,j,u,v]=-sum(x[k]*y[k] for k in x.keys()&y.keys())
                    counts[d]+=1
            if j==i+1:
                tmp=Counter()
                for a,m in conv.items():
                    for b,n in counts.items():tmp[a+b]+=m*n
                conv=tmp
    assert table==alt
    dist=Counter()
    ranks=Counter()
    ties=Counter()
    observed=details(p)[1]
    for bits in product(*(range(len(z)) for z in o[:8])):
        d=[table[i,j,bits[i],bits[j]] for i in range(0,8,2) for j in range(1,8,2)]
        scores=[d[a]+d[b+4]+d[c+8]+d[h+12] for a,b,c,h in independent]
        if not any(bits):assert observed==scores
        dist[scores[0]]+=1
        ranks[sum(x>=scores[0] for x in scores)]+=1
        ties[scores.count(scores[0])]+=1
    assert conv==dist
    result=dict(records=records,legal=list(map(len,o)),D=dist,rank=ranks,tie=ties,seconds=perf_counter()-t)
    print(result)
    (out/'orbit.json').write_text(json.dumps(result)+'\n')

if __name__=='__main__':run()
