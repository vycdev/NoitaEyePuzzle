from draws import *
import subprocess,itertools,math,time

def margins(case,out,it,tables,replay):
    key=out['offer']['key']
    lang=out['offer']['language']
    origin=running.PAIRS.index(tuple(key[:2]))
    wire=case['wire']
    extrema={p:[] for p in range(64) if p!=origin}
    edits=0
    def score(row,p,l,h=None):
        decoded=audit.invert([row],(*running.PAIRS[p],0))[0][1:]
        size,freq,total=replay[l]
        def term(word):
            q=bytes(word)
            return math.log((1+freq[q])/(size+total[q[:-1]]) if max(q)<size else 1e-9)
        suffix=math.fsum(term(decoded[t:t+4]) for t in range(len(decoded)-3))
        return suffix+max(term([x]+decoded[:3]) for x in (range(29) if h is None else [h]))
    for j,w in enumerate(wire):
        size=int(next(it))
        assert size==sum(83-len(set(w[t-1:t+2])) for t in range(1,len(w)))
        edits+=size
        for p in extrema:
            pair,clean,delta,t,y=next(it).split()
            assert p==int(pair)
            t,y=int(t),int(y)
            alt=w[:]
            if t:alt[t]=y
            for row,expected in [(w,float(clean)),(alt,float(delta))]:
                gap=score(row,origin,lang,key[2])-max(score(row,p,l) for l in replay)
                assert abs(gap-expected)<1e-7
            extrema[p].append((float(clean),float(delta),t,y))
    worst=[(1e9,0,())]*10
    for p,values in extrema.items():
        drop=sorted((u-v for u,v,_,_ in values),reverse=True)
        for k in range(10):
            gap,subset=min((sum(v[j in sub] for j,v in enumerate(values)),sub)
                           for sub in itertools.combinations(range(9),k))
            assert abs(sum(v[0] for v in values)-sum(drop[:k])-gap)<1e-7
            worst[k]=min(worst[k],(gap,p,subset))
    checks=[]
    for k,(gap,p,subset) in enumerate(worst):
        if gap>0.01:continue
        w=[b[:] for b in wire]
        for j in subset:
            _,_,t,y=extrema[p][j]
            if t:w[j][t]=y
        if not samples.full(w):
            checks.append(dict(k=k,support=False))
            continue
        result=running.solve(w,tables)
        audit.verify(w,result,replay)
        won=all(r[:2]!=key[:2] for r in result['winners'])
        checks.append(dict(k=k,support=True,changed=hamming(w,wire),flip=won,
                           selected=result['winners'],offer=bool(result['offer'])))
    print(key,edits,[round(q[0],2) for q in worst],checks,flush=True)
    return dict(extrema={str(p):rows for p,rows in extrema.items()},worst=worst,
                checks=checks,edits=edits)

if __name__=='__main__':
    start=time.monotonic()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    cases=generate(books,'development',False)
    outputs=[c['results'][0] for c in read(OUT/'development.json')['cases']]
    lines=[]
    for l in ('EN','FI'):
        lines.append(str(len(counts[l])))
        lines.extend(' '.join(map(str,row)) for row in counts[l])
    for c,out in zip(cases,outputs):
        o=out['offer']
        a,b,h=o['key']
        p=running.PAIRS.index((a,b))
        for w in c['wire']:
            lines.append(' '.join(map(str,[p,h,int(o['language']=='FI'),len(w),*w])))
    raw=subprocess.check_output([BULK/'stress'],text=True,input='\n'.join(lines)+'\n').splitlines()
    native=float(raw.pop())
    it=iter(raw)
    rows=[margins(c,out,it,tables,replay) for c,out in zip(cases,outputs)]
    assert next(it,None) is None
    write(OUT/'stress.json',dict(cpu=native,wall=time.monotonic()-start,rows=rows))
