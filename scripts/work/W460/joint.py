"""Validation and driver for joint.cpp. Run from repository root."""
from subprocess import Popen,PIPE
from itertools import product,combinations
from screen import load, Random, save, Counter, perf_counter, edges, paircheck, scan, count, MENU,plant
from power import SEAMS,ARMS


def trails(word):
    def extend(path,arcs):
        if not arcs:
            yield path
        for a,b in set(arcs):
            if a==path[-1]:
                rem = arcs.copy()
                rem.remove((a,b))
                yield from extend(path+[b],rem)
    return list(extend(word[:1],list(edges(word))))


def run(proc,x,y,lo,hi,h=4):
    assert hi+2<=len(y) and hi<=len(x)
    print(lo,hi,h,500000000,len(x),*x,len(y),*y,file=proc.stdin,flush=True)
    state,*data = proc.stdout.readline().split()
    n,w,s,*v = map(int,data)
    result = dict(state=state,nodes=n)
    if state=='YES':
        a,b = v[:len(x)],v[len(x):]
        for u,t in ((a,x),(b,y)):
            assert (u[0],u[-1])==(t[0],t[-1]) and Counter(edges(u))==Counter(edges(t))
        assert lo<=w<=hi and s in (0,2) and paircheck(a[-w:],b[s:s+w])>=h
        result.update(donor=a,recipient=b,width=w,start=s)
    return result


def tiny(proc):
    rng = Random(46013)
    observed = Counter()
    for k in range(160):
        x,y = [],[]
        for z in (x,y):
            z.append(rng.randrange(5))
            for _ in range(9):
                z.append(rng.choice([a for a in range(5) if a!=z[-1]]))
        h = k%5
        truth = any(paircheck(a[-w:],b[s:s+w])>=h for a,b,w,s in
                    product(trails(x),trails(y),range(5,9),(0,2)))
        result = run(proc,x,y,5,8,h)
        assert result['state']==('YES' if truth else 'NO')
        observed[result['state']]+=1
    for k in range(12):
        packet,truth = plant(rng,k)
        for (i,j),(w,s) in truth.items():
            a = packet[i][-w-2:]
            b = packet[j][:w+2]
            assert run(proc,a,b,w,w)['state']=='YES'
    return observed


def main():
    start = perf_counter()
    with Popen(['generated/work_W460/joint'],stdin=PIPE,stdout=PIPE,text=True) as proc:
        tests = tiny(proc)
        print(tests,flush=True)
        packet = load()
        rows = {}
        for i,j in SEAMS:
            hi = max(w for w,s in ARMS[i,j])
            assert set(ARMS[i,j])==set(product(range(12,hi+1),(0,2)))
            r = run(proc,packet[i],packet[j],12,hi)
            rows[i] = r
            print(i,r['state'],r['nodes'],r.get('width'),flush=True)
        proc.stdin.close()
        assert proc.wait()==0
    joint = []
    for i,k in combinations(rows,2):
        if k-i>=2 and rows[i]['state']==rows[k]['state']=='YES':
            copy = packet[:]
            for z in (i,k):
                copy[z:z+2] = rows[z]['donor'],rows[z]['recipient']
            best = scan(copy)[0][0]
            assert count(best)>=2
            joint.append([i,k,count(best)])
    save('joint.json',dict(tests=tests,planted=24,rows=rows,joint=joint,seconds=perf_counter()-start))


if __name__=='__main__':
    main()
