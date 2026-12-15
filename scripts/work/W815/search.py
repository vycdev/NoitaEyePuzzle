"""Interval search with certificates for lower and upper bounds."""
from ctypes import CDLL, POINTER, c_int, c_char_p, create_string_buffer
import itertools as it
import resource
from data815 import TMP, EDGES
from charts import materialize, complete, certificate, tester

lib = CDLL(str(TMP/'four.so'))
ptr = POINTER(c_int)
lib.table.argtypes = [c_char_p,c_char_p,c_int,c_int,c_char_p]
lib.table.restype = None
lib.specific.argtypes = [c_char_p,c_int,ptr,c_int]
lib.specific.restype = c_int
lib.search4.argtypes = [c_char_p,c_int,c_int,c_int,c_int,c_int,ptr,ptr,ptr,ptr]
lib.search4.restype = c_int
NONE = (-1,)*4
NAMES = ('pair','joint','full')


def cap():
    resource.setrlimit(resource.RLIMIT_CPU, (1795,1800))


def extract(ct,loc,n):
    assert len(loc)==len(dict(loc))==len({v for p,v in loc})==4
    assert min(c for p,c in loc)>=50 and all(c+n<=len(ct[p]) for p,c in loc)
    return tuple(bytes(ct[p][c:c+n]) for p,c in loc)


def table(x,y,alt=0):
    n=len(x)
    buf=create_string_buffer((n+1)**2)
    lib.table(x,y,n,alt,buf)
    return buf.raw


def direct_pair(x,y,a,b,fn=None):
    if a==b!=-1:
        return 0
    cuts=tuple(sorted(t for t in (a,b) if t>=0))
    start=0
    for t in cuts:
        if (x[t],y[t]) in zip(x[start:t],y[start:t]):
            return 0
        start=t+1
    return (fn or tester(x,y,0,len(x)-1))(cuts)


def direct_tables(rows):
    n=len(rows[0])
    for i,j in EDGES:
        x,y=rows[i],rows[j]
        fn=tester(x,y,0,n-1)
        slow=bytes(direct_pair(x,y,a,b,fn) for a,b in it.product(range(-1,n),repeat=2))
        assert slow==table(x,y)==table(x,y,1)


def verify(rows,cuts,level=2):
    n=len(rows[0])
    assert len({t for t in cuts if t>=0})==sum(t>=0 for t in cuts)
    assert all(-1<=t<n for t in cuts)
    for i,j in EDGES:
        x,y,a,b=rows[i],rows[j],cuts[i],cuts[j]
        assert direct_pair(x,y,a,b)==2
        k=(a+1)*(n+1)+b+1
        assert table(x,y)[k]==table(x,y,1)[k]==2
    if not level:
        return
    status,state=materialize(rows,cuts)
    assert status==4
    for alt in (0,1):
        assert lib.specific(b''.join(rows),n,(c_int*4)(*cuts),alt)==4
    if level==2:
        part=complete(state)
        assert part is not None
        return certificate(rows,cuts,state,part)


def native(rows,alt,level,skip=0,limit=1):
    first, joint, buf, counts = (c_int*4)(),(c_int*4)(),(c_int*(4*limit))(),(c_int*6)()
    k=lib.search4(b''.join(rows),len(rows[0]),alt,level,skip,limit,first,joint,buf,counts)
    return (tuple(first) if counts[0] else None, tuple(joint) if counts[4]+counts[5] else None,
            [tuple(buf[i:i+4]) for i in range(0,k*4,4)], tuple(counts))


def placement(rows,alt,level,stats):
    stats['windows']+=1
    first,joint,hits,count=native(rows,alt,level)
    stats['pair_tested']+=count[0]
    stats['joint_seen']+=count[4]+count[5]
    stats['incomplete']+=count[4] if level==2 else 0
    return first,joint,hits[0] if hits and level==2 else None


def positions(ct,loc,n,width=28,reverse=False):
    left=min(c-50 for p,c in loc)
    right=min(len(ct[p])-c for p,c in loc)
    if reverse:
        # Absolute raw starts on the last clock, latest first.
        last=loc[-1][1]
        for x in range(last,last+width-n-1,-1):
            t=tuple((p,c-last+x) for p,c in loc)
            if all(50<=c and c+n<=len(ct[p]) for p,c in t):
                yield t
    else:
        for i in range(min(left,n-width),max(0,n-right)-1,-1):
            yield tuple((p,c-i) for p,c in loc)


def maximum(ct,loc,stats,alt=0,width=28,bounds=None):
    left=min(c-50 for p,c in loc)
    right=min(len(ct[p])-c for p,c in loc)
    result=[]
    witnesses=[]
    tested={}
    def one(n,level):
        for where in positions(ct,loc,n,width,bool(alt)):
            key=n,where
            if key not in tested or tested[key][0]<level:
                # The strongest check returns the easier witnesses too.
                tested[key]=level,placement(extract(ct,where,n),alt,level,stats)
            cuts=tested[key][1][level]
            if cuts is not None:
                return where,cuts
    ceiling = left+right if left>=0 else 0
    for level in (2,1,0):
        best=width-1
        witness=None
        if bounds is None:
            # First ask about the decision length, then bisect.
            high=ceiling+1
            if result and result[-1]:
                best=result[-1]
                witness=witnesses[-1]
            while high>best+1:
                mid=35 if best<35<high else (best+high)//2
                locut=one(mid,level)
                if locut is not None:
                    best,witness=mid,locut
                else:
                    high=mid
        else:
            # Certify each lower bound and every start at maximum+1.
            target=bounds[level]
            if target:
                assert width<=target<=ceiling
                best=target
                witness=one(best,level)
                assert witness is not None
            if best<ceiling:
                assert one(best+1,level) is None
        if witness:
            pos,cuts=witness
            verify(extract(ct,pos,best),cuts,level)
        result.append(best if witness else 0)
        witnesses.append(witness)
    assert sorted(result)==result
    return dict(maxima=result[::-1], witnesses=witnesses[::-1],ceiling=ceiling)


def both(ct,loc,stats,width=28):
    a=maximum(ct,loc,stats[0],0,width)
    b=maximum(ct,loc,stats[1],1,width,a['maxima'])
    assert a['maxima']==b['maxima']
    return a
