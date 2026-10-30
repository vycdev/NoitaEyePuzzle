"""Discover maximal equality-pattern windows on synthetic packets."""
import ctypes,pathlib
class Passage(ctypes.Structure):
    _fields_=[(x,ctypes.c_int) for x in ('i','j','start','end','other_start','other_end','distinct','equal')]
lib=ctypes.CDLL(str(pathlib.Path(__file__).parent/'generated/discovery645.dylib'))
lib.discover.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(Passage),ctypes.c_int]
lib.discover.restype=ctypes.c_int
def convert(S,h):
    d={x:getattr(h,x) for x,_ in Passage._fields_};d['offset']=d['other_start']-d['start'];d['length']=d['end']-d['start'];d['strength']=d['length']-d['distinct'];d['literal_equalities']=d.pop('equal');d['arrows']=[list(x) for x in sorted(set(zip(S[d['i']][d['start']:d['end']],S[d['j']][d['other_start']:d['other_end']])))]
    return d
def fast(S):
    data=sum(S,[]);x=(ctypes.c_int*len(data))(*data);n=(ctypes.c_int*9)(*map(len,S));out=(Passage*100000)();count=lib.discover(x,n,out,100000)
    if count<0:raise RuntimeError('DISCOVERY_CAP')
    return sorted((convert(S,h) for h in out[:count]),key=lambda h:(h['i'],h['j'],h['start'],h['other_start']))
def slow(S):
    """Enumerate every left endpoint from first principles, without sliding state."""
    cuts=[max((next((t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b),min(len(S[i]),len(S[j]))) for j in range(i)),default=0) for i in range(9)]
    result=[]
    for i in range(9):
        for j in range(i+1,9):
            for delta in range(1-len(S[i]),len(S[j])):
                lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(S[i]),len(S[j])-delta);last=-1
                for start in range(lo,hi-23):
                    f={};g={};eq=0;right=start
                    while right<hi:
                        a=S[i][right];b=S[j][right+delta]
                        if (a in f and f[a]!=b) or (b in g and g[b]!=a):break
                        f[a]=b;g[b]=a;eq+=a==b;right+=1
                    size=right-start
                    if right!=last and size>=24 and eq*4<=size and size-len(f)>=3:
                        h=Passage(i,j,start,right,start+delta,right+delta,len(f),eq);result.append(convert(S,h))
                    last=right
    return sorted(result,key=lambda h:(h['i'],h['j'],h['start'],h['other_start']))
