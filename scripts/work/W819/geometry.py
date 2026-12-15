"""Exact necessary placement tests. Panel IDs are zero-based, starts raw c."""
from main import *
from itertools import combinations
import gaps

G=ct.CDLL(str(TMP/'geometry.dylib'))
G.enumerate_options.argtypes=[ct.c_char_p]*2+[ct.c_int]*4+[ct.c_void_p,ct.c_int]
cap=1000000
buf=ct.create_string_buffer(6*cap)

def options(rows,n,pad,lo,method=0):
    m=G.enumerate_options(b''.join(rows),SIZES,n,pad,lo,method,buf,cap)
    z=buf[:6*m]
    return sorted(zip(*(z[i::6] for i in range(6))))

def checked(rows,n,pad,lo,full=False):
    v=options(rows,n,pad,lo)
    assert v==options(rows,n,pad,lo,1)
    if full:
        for p,a,q,b,j,nc in v:
            if not j:continue
            u,vv=rows[p][a-1:a+n-1],rows[q][b-1:b+n-1]
            f,g=dict(zip(u[:j-1],vv[:j-1])),dict(zip(u[j:],vv[j:]))
            hole=u[j-1],vv[j-1]
            val=gaps.distance(gaps.allowed(f,g,hole,83))
            assert (val<=2)==nc
            if n==44:assert val==gaps.exhaustive(f,g,hole,83)
    return v

def matchings(people):
    if not people:
        yield ()
    else:
        for i in range(1,len(people)):
            for others in matchings(people[1:i]+people[i+1:]):
                yield ((people[0],people[i]),)+others

ALL=[edges for who in combinations(range(9),8) for edges in matchings(who)]
assert len(set(ALL))==945

def report(opts,nc=0,edit=False):
    edges={}
    total=0
    for p,a,q,b,j,ok in opts:
        if ok>=nc and (not edit or j):
            edges.setdefault((p,q),(p,a,q,b,j-1))
            total+=1
    @lru_cache(None)
    def solve(left):
        if not left:return ()
        i,rest=left[0],left[1:]
        return max([solve(rest)]+[((i,j),)+solve(tuple(t for t in rest if t!=j))
                   for j in rest if (i,j) in edges],key=len)
    selection=solve(tuple(range(9)))
    hist=Counter(sum(e in edges for e in candidate) for candidate in ALL)
    assert max(hist)==len(selection)
    return dict(count=total,pairs=sorted(edges),disjoint=len(selection),complete=hist[4],
                examples=[edges[e] for e in selection])

def margin(rows,pad,lo,nc):
    # Shortening at one end preserves a placement, or leaves an intact window.
    small,big=24,45
    while big-small>1:
        mid=(small+big)//2
        test=report(options(rows,mid,pad,lo),nc)
        if test['disjoint']==4:small=mid
        else:big=mid
    a=report(checked(rows,small,pad,lo,True),nc)
    assert a['disjoint']==4
    b=None
    if big<=44:
        b=report(checked(rows,big,pad,lo,True),nc)
        assert b['disjoint']<4
    return dict(length=small,best=a,next=b)

def controls():
    dist={}
    for lang,law in C.CELLS:
        vals=[Counter() for _ in range(4)]
        for i in range(25):
            rec=sample(lang,law,i,'W819-geometry')
            source_check(lang,law,i,rec,'W819-geometry')
            _,_,plants,_,z,base=rec
            for arm,x in enumerate((z,base)):
                s=MENU[i%4]
                cards=convert(convert(x,D,BASE,s),D,BASE,s,True)
                assert cards==x
                o=checked(cards,44,10,50,i==0)
                for nc in (0,1):
                    v=report(o,nc,True)['disjoint']
                    vals[arm*2+nc][v]+=1
                if arm==0:
                    assert v==4
                    assert all((p,a,q,b,j+1,1) in o for p,a,q,b,n,j in plants)
        dist[lang+'-'+law]=vals
    return dist

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(tiny=gaps.tiny(),controls=controls())
    print(meta,flush=True)
    wire=[bytes(row[1:]) for row in I.E]
    for s in [None]+MENU:
        rows=wire if s is None else convert(wire,D,BASE,s,True)
        tag='printed' if s is None else str(s[0])+'WI'[s[1]]
        meta[tag]={}
        for pad,lo in ((10,50),(0,1)):
            o=checked(rows,44,pad,lo,True)
            data=[]
            for nc in (0,1):
                val=dict(changed=report(o,nc,True),either=report(o,nc),
                         limit=margin(rows,pad,lo,nc))
                data.append(val)
                print(tag,lo,nc,len(o),val['changed']['count'],val['changed']['disjoint'],
                      val['either']['disjoint'],val['limit']['length'],time.perf_counter()-t,flush=True)
            meta[tag][lo]=data
    meta['seconds']=time.perf_counter()-t
    save('geometry.json',meta)
