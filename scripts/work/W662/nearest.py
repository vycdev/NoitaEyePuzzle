"""Reconcile both wire distance programs and independently check edits."""
import itertools
import subprocess
import time
from draws import *


def solve(jobs):
    raw=''.join(' '.join(map(str,[*p,n,len(w),*w]))+'\n' for p,n,w in jobs)
    outputs=[]
    for name in ('nearest','nearest_back'):
        data=subprocess.check_output([str(BULK/name)],input=raw,text=True).splitlines()
        assert len(data)==len(jobs)+1
        outputs.append((float(data[-1]),[list(map(int,x.split())) for x in data[:-1]]))
    rows=[]
    for (p,n,w),direct,back in zip(jobs,outputs[0][1],outputs[1][1]):
        d,*plain=direct
        assert back==[d],(p,n,len(w),d,back)
        assert len(plain)==len(w) and max(plain)<n
        key=(*p,0)
        new=audit.forward([plain],key)
        assert emit([plain],key)==new and hamming([w],new)==d
        rows.append((d,plain))
    return [t for t,_ in outputs],rows


def main():
    start=time.process_time()
    rng=rng_for('W662','distance')
    tiny=[]
    for j in range(96):
        w=[66]
        for _ in range(2+j%5):
            w.append(rng.choice(audit.CHART[w[-1]]))
        tiny.append((rng.choice(running.PAIRS),2+j%3,w))
    tiny_cpu,solutions=solve(tiny)
    for (p,n,w),(d,_) in zip(tiny,solutions):
        assert min(hamming([w],emit([[0,*v]],(*p,0))) for v in
                   itertools.product(range(n),repeat=len(w)-1))==d
    cases=generate(samples.load_books(),'development',False)
    jobs=[(p,29,w) for c in cases for p in running.PAIRS for w in c['wire']]
    cpu,rows=solve(jobs)
    report=[]
    for i,c in enumerate(cases):
        values=[]
        for j,p in enumerate(running.PAIRS):
            pos=(64*i+j)*9
            d,text=zip(*rows[pos:pos+9])
            h=c['key'][2]
            plain=[[h]+row[1:] for row in text]
            wire=emit(plain,(*p,h))
            good=samples.full(wire)
            assert hamming(c['wire'],wire)==sum(d)
            if good:
                packet_shape(wire)
            if list(p)==c['key'][:2]:
                assert plain==c['plain'] and not sum(d)
            values.append(dict(pair=p,distance=sum(d),costs=d,full=good))
        best=min((j for j in range(64) if list(running.PAIRS[j])!=c['key'][:2]),
                 key=lambda j:(values[j]['distance'],not values[j]['full']))
        offset=(i*64+best)*9
        report.append(dict(values=values,nearest=best,witness=[r for _,r in rows[offset:offset+9]]))
        print(values[best],sum(t['full'] for t in values),flush=True)
    write(OUT/'nearest.json',dict(cpu=cpu,tiny_cpu=tiny_cpu,python=time.process_time()-start,
                                  cases=report))


if __name__=='__main__':
    main()
