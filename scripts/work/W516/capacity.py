"""Sharp sign capacity bounds using a bitset of compatible right windows."""
from collections import Counter,defaultdict
import time,json
from screen import OUT,inputs,verse
from gaps import layouts

def encode(s,w):
    r = defaultdict(set)
    for x,y in zip(s,w):
        r[x].add(y)
    return r

def items(B,i,s):
    for form,(anchor,cols) in enumerate(layouts(i)):
        for k,b in B.items():
            for j in range(len(b)-cols[-1]):
                r = encode(s,[b[j+c] for c in cols])
                yield (form,k,j,j+anchor),r,max(map(len,r.values()))

def atlasPairs(A):
    edges = defaultdict(set)
    for a in A:
        k,l = a["bodies"]
        for i,j in zip(*(range(x,y) for x,y in a["coordinates"])):
            edges[k,i].add((l,j))
            edges[l,j].add((k,i))
    return edges

class Index:
    def __init__(self,right,letters):
        self.right = right
        self.panel = defaultdict(int)
        self.anchor = defaultdict(int)
        self.local = defaultdict(int)
        self.size = {x:defaultdict(int) for x in letters}
        self.contains = {x:defaultdict(int) for x in letters}
        # Construct sparse incidence lists before packing big integers.
        ids = defaultdict(list)
        for i,((_,k,_,a),groups,b) in enumerate(right):
            ids["panel",k].append(i)
            ids["anchor",(k,a)].append(i)
            ids["local",b].append(i)
            for x in letters:
                ids["size",x,len(groups[x])].append(i)
                for r in groups[x]:
                    ids["contains",x,r].append(i)
        for key,indices in ids.items():
            p = getattr(self,key[0])
            if len(key)==3:
                p = p[key[1]]
            raw = bytearray(len(right)//8+1)
            for i in indices:
                raw[i//8] |= 1<<(i%8)
            p[key[-1]] = int.from_bytes(raw,"little")

    def fit(self,x,L,b,choices):
        # |L union R| <= b iff at least |L| + |R| - b ranks are shared.
        need = len(L)+max(self.size[x])-b
        if need<=0:
            return choices
        # levels[d] includes right windows sharing at least d left ranks.
        levels = [choices]+[0]*min(len(L),need)
        for j,r in enumerate(L):
            v = self.contains[x][r]
            for i in range(min(j+1,len(levels)-1),0,-1):
                levels[i] |= levels[i-1]&v
        good = 0
        for n,bits in self.size[x].items():
            threshold = max(0,len(L)+n-b)
            if threshold<len(levels):
                good |= levels[threshold]&bits
        return good

def bound(left,right,X,h,A):
    freq = Counter(X[0]+X[h])
    letters = sorted(set(X[0])&set(X[h]),key=lambda x:(-freq[x],x))
    idx = Index(right,letters)
    results = {}
    for typ in ("independent","shared"):
        for b in range(1,max(freq.values())+1):
            eligible = sum(mask for d,mask in idx.local.items() if d<=b)
            if not eligible:
                continue
            for desc,groups,cost in left:
                if cost>b:
                    continue
                _,k,_,a = desc
                choices = eligible & ~idx.panel[k]
                if A is not None:
                    choices &= sum(idx.anchor[q] for q in A[k,a])
                if typ=="shared":
                    for x in letters:
                        if not choices or freq[x]<=b:
                            break
                        choices = idx.fit(x,groups[x],b,choices)
                if choices:
                    pick = (choices&-choices).bit_length()-1
                    results[typ] = [b,desc,right[pick][0]]
                    break
            if typ in results:
                break
    return results

def controls():
    X = ["AAA","AAA"]
    left = [((0,"X",0,0),encode(X[0],[1,2,1]),2)]
    for v,n in [([1,2,1],2),([2,3,2],3),([3,4,3],4)]:
        right = [((0,"Y",0,0),encode(X[1],v),2)]
        ans = bound(left,right,X,1,None)
        assert ans["shared"][0]==n and ans["independent"][0]==2

def main():
    start = time.monotonic()
    controls()
    B,A = inputs()
    X = verse()
    tables = [list(items(B,i,s)) for i,s in enumerate(X)]
    out = {}
    for gapped in (False,True):
        T = tables if gapped else [[v for v in table if v[0][0]==0] for table in tables]
        result = {"local":[Counter(z[2] for z in t) for t in T]}
        for h in (1,2):
            for name,graph in [("all",None),("atlas",atlasPairs(A))]:
                result[name+str(h)] = bound(T[0],T[h],X,h,graph)
        out["gaps" if gapped else "bare"] = result
        print(result,flush=True)
    out["seconds"] = time.monotonic()-start
    print(out["seconds"])
    (OUT/"capacity.json").write_text(json.dumps(out,indent=2)+"\n")
if __name__=="__main__":
    main()
