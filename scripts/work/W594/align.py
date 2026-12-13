from draws import *
from itertools import combinations

def main():
    a,b=(13,1,0),(13,3,0)
    pool=[]
    for mask in combinations(range(8),4):
        p,q=iter((2,19,14,1)),iter((25,8,13,26))
        lead=[next(p if i in mask else q) for i in range(8)]+[0,26]
        for filler in ([],[5]):
            for seq in ([27,0],[0,27]):
                z=(filler+lead+seq*70)[:135]
                if all(max(running.restore(z,k[:2]))<29 for k in (a,b)):
                    pool.append(z)
    print(len(pool))
    rng=rng_for('W594','align')
    for t in range(1,257):
        rows=[rng.choice(pool)[:m-1] for m in LENGTHS]
        x=[[0]+running.restore(row,a[:2]) for row in rows]
        y=[[0]+running.restore(row,b[:2]) for row in rows]
        w=emit(x,a)
        if not samples.full(w) or hamming(x,y)<=20: continue
        packet_shape(w)
        assert w==emit(y,b)==audit.forward(x,a)==audit.forward(y,b)
        assert x==audit.invert(w,a) and y==audit.invert(w,b)
        print(t,hamming(x,y))
        write(OUT/'align.json',dict(trial=t,rows=rows,dist=hamming(x,y)))
        return
    print('unknown')

if __name__=='__main__':
    main()
