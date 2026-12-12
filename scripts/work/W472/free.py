"""Conditional online choice with an unrestricted common sign pool."""
import time,statistics
from collections import Counter
from bisect import bisect_right
from transfer import eligible
from challenge import m,seed,c,lib,I,U,BARS
from verify import read


def run():
    eligible()
    start=time.perf_counter()
    choose=c.CDLL('generated/work_W472/free.dylib').online
    choose.argtypes=[U,c.c_char_p,c.c_char_p,I,I,c.POINTER(I),c.POINTER(I)]
    lib.conditional.argtypes=[U,c.c_char_p,c.c_char_p,I,I,c.POINTER(I)]
    rows=m.eye()
    ranks={x:i for i,x in enumerate(sorted(set(sum(rows,[]))))}
    src=bytes(ranks[x] for line in rows for x in line)
    B=19999
    tests=[]
    result={}
    for view,mode in [('full','prefix'),('masked','atlas')]:
        mask=bytes(int(j<24 or (view=='masked' and x)) for row in m.MASK for j,x in enumerate(row))
        null=(I*(90*(B+1)))()
        peak=lib.conditional(seed('copy'+mode,0),src,mask,int(mode=='atlas'),B,null)
        assert peak==read('transfer')[mode]['peak']
        def halves(i):
            return [sum((5-h)*null[90*i+10*j+h] for j in panels for h in range(5))
                    for panels in (range(4),range(4,9))]
        target=sum(halves(0))
        pairs=[halves(i+1) for i in range(B)]
        reference=sorted(map(sum,pairs))
        sums=list(map(sum,zip(*pairs)))
        assert abs(sum(sums)/B-target-read('transfer')[mode]['S'])<1e-10
        cut=max(v[view] for v in BARS.values())
        result[view]=[]
        for s in range(5):
            out=(I*(2*B))()
            stuck=(I*9)()
            peak=choose(seed('online'+view,s),src,mask,s,B,out,stuck)
            assert peak>0
            totals=[x+y for x,y in zip(out[::2],out[1::2])]
            nRank=joint=hit=0
            for i,t in enumerate(totals):
                good=99*(sum(sums)-t*B)>B*cut
                sig=1+bisect_right(reference,t)<=1000
                hit+=good
                nRank+=sig
                joint+=good and sig and all(out[2*i+j]*B<sums[j] for j in (0,1))
            rec=dict(peak=peak,stuck=stuck[:],strength=s/4,mu=statistics.mean(totals),
                     sd=statistics.pstdev(totals),p=(1+sum(t>=target for t in totals))/(B+1),
                     joint=joint,nRank=nRank,hits=hit)
            print(view,rec,time.perf_counter()-start,flush=True)
            rec['hist']=Counter(totals)
            result[view].append(rec)
            tests.append(rec)
    adj=0
    for i,r in enumerate(sorted(tests,key=lambda x:x['p'])):
        adj=min(1,max(adj,r['p']*(len(tests)-i)))
        r['holm']=adj
    m.save('free',result)


if __name__=='__main__':
    run()
