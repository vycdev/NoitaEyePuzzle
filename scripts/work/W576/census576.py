"""Build first with sh scripts/work/W576/build.sh. Run from repository root."""
from screen576 import *
import subprocess
TMP=Path('generated/work_W576')

def pack(s,end):
    z=[v for j,v in enumerate(s) if j in (0,len(s)-1) or s.count(v)>1]
    chart=sorted(set(z))
    return [len(z),chart.index(end) if end in chart else -1]+[chart.index(v) for v in z]

def native(s,end,depth=None,limit=0,shard=0,parts=1,cap=3800,verbose=False):
    inp=pack(s,end)
    factor=1
    if len(s)==99 and depth!=28:
        z=inp[2:]
        short=[v for j,v in enumerate(z) if not j or z[j-1]!=v]
        removed=Counter(z)-Counter(short)
        assert sorted(removed.values())==[1,1] and all(short.count(v)==3 for v in removed)
        inp=[len(short),inp[1]]+short
        factor=9
    if depth is None: depth=(inp[0]-1)//2
    params=list(map(str,[depth,limit,shard,parts,cap]))
    lines=subprocess.check_output([str(TMP/'count')]+params,input=' '.join(map(str,inp))+'\n',
          text=True,stderr=None if verbose else subprocess.DEVNULL).splitlines()
    total,groups,mass,l,r,wall,cpu=lines[0].split()
    div=math.prod(math.factorial(m) for m in Counter(zip(s,s[1:])).values())
    h={}
    for line in lines[1:]:
        a,b,v=map(int,line.split())
        assert v%div==0
        h[a,b]=v//div*factor
    assert sum(h.values())*div==int(mass)*factor
    return h,dict(total=int(total),groups=int(groups),factor=factor,mass=int(mass)*factor//div,left=int(l),right=int(r),
                  wall=float(wall),cpu=float(cpu),depth=depth,bins=len(h),div=div)

def check():
    start=time.monotonic()
    graphs=0
    tests=0
    for i in range(160):
        g=rng('short',i)
        s=[0]
        for j in range(5+i%10):
            s.append(g.choice([v for v in range(3+i%6) if v!=s[-1]]))
        end=g.choice(s+[None])
        size=pack(s,end)[0]
        if size<3:continue
        hist=Counter(quadruples(t,end) for t in support.trails(s))
        assert sum(hist.values())==support.count(s)
        graphs+=1
        for depth in sorted({1,size//2,size-2}):
            h,info=native(s,end,depth)
            assert h==hist,(s,end,depth,h,hist)
            tests+=1
    print(graphs,tests,flush=True)
    save('finite',dict(graphs=graphs,tests=tests,seconds=time.monotonic()-start))

def rows():
    x,_,runs=old.load()
    return [(x[p][a:b],next(iter(x[p][b:b+1]),None)) for p,a,b in runs]

def run():
    data=[]
    for j,(s,end) in enumerate(rows()):
        size=support.count(s)
        if j==11:continue
        if size==1:
            h={quadruples(s,end):1}
            info={}
        else:
            h,info=native(s,end)
            if j==8:assert h==native(s,end,19)[0]
            else:assert h==Counter(quadruples(t,end) for t in support.trails(s))
        assert sum(h.values())==size and quadruples(s,end) in h
        print(j,size,len(h),flush=True)
        data.append(dict(j=j,size=size,rc=quadruples(s,end),hist=support.histogram(h),info=info))
    save('smaller',data)

if __name__=='__main__':
    if len(sys.argv)==1:check();run()
    else:
        s,end=rows()[11]
        h,info=native(s,end,*map(int,sys.argv[1:]),verbose=True)
        print(info,flush=True)
        save('w3_'+sys.argv[3],dict(info=info,hist=support.histogram(h)))
