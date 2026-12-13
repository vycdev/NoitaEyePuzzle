from common import *
from anycheck import other
from anylength import scan
import ordered
from time import perf_counter
from bisect import bisect_right

ordered.lib.complete.restype=c.c_longlong
def complete(z,tags,cut):
    ans=ints([0]*(len(tags)+1))
    value=ordered.lib.complete(len(tags),ints(ids(tags)),cut,ans)
    if value<0:return None
    data=ans[:]
    assert 0<=data[0]<data[-1]<=len(z)
    ordered.validate(z[data[0]:data[-1]],tags,[x-data[0] for x in data[:-1]],cut)
    return data

def go(method):
    start=perf_counter()
    _,eye,_=eyes()
    records=[]
    for lang in BOOKS:
        b=Book(verse(lang))
        for p in [0,1,2,3,6,8,7,5,4]:
            tests=[]
            witness=None
            for cut in range(11,2,-1):
                for mode,col in enumerate(b.keys):
                    for direction in (1,-1):
                        z=eye[p][::direction]
                        if method=='first':
                            stats,hits=scan(z,b.ends,b.lengths,col,cut)
                        else:
                            stats=(c.c_longlong*3)()
                            out=ints([0]*20000)
                            n=other.check_above(cut,len(z),z,len(b.ends),ints(b.ends),ints(b.lengths),ints(col),stats,out)
                            assert n<=10000
                            hits=sorted((out[k],out[k+1]) for k in range(0,n*2,2))
                        tests.append([cut,mode,direction,*stats,len(hits)])
                        if hits:ordered.lib.init_wire(len(z),z)
                        for i,j in hits:
                            starts=complete(z,col[i:j],cut)
                            if starts:
                                r=bisect_right(b.ends,i)
                                assert j<=b.ends[r]
                                cnt=Counter(col[i:j])
                                assert sum(v>=2 for v in cnt.values())>=3
                                assert sum(b.lengths[k] for k in range(i,j) if col[k] in col[i:k])>=12
                                witness=[cut,mode,direction,r+1,i-([0]+b.ends)[r],j-i,starts]
                                break
                        if witness:break
                    if witness:break
                print(lang,p,cut,[t[-1] for t in tests if t[0]==cut],bool(witness),perf_counter()-start,flush=True)
                if witness:break
            records.append(dict(language=lang,panel=p,tests=tests,witness=witness))
            save('frontier_'+method+'.json',dict(data=records,seconds=perf_counter()-start))

if __name__=='__main__':
    assert sys.argv[1] in ('first','second')
    go(sys.argv[1])
