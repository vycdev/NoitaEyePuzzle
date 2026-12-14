"""Do the name-consistent pairs work with independent spelling tables?"""
from collections import Counter
from common import *
from assign import Limit
from complete import decide
import complete
from disjoint import decide as propose


def increasing(domain,spare):
    # Small changes to every name before large changes to the last few.
    def gen(k,r,sofar):
        if k==len(domain):
            if r==0:yield sofar
            return
        sizes=domain[k]
        for m in sizes:
            if m-sizes[0]>r:break
            yield from gen(k+1,r-m+sizes[0],sofar+(m,))
    for h in range(spare+1):
        yield from gen(0,h,())


def witness(p,s,lim):
    for method,steps in [(propose,25),(decide,75)]:
        sub=Limit(lim.deadline,nodes=min(steps,lim.maxnodes-lim.nodes))
        try:
            return method(p,s,sub)
        except TimeoutError:
            if time.process_time()>=lim.deadline:raise
        finally:
            lim.nodes+=sub.nodes
        if lim.nodes>=lim.maxnodes:raise TimeoutError
    return None,None

from bounds import certificate
from widen import posted,direct


def main():
    complete.choose=increasing
    before=time.process_time()
    wires,_=inputs()
    primary=json.loads((OUT/'primary.json').read_text())
    rows=[]
    for st,r in zip(settings(),primary['cells']):
        count=r['tiers'][0]['outcomes'][1]
        if not count:continue
        src,starts,_=source(st.lang)
        gs=[w[st.start:st.start+a] for a,w in zip((24,20),wires)]
        ps=[packet(st,g,True) for g in gs]
        lim=Limit(before+1500)
        local=[]
        for p,receipt in zip(ps,r['local']):
            code,bad,_=screen(p,src,starts,True,remaining=lim.deadline-time.process_time())
            assert digest(code+bad)==receipt['receipt']
            local.append([(0,i) for i,v in zip(starts,code) if v==3])
        pairs=list(posted(ps,[src],local))
        assert len(pairs)==count and sorted(pairs)==sorted(direct(ps,[src],local))
        caches=[{},{}];stats=Counter();failures=[]
        for ab in pairs:
            lim.visit(True)
            for k,(_,i) in enumerate(ab):
                if i in caches[k]:continue
                p=ps[k];s=src[i:i+len(p.y)]
                z,book=witness(p,s,lim)
                assert z in (None,3,4)
                domains_here=domains(p,s,True)[1]
                if z!=4:
                    cert=certificate(p,s)
                    failures.append([k,i,cert])
                    caches[k][i]=0 if cert else None
                else:
                    forward(st,book,s,gs[k])
                    caches[k][i]=domains_here
            v,w=[caches[k][i] for k,(_,i) in enumerate(ab)]
            if v==0 or w==0:stats['excluded']+=1
            elif v is None or w is None:stats['unknown']+=1
            else:
                opts=[set(i)&set(j) for i,j in zip(v,w)]
                if not all(opts):stats['sizes_disjoint']+=1
                else:
                    possible=1
                    for sizes in opts:
                        new=0
                        for m in sizes:new|=possible<<m
                        possible=new
                    stats['sum_pass' if possible>>82&1 else 'sum_fail']+=1
        rows.append(dict(cell=label(st),distinct=list(map(len,caches)),stats=stats,nodes=lim.nodes,
                         failures=failures))
        save('separate.json',dict(cpu=time.process_time()-before,cells=rows))
        if len(rows)%4==0:print(len(rows),round(time.process_time()-before,3),lim.nodes,flush=True)
    save('separate.json',dict(cpu=time.process_time()-before,cells=rows))
    print(sum((Counter(r['stats']) for r in rows),Counter()))


if __name__=='__main__':main()
