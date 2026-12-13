from run import read,draw,rng,OUT,json,ctypes,time,Counter
from checks import register

lib=ctypes.CDLL('generated/work_W593/price.dylib')


def check(data,a=-1,b=-1,z=0):
    out=(ctypes.c_int*4)()
    root=lib.six(b''.join(map(bytes,data)),out,a,b,z)
    if not root:return None
    h,t,s,r=out
    assert (z==0 or root==z) and (a<0 or a==h) and (b<0 or b==t)
    vals=[register(row[h:len(row)-t],(83-root,1),(s,),83) for row in data]
    panels=[i for i,v in enumerate(vals) if (v or (0,))[0]==r]
    assert len(panels)>=6
    return [h,t,root,s,r,panels]


def brute(data,a,b,z):
    pairs=[]
    for row in data:
        t=row[a:len(row)-b]
        v=0
        for c in t:v=(v*z+c)%83
        pairs.append((v,pow(z,len(t),83)))
    return max(max(Counter((v+s*w)%83 for v,w in pairs).values()) for s in range(83))


def main():
    start=time.perf_counter()
    data,M=read()
    masks={'N':[list(range(1,len(t))) for t in data],'M':M}
    checked=0
    for z in range(1,83):
        R=rng('six',z)
        a=R.randrange(97)
        b=R.randrange(97-a)
        t=draw(data,M,R)
        for k in [0,5,6,9]:
            for row in t[:k]:
                v=21
                for c in row[a:len(row)-b]:v=(v*z+c)%83
                row[len(row)-b-1]=(row[len(row)-b-1]+37-v)%83
            assert bool(check(t,a,b,z))==(brute(t,a,b,z)>=6)
            checked+=1
    assert brute(data,27,53,7)==6
    out=dict(eye=check(data),cell_checks=checked)
    assert out['eye']==check(data,27,53,7)
    for mode,mask in masks.items():
        hits={}
        for i in range(999):
            t=draw(data,mask,rng(mode,i))
            w=check(t)
            if w:hits[i]=w
            if (i+1)%100==0:print(mode,i+1,len(hits),time.perf_counter()-start,flush=True)
        out[mode]=dict(hits=hits,count=len(hits),lower=(1+len(hits))/1000)
    out.update(seconds=time.perf_counter()-start)
    (OUT/'price.json').write_text(json.dumps(out)+'\n')
    print(out['N']['count'],out['M']['count'],out['seconds'])


if __name__=='__main__':main()
