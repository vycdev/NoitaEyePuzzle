"""Path contraction upper bound with arbitrary within-body source displacement."""
from retained import *


def literal(plain,L,edges):
    result = {}
    for u,v in running.ORDERS:
        selected = set()
        for i in range(25,len(plain)-15-L+1):
            t = i+max(u,v)
            for s in range(1,len(plain)-L+1):
                def r(j):
                    return (plain[s+j-i-u]%2+2*(plain[s+j-i-v]//2)+17*j)%82
                for prev in (0,82):
                    p = [audit.CHART[prev][r(t)]]
                    for j in range(t+1,i+L+min(u,v)):
                        y = audit.CHART[p[-1]][r(j)]
                        if not edges[p[-1],y]:
                            break
                        p.append(y)
                    else:
                        selected.add(tuple(p))
        result[u,v] = selected
    return result


def shared(plain,L,edges):
    end = len(plain)-15-L
    sets = {p:set() for p in running.ORDERS}
    for d in range(-15,16):
        lo,hi = max(-d,0),max(d,0)
        fixed = {tuple((plain[s+i+lo]&1)+(plain[s+i+hi]&~1) for i in range(L-abs(d)))
                 for s in range(1,len(plain)-L+1)}
        for t in range(25+abs(d),end+16):
            legal = range(max(abs(d),t-end),min(15,t-25)+1)
            for x in fixed:
                r = (x[0]+17*t)%82
                for y in (r,r+1):
                    path = [y]
                    for j in range(1,len(x)):
                        rank = (x[j]+17*(t+j))%82
                        z = rank+(rank>=path[-1])
                        if not edges[path[-1],z]:
                            break
                        path.append(z)
                    else:
                        for m in legal:
                            sets[m-lo,m-hi].add(tuple(path))
    return sets


def extension(plain,row,L,check):
    seq = row[24:]
    edges = Counter(zip(seq,seq[1:]))
    den = es.trail_count(seq)
    sets = shared(plain,L,edges)
    if check:
        assert sets==literal(plain,L,edges)
    cache = {p:marked(seq,edges,p) for p in set().union(*sets.values())}
    nums = [min(den,sum(cache[p] for p in sets[k])) for k in running.ORDERS]
    return dict(count=len(cache),den=den,nums=nums)


def longest(a,b):
    s = bytes(a[1:])
    x = bytes(b[25:-15])
    dp = [0]*(len(s)+1)
    best = 0
    for ch in x:
        dp = [0]+[dp[i]+1 if c==ch else 0 for i,c in enumerate(s)]
        best = max(best,max(dp))
    assert any(x[j:j+best] in s for j in range(len(x)-best+1))
    assert all(x[j:j+best+1] not in s for j in range(len(x)-best))
    return best


if __name__=='__main__':
    began=time.process_time()
    report=[]
    for i,c in enumerate(generate(samples.load_books(),'development',False)):
        plain = c['plain']
        outputs = [read(OUT/'exchange.json')['cases'][i]['result']]
        outputs += [x['result'] for x in read(OUT/'local.json')['cases'][i]['controls']]
        outputs += read(OUT/'development.json')['cases'][i]['results'][1:]
        item = dict(scans=[[longest(a,b) for a,b in zip(plain,o['offer']['text'])]
                           if o['offer'] else None for o in outputs])
        for L in (32,48):
            data=[extension(b,w,L,j==0) for j,(b,w) in enumerate(zip(plain,c['wire']))]
            val=bound(data)
            keys = [(u,v) for j,(u,v) in enumerate(running.ORDERS) if sum(x['nums'][j]>0 for x in data)>=3]
            assert len(keys)==val['nonzero']
            print(i,L,len(keys),sorted(set(u-v for u,v in keys)),val['single'],val['budget'],flush=True)
            item[str(L)]=val
        report.append(item)
    write(OUT/'displaced.json',dict(cases=report,cpu=time.process_time()-began))
