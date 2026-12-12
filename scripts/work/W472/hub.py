"""Reversible exchangeable comparison on whole suffixes."""
from transfer import eligible
from challenge import m,seed,c,lib,I,U
from verify import read
import statistics
import time
from collections import Counter
import itertools


def check():
    tiny = c.CDLL('generated/work_W472/fast.dylib')
    tiny.tinycheck.argtypes=[c.c_char_p,I]
    cases=0
    for s in itertools.product(range(4),repeat=7):
        if all(a!=b or a==3 for a,b in zip(s,s[1:])):
            cases+=tiny.tinycheck(bytes(s),len(s))
    return cases


def run():
    eligible()
    start=time.perf_counter()
    report={'tiny':check()}
    print('tiny',report,flush=True)
    lib.siblings.argtypes=[U,c.c_char_p,c.c_char_p,I,I,I,c.POINTER(I)]
    rows=m.eye()
    ranks={x:i for i,x in enumerate(sorted(set(sum(rows,[]))))}
    src=bytes(ranks[x] for line in rows for x in line)
    tests=[]
    B=9999
    for view in ['full','masked']:
        mask=bytes(int(j<24 or (view=='masked' and x)) for row in m.MASK for j,x in enumerate(row))
        report[view]={}
        for length in (0,8192,32768):
            for law in ('UR' if length else 'U'):
                buf=(I*(3*B))()
                name=law+str(length)
                obs=lib.siblings(seed(view+name,0),src,mask,int(law=='R'),length,B,buf)
                assert obs==read('exact')[view][0]['T']
                vals=buf[::3]
                rank=1+sum(x<=obs if law=='U' else x>=obs for x in vals)
                rec=dict(obs=obs,p=rank/(B+1),mu=statistics.mean(vals),sd=statistics.pstdev(vals),
                         minMovesOrPeakTries=min(buf[1::3]),maxMovesOrPeakTries=max(buf[1::3]),
                         same=statistics.mean(buf[2::3])/mask.count(0),hist=Counter(vals))
                report[view][name]=rec
                print(view,name,{k:v for k,v in rec.items() if k!='hist'},time.perf_counter()-start,flush=True)
                if length:
                    tests.append(rec)
    adj=0
    for i,r in enumerate(sorted(tests,key=lambda x:x['p'])):
        adj=min(1,max(adj,r['p']*(len(tests)-i)))
        r['holm']=adj
    m.save('hub',report)


if __name__=='__main__':
    run()
