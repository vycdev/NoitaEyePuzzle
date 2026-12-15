"""Larger menu, maximum compared to maximum, uniform mixture over sign cuts."""
from shared import TMP,BASE,OUT,seed,dump,digest,table
from controls import scale,rank
from target import samples
import subprocess,time,sys,json

def sample(lang):
    info={}
    for phase,n,target in [('reference',5450,4999),('own',600,500),('fixed',600,500)]:
        path=TMP/('aff'+phase+lang+'.tsv')
        tic=time.monotonic()
        with (TMP/(phase+lang+'.bin')).open('rb') as f,path.open('wb') as g:
            p=subprocess.run([TMP/'affine','sample',str(27 if lang=='EN' else 30),str(n),str(target),
             str(int(phase=='fixed')),str(seed('aff',lang,phase,'split')),str(seed('aff',lang,phase,'pi'))],
             stdin=f,stdout=g,stderr=subprocess.PIPE,timeout=1400)
        if p.returncode:raise RuntimeError(p.stderr)
        info[phase]=dict(digest(path),seconds=round(time.monotonic()-tic,3),seams=list(map(int,p.stderr.split())))
        print(phase,lang,info[phase],flush=True)
    dump('affine'+lang+'.json',info)

def controls():
    dist={}
    checks=[]
    for lang in ('EN','FI'):
        data={}
        for phase,n in [('reference',4999),('own',500),('fixed',500)]:
            v=[[] for _ in range(4)]
            for row in (TMP/('aff'+phase+lang+'.tsv')).read_text().splitlines():
                cell,rule,ori,x,y,j,ties=map(int,row.split())
                assert x<=y and (j!=rule or x==y)
                v[cell].append([x,y,int(x==y),int(ties==1 and x==y)])
            assert all(len(a)==n for a in v)
            data[phase]=v
        for cell,ref in enumerate(data['reference']):
            name=lang+'-'+str((50,100)[cell//2])+'-c'+str(1+2*(cell%2))
            raw,full=map(sorted,list(zip(*ref))[:2])
            dist[name]=[raw,full]
            own,fixed=[sum(rank(full,x[1])<=50 for x in data[k][cell]) for k in ('own','fixed')]
            checks.append([name,full[49],full[2499],own,fixed,sum(x[2] for x in ref),sum(x[3] for x in ref)])
    table('affine_controls.tsv','law cut median own fixed top unique'.split(),checks)
    print(checks,flush=True)
    return dist,all(x[3]<=10 and x[4]>=450 for x in checks)

def eyes():
    tic=time.monotonic()
    dist,power=controls()
    out={}
    for tag,rows,B in samples():
        n=1999 if tag=='eyes' else 199
        res=subprocess.check_output([TMP/'affine','random',str(n),str(seed('affine',tag,'head')),
                str(seed('affine',tag,'body'))],input=b''.join(map(bytes,B+rows)),timeout=300)
        lines=[list(map(int,r.split())) for r in res.splitlines()]
        best,cell,ties=lines[0]
        arms=[[s for a,s,*_ in lines[1:] if a==i] for i in [0,1]]
        counts=[len(a) for a in arms]
        hi=[1+sum(x>=best for x in a) for a in arms]
        assert all(m==n or (n==199 and v==3) for m,v in zip(counts,hi))
        low={k:[rank(r,best) for r in refs] for k,refs in dist.items()}
        out[tag]=dict(best=best,cell=cell,ties=ties,draws=counts,upper_numerators=hi,lower=low)
        if tag=='eyes':
            out[tag]['arms']=arms
        print(tag,best/scale,cell,ties,counts,hi,max(x[1] for x in low.values()),power,flush=True)
    dump('affine.json',dict(seconds=round(time.monotonic()-tic,3),power=power,data=out))

if __name__=='__main__':
    if sys.argv[1]=='eyes':eyes()
    else:sample(sys.argv[1])
