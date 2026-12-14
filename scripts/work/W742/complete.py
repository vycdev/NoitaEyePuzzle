"""Enumerate observed pool sizes and assign free entries by interval capacity."""
from common import *
from assign import Limit
from capacity import prepare,certificate
from widen import all_data

alloc=C.CDLL(str(TMP/'allocate.so'))
alloc.allocate.argtypes=[I,I,V,I,V,I,C.c_double,V,V]
alloc.allocate.restype=I


def choose(ms,spare,z=()):
    if len(z)==len(ms):
        yield z
        return
    opts=ms[len(z)]
    for m in opts:
        if m-opts[0]>spare:break
        yield from choose(ms,spare-(m-opts[0]),z+(m,))


def decide(p,s,lim):
    code,opts=domains(p,s)
    if code!=3:return code,None
    fixed,req,free,possible,slack=prepare(p,s)
    unobserved=[x for x in range(p.A) if not fixed[x]]
    # With a dummy pool available, optional copies of a name which can
    # already use just its forced positions may all go to the dummy.
    active=[x for x in range(p.A) if fixed[x] and
            (not unobserved or possible[x][0]>len(fixed[x]))]
    mss=[possible[x] for x in active]
    L=len(free)
    for sizes in choose(mss,slack):
        counts=[m-len(fixed[x]) for x,m in zip(active,sizes)]
        if unobserved:counts.append(L-sum(counts))
        if sum(counts)!=L:continue
        eq=[]
        for j,(x,m) in enumerate(zip(active,sizes)):
            for a,b,q in req[x]:
                u=sum(i<a for i in free);v=sum(i<b for i in free)
                d=sum(i<b for i in fixed[x])-sum(i<a for i in fixed[x])
                eq.extend([j,u,v,q[m]-m*(a>b)-d])
        out=(I*L)();vis=I()
        z=alloc.allocate(L,len(counts),(I*len(counts))(*counts),len(eq)//4,(I*len(eq))(*eq),
                         lim.maxnodes-lim.nodes,lim.deadline-time.process_time(),out,C.byref(vis))
        lim.nodes+=vis.value
        if z<0:raise TimeoutError
        if z:
            book=[None]*p.n
            for x,group in enumerate(fixed):
                for i in group:book[i]=x
            u=0
            for i,j in zip(free,out):
                if j<len(active):book[i]=active[j]
                else:book[i]=unobserved[u%len(unobserved)];u+=1
            check(p,s,book)
            return 4,book
    return 3,None


def main():
    before=time.process_time()
    import controls
    controls.solve=decide
    oracle=controls.tiny(controls.random.Random(742))
    d=json.loads((OUT/'widen.json').read_text())
    assert len(d['cells'])==160
    wires,_=inputs()
    rows=[]
    for st,r in zip(settings(),d['cells']):
        if not r['remaining']:continue
        gs=[w[st.start:st.start+a] for a,w in zip((24,20),wires)]
        p,q=[packet(st,g,True) for g in gs]
        src=all_data(st.lang)
        limit=Limit(before+1500)
        for md,i,j in r['remaining']:
            a,b=divmod(md,2)
            s=src[a][i:i+24]+src[b][j:j+20]
            packet2=p.pair(q)._replace(A=p.A-int(a==b==1))
            proof=certificate(packet2,s)
            last=limit.nodes
            status,book=decide(packet2,s,limit)
            assert status in (3,4)
            if book:
                assert not proof
                st.alpha=W.ALPHA[st.lang][:packet2.A]
                forward(st,book,s[:24],gs[0])
                forward(st,book,s[24:],gs[1])
            rows.append(dict(cell=label(st),mode=md,status=status,nodes=limit.nodes-last,certificate=proof))
            print(rows[-1],flush=True)
    save('complete.json',dict(tiny=oracle,cpu=time.process_time()-before,cells=rows))


if __name__=='__main__':main()
