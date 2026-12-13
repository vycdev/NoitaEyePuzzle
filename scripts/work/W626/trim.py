from fold import *
from ctypes import CDLL,c_int

def arr(z):
    return (c_int*len(z))(*z)

def ok(x,y,t):
    pairs=len(set(zip(x,y)))
    return (t==1 or pairs==len(set(x))) and (t==0 or pairs==len(set(y)))

def tiny(lib):
    count=0
    for x in product(range(2),repeat=5):
        for y in product(range(3),repeat=4):
            out=(c_int*12)()
            lib.trim(5,arr(x),4,arr(y),out)
            for t in range(3):
                L,a,b,f=out[t*4:t*4+4]
                hits=[l for l in range(1,5) for i in range(6-l) for j in range(5-l)
                      if ok(x[i:i+l],y[j:j+l],t)]
                assert L==max(hits) and f==hits.count(4)
                assert ok(x[a:a+L],y[b:b+L],t)
                assert lib.check(5,arr(x),4,arr(y),t,L+1)
                assert not lib.check(5,arr(x),4,arr(y),t,L)
                count+=1
    return count

def main():
    start=perf_counter()
    lib=CDLL(str(TMP/'trim.dylib'))
    count=tiny(lib)
    _,yy,_=eyes()
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            runs=[arr(codes(literal(w,s,r)[0])) for w in vv]
            result=[]
            for rev in range(2):
                block=[]
                for k,wire in enumerate(yy):
                    y=arr(wire[::-1] if rev else wire)
                    best=[[0]*5 for t in range(3)]
                    for h,x in enumerate(runs,1):
                        z=(c_int*12)()
                        lib.trim(len(x),x,len(y),y,z)
                        for t in range(3):
                            L,a,b,f=z[t*4:t*4+4]
                            if L>best[t][0]:
                                best[t][:4]=[L,h,a,b]
                            best[t][-1]+=f
                    for t,(L,h,a,b,f) in enumerate(best):
                        x=stream(vv[h-1],s,r)[0]
                        assert ok(x[a:a+L],y[b:b+L],t)
                        for x in runs:
                            assert lib.check(len(x),x,len(y),y,t,L+1)
                    block.append(best)
                result.append(block)
            rows[key]=result
            print(key,[[max(p[t][0] for p in b) for t in range(3)] for b in result],flush=True)
    save('trim',dict(rows=rows,tiny=count,elapsed=perf_counter()-start))
if __name__=='__main__':
    main()
