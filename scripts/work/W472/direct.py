"""Independent direct conditional draws for U and product alternatives."""
from challenge import m,seed,c,I,U
from verify import read
from transfer import eligible
from collections import Counter
import statistics,time


def run():
    eligible()
    start=time.perf_counter()
    direct=c.CDLL('generated/work_W472/direct.dylib').direct
    direct.argtypes=[U,c.c_char_p,c.c_char_p,I,I,I,I,c.POINTER(I)]
    report={}
    tests=[]
    B=19999
    rows=m.eye()
    for view in ['full','masked']:
        hub=read('hub')[view]
        target=read('exact')[view][0]['T']
        res=[]
        for s in range(5):
            out=(I*B)()
            peaks=[]
            for j,(row,skip) in enumerate(zip(rows,m.MASK)):
                locked=bytes(int(i<24 or (view=='masked' and val)) for i,val in enumerate(skip))
                peak=direct(seed('direct'+view+str(s),j),bytes(row),locked,len(row),view=='masked',s,B,out)
                assert peak>0
                peaks.append(peak)
            v=list(out)
            if s==0:
                uniform=v[:]
            cutoff=sorted(v)[-1000]+1
            r=dict(s=s/4,peak=peaks,p=(1+sum(x>=target for x in v))/(B+1),mu=statistics.mean(v),
                   sd=statistics.pstdev(v),cut=cutoff,upperPower=sum(x>=cutoff for x in uniform)/B)
            if s in [0,4]:
                r['maxDiff']=max(abs(r['mu']-hub[('U' if s==0 else 'R')+str(n)]['mu']) for n in (8192,32768))
            print(view,r,time.perf_counter()-start,flush=True)
            r['hist']=Counter(v)
            res.append(r)
            tests.append(r)
        report[view]=res
    adj=0
    for i,r in enumerate(sorted(tests,key=lambda x:x['p'])):
        adj=min(1,max(adj,r['p']*(len(tests)-i)))
        r['holm']=adj
    m.save('direct',report)


if __name__=='__main__':
    run()
