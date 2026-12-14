from draws import *
import subprocess, time, resource
from collections import Counter

def main():
    start=time.monotonic()
    exe=BULK/'damage'
    cases=generate(sources()[0],'development',False)
    lines=[]
    kept=[]
    for i,c in enumerate(cases):
        for a,b in running.PAIRS:
            key=[a,b,c['key'][2]]
            rows=c['plain']
            w=emit(rows,key)
            assert w==audit.forward(rows,key)
            if not samples.full(w):continue
            kept.append((i,a,b))
            lines.append(f'{i} {a} {b}')
            for t,r in zip(rows,w):
                lines.append(' '.join(map(str,[len(t),*t,*r])))
    output=subprocess.check_output([exe],input='\n'.join(lines)+'\n',text=True)
    names='total double loss legal multi_index multi_wire errors one max last rejoin fi29 gap13'.split()
    names+=[k+str(h) for h in (13,26,52) for k in ('reach','late','at')]
    groups={}
    detail=[]
    for line in output.splitlines():
        i,a,b,m,*v=map(int,line.split())
        assert len(v)==len(names) and v[0]==1018*81==sum(v[1:4])
        detail.append([i,a,b,m,*v])
        for g in ['all',f'b{b}',f'case{i}']+(['original'] if [a,b]==cases[i]['key'][:2] else []):
            z=groups.setdefault(g+str(m),Counter())
            peak=max(z['max'],v[8])
            z.update(dict(zip(names,v)))
            z['max']=peak
    assert len(detail)==len(kept)*2
    print(len(kept))
    for g in ['all0','all1','original0','original1']:print(g,groups[g])
    write(OUT/'damage.json',dict(fields=['case','a','b','channel']+names,detail=detail,groups=groups,
           seconds=time.monotonic()-start,child_cpu=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
if __name__=='__main__':main()
