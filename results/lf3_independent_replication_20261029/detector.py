"""Maximal partial-bijection windows; independent finite equality-kernel oracle."""
def window(x,y):
    f={};inv={}
    for a,b in zip(x,y):
        if (a in f and f[a]!=b) or (b in inv and inv[b]!=a):return False
        f[a]=b;inv[b]=a
    return True

def oracle(x,y):
    return all((x[i]==x[j])==(y[i]==y[j]) for i in range(len(x)) for j in range(i))

def spans(x,y,minimum=24):
    out=[]
    for offset in range(1-len(x),len(y)):
        lo=max(0,-offset);hi=min(len(x),len(y)-offset);prior=-1
        for start in range(lo,hi):
            f={};inv={};eq=0;end=start
            while end<hi:
                a=x[end];b=y[end+offset]
                if (a in f and f[a]!=b) or (b in inv and inv[b]!=a):break
                f[a]=b;inv[b]=a;eq+=a==b;end+=1
            length=end-start
            if end>prior and length>=minimum and 4*eq<=length and length-len(f)>=3:
                out.append((start,end,offset,tuple(sorted(f.items()))))
            prior=max(prior,end)
    return out

def tests():
    from itertools import product
    words=list(product(range(3),repeat=5));n=0
    for x in words:
        for y in words:
            assert window(x,y)==oracle(x,y);n+=1
    x=[0,1,2,0,1,2]*5;y=[3,4,5,3,4,5]*5
    found=spans(x,y)
    assert found
    for start,end,offset,arrows in found:
        assert oracle(x[start:end],y[start+offset:end+offset])
        assert all(dict(arrows)[x[i]]==y[i+offset] for i in range(start,end))
    return {'equality_kernel_pairs':n,'witnesses_checked':len(found),'scope':'two synthetic five-symbol words and repeated full windows; no nine-body production detector audit'}
if __name__=='__main__':
    import json
    print(json.dumps(tests(),sort_keys=True))

def packet_direct(S):
    def prefix(a,b):
        return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    cuts=[max([0]+[prefix(s,t) for t in S[:i]]) for i,s in enumerate(S)];out=[]
    for i in range(len(S)):
      for j in range(i+1,len(S)):
       x,y=S[i],S[j]
       for off in range(1-len(x),len(y)):
        lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off);prior=-1
        if hi-lo<24:continue
        for start in range(lo,hi):
         f={};rev={};eq=0;end=start
         while end<hi:
          a,b=x[end],y[end+off]
          if (a in f and f[a]!=b) or (b in rev and rev[b]!=a):break
          f[a]=b;rev[b]=a;eq+=a==b;end+=1
         length=end-start
         if end>prior and length>=24 and 4*eq<=length and length-len(f)>=3:
          out.append({'i':i,'j':j,'start':start,'end':end,'other_start':start+off,'other_end':end+off,'offset':off,'length':length,'strength':length-len(f),'distinct':len(f),'literal_equalities':eq,'arrows':[list(z) for z in sorted(f.items())]})
         prior=max(prior,end)
    return out
