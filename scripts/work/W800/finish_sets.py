"""Combine certified monotone covers, checking any remaining maximal set."""
from lattice import *

def compact(a):return sum(1<<(j-1) for j in a)

def solve_case(mask,rows,deadline):
    spans=runs(mask)
    proof=[]
    for i in [9,5,1,0,2,3,4,6,7,8,10,11]:
        st,fr,inv=CELLS[i]
        g=body(rows,fr)
        b=bar(w.DECKS[st],fr)
        r=[(p,a-fr,q,c-fr,n) for p,a,q,c,n in spans]
        rem=deadline-time.process_time()
        if rem<.1:break
        d,tr=solve('reverse',g,r,st,inv,b,budget=min(rem,3))
        if tr:
            for route in ['forward','events']:
                u,_=solve(route,g,r,st,inv,b,fixed=tr)
                assert u['status']==1
            lit=replay(rows,w.DECKS,CELLS[i],tr,ranges=r)
            assert lit['failed']==lit['bars']==0
            return 1
        # Find a small violated subproblem first. If no such necessary
        # contradiction, decide the whole problem independently.
        u=dict(status=-1)
        for region in [tuple(x for x in r if min(x[1],x[3])+fr>=61),tuple(r)]:
            if time.process_time()>=deadline:break
            u,_=solve('events',g,region,st,inv,b,budget=min(3,deadline-time.process_time()))
            if not u['status']:break
        if d['status']==u['status']==0:proof.append(i)
    return 0 if len(proof)==12 else -1

def main():
    rows=w.inputs()
    first,second=[json.loads((OUT/('lattice_'+r+'.json')).read_text())['packets'][0] for r in ['forward','events']]
    small=set(map(compact,first['smallest_rejections']))&set(map(compact,second['smallest_rejections']))
    large=set(map(compact,first['maximal_passes']))&set(map(compact,second['maximal_passes']))
    def covers():
        yes=no=0
        for m in small:no|=above(m)
        for m in large:yes|=below(m)
        assert not yes&no
        return yes,no
    y,n=covers()
    start=time.process_time()
    skipped=0
    tests=[]
    while time.process_time()-start<149.9:
        unresolved=ALL&~(y|n|skipped)
        if not unresolved:break
        m=unresolved.bit_length()-1
        status=solve_case(m,rows,start+150)
        tests.append([indices(m),status])
        print(indices(m),status,round(time.process_time()-start,3),flush=True)
        if status>0:large.add(m)
        elif status==0:small.add(m)
        else:skipped|=1<<m
        y,n=covers()
    out=dict(checked=tests,passed=nbits(y),rejected=nbits(n),unknown=nbits(ALL^(y|n)),cpu=time.process_time()-start)
    if y|n==ALL:
        # Independent direct verification by testing set inclusion for
        # every individual mask, in addition to the integer bit sets.
        mn=sorted(x for x in small if not any(z!=x and z&x==z for z in small))
        mx=sorted(x for x in large if not any(z!=x and z&x==x for z in large))
        buckets=Counter()
        for x in range(FULL+1):
            ok=any(x&z==x for z in mx)
            bad=any(x&z==z for z in mn)
            assert ok!=bad and ok==(y>>x&1)
            buckets[nbits(x),int(ok)]+=1
        out.update(minimal=[indices(x) for x in mn],maximal=[indices(x) for x in mx],
                   size_counts=[[buckets[i,0],buckets[i,1]] for i in range(16)])
    dump('finish_sets.json',out)
    print(out['passed'],out['rejected'],out['unknown'])
if __name__=='__main__':main()
