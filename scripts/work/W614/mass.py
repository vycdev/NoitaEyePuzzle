"""Convolve certified lower bounds on distance. Retention uses exact prefix counts."""
from leak import *
def multiply(a,b):
    v=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                v[i+j]+=x*y
    return v

def main():
    start=time.process_time()
    rng=rng_for('W614','mass')
    jobs=[]
    tiny=[]
    for i in range(60):
        b=[rng.randrange(4)]
        while len(b)<9:
            x=rng.randrange(4)
            if x!=b[-1]:b.append(x)
        edges=lambda s:Counter(zip(s,s[1:]))
        bag=edges(b)
        tiny.append(Counter(hamming([b],[[b[0],*x,b[-1]]]) for x in set(itertools.permutations(b[1:-1])) if edges([b[0],*x,b[-1]])==bag))
        jobs.append([len(b),100000,100,*b])
    cases=generate(sources()[0],'development',False)
    for c in cases:
        for b in c['wire']:jobs.append([len(b)-24,100000,23,*b[24:]])
    lines=subprocess.check_output([str(BULK/'mass')],input='\n'.join(' '.join(map(str,j)) for j in jobs),text=True).splitlines()
    native=float(lines.pop())
    it=iter(lines)
    for t in tiny:
        splits,total,*hist=map(int,next(it).split())
        assert total==sum(t.values()) and hist==[t[j] for j in range(9)]
    report=[]
    for c,k in zip(cases,read(OUT/'leak.json')['records']):
        dist=[1]
        records=[]
        preserve={str(l):[1] for l in [40,50,64,80,'all']}
        for i,b in enumerate(c['wire']):
            splits,total,*hist=map(int,next(it).split())
            assert total==sum(hist)==k['records'][i][0]
            dist=multiply(dist,hist)
            possible=[j for j,p in enumerate(running.PAIRS)
                      if emit([c['plain'][i][:25]],(*p,c['key'][2]))==[b[:25]]]
            assert running.PAIRS.index(tuple(c['key'][:2])) in possible
            for l,poly in preserve.items():
                m=1 if l=='all' else ways(b[int(l)-1:],True)
                preserve[l]=multiply(poly,[total-m,m])
            records.append(dict(keys=possible,splits=splits,hist=hist))
        all_count=sum(dist)
        accepted=sum(dist[199:])
        assert preserve['all']==k['poly'] and all_count==sum(k['poly'])
        print(accepted/all_count,[len(r['keys']) for r in records],flush=True)
        for l,v in preserve.items():
            assert sum(v)==all_count
            print(l,sum(v[3:])/all_count,sum(v[3:])/(accepted-1),flush=True)
        report.append(dict(records=records,accepted=accepted,total=all_count,preserve=preserve))
    write(OUT/'mass.json',dict(records=report,cpu=[time.process_time()-start,native]))
if __name__=='__main__':main()
