"""Fresh coupled-world controls. Verify the original ten in the same pass."""
from coupled import masks,ref,P,TARGETS,json,R,G,subprocess,hashlib,collections
from ports import get
import random,sys,time
rng=random.Random(6741101)
targets=TARGETS[:10]+[rng.randrange(1,P) for _ in range(1999)]
def rows(i):
    if i==0:
        yield from ((1,lo,lo+2**24-1) for lo in range(0,2**30,2**24))
    for k in (range(20) if i==0 else range(20,128)):
        yield 3,(1<<30)+k*2**23,min(P,(1<<30)+(k+1)*2**23)
    if i:
        for n in (P,2*P,2*P+1):
            w=n^0xe4bc7e0
            yield 1,w,w
def raw():
    for q,t in enumerate(targets):
        for k in range(1,14):
            s=t*pow(16807,-k,P)%P
            for j in range(-6,20):
                g=(2*s+j)&ref.MASK
                if ref.seed_map(g)==s:yield g,q,k
def run(i):
    entries=list(raw())
    inp=' '.join(str(x+2*y) for x,y in zip(*masks()))+'\n'+str(len(entries))+'\n'
    inp+=''.join('%s %s %s\n'%r for r in entries)+''.join('%s %s %s\n'%r for r in rows(i))
    with (G/f'null{i}.log').open('w') as f:
        subprocess.run([G/'counts'],input=inp,text=True,stdout=f,timeout=2280,check=True)
    print('done',i)
def summarize():
    start=time.monotonic()
    hits=[[] for _ in targets]; metadata={}
    for i in [0,1]:
        path=G/f'null{i}.log'
        done=[]
        with path.open() as f:
            for line in f:
                cmd,*v=line.split()
                if cmd=='end':
                    done.append([*map(int,v[:-1]),float(v[-1])])
                else:
                    assert cmd=='hit'
                    q,w,x,y,a,b,d=map(int,v)
                    hits[q].append((w,x,y,a,b,d))
        assert [tuple(r[:3]) for r in done]==list(rows(i))
        metadata[i]=dict(seconds=sum(r[-1] for r in done),calls=sum(r[4] for r in done),positions=sum(r[5] for r in done),
                          bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    assert sum(m['positions'] for m in metadata.values())==18*2**32
    assert sum(m['calls'] for m in metadata.values())==get('audit')['coupled']['totals'][1]
    truth=[[] for _ in range(10)]
    for name in ('coupled_pilot','coupled','part_0_96','part_96_128'):
        for q,w,x,y,a,b,s,d in get(name)['hits']:
            assert s==ref.seed_state(w,x,y)==targets[q]*pow(16807,-d,P)%P
            truth[q].append((w,x,y,a,b,d))
    assert all(sorted(truth[q])==sorted(hits[q]) for q in range(10))
    def counts(seq):
        return [sum(r[3]>=0 for r in seq),sum(r[4]>=0 for r in seq),
                len({(r[0],k) for r in seq for k in r[3:5] if k>=0}),
                len({r[:3] for r in seq}),len(seq)]
    scores=[counts(h)+counts([r for r in h if r[5]==0]) for h in hits]
    rank=[1+sum(s[k]>=scores[0][k] for s in scores[10:]) for k in range(10)]
    stats=dict(metadata=metadata,seconds=time.monotonic()-start,target_order=targets,scores=scores,
               rank_of_2000=rank,bonferroni20=[min(1,r/100) for r in rank],replayed_first_ten=True)
    print(metadata,scores[0],rank,stats['bonferroni20'])
    (R/'nulls.json').write_text(json.dumps(stats,separators=(',',':'))+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:run(int(sys.argv[1]))
    else:summarize()
