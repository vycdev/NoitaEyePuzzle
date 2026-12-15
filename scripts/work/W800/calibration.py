"""Fresh global label permutations. Compare the whole menu, never a selected cell."""
from projection import *
from fractions import Fraction
import hashlib

def sample(route):
    lib(route)
    tic=time.process_time()
    start=time.monotonic()
    rows=w.inputs()
    count=load()
    sizes=[paths(max(map(len,rows))-frame) for stop,frame,inv in CELLS]
    target=max(Fraction(count['eyes',cell][0],m) for cell,m in zip(CELLS,sizes))
    hits=Counter()
    hist=Counter()
    tail=0
    best=0
    stats=[]
    hashes=[]
    n=4095 if route=='forward' else 32
    for i in range(n):
        perm=rng('calibration',i).sample(range(83),83)
        g=[[r[0]]+[perm[x] for x in r[1:]] for r in rows]
        totals=[]
        for cell in CELLS:
            remaining=360-(time.process_time()-tic)
            if remaining<.2:break
            u=run_one(route,g,w.DECKS,cell,remaining,count=True)
            if u['status']<0:break
            totals.append(u['ways'])
        if len(totals)!=len(CELLS):break
        for j,t in enumerate(totals):hits[j]+=int(t>0)
        hist[sum(t>0 for t in totals)]+=1
        score=max(Fraction(a,b) for a,b in zip(totals,sizes))
        best=max(best,score)
        tail+=score>=target
        if score:stats.append([i,score.numerator,score.denominator])
        if i<32:hashes.append(hashlib.sha256(str(totals).encode()).hexdigest())
        if i%512==511:print(route,i+1,hist,tail,round(time.process_time()-tic,2),flush=True)
    total=sum(hist.values())
    data=dict(cells=CELLS,complete=total,passed=total-hist[0],pass_hist=hist,cell_hits=hits,
              target=str(target),max_score=str(best),ge=tail,positive=stats,first32=hashes,
              cpu=time.process_time()-tic,elapsed=time.monotonic()-start)
    print(route,total,hist,tail,data['cpu'],flush=True)
    dump('calibration_'+route+'.json',data)

if __name__=='__main__':sample(sys.argv[1])
