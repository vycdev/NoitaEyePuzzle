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
