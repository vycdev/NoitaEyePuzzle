"""Remove the panel-length restriction. All lengths are paid starting at c1."""
from setup814 import packets, eyes, save, TMP
from minimum import cost,lib as previous
from time import process_time as cpu
import ctypes as ct
import itertools as it
I=ct.c_int
lib=ct.CDLL(str(TMP/'long.dylib'))
lib.smallest.argtypes=previous.smallest.argtypes
lib.smallest.restype=I

def trie(raw):
    root={}
    for i,w in enumerate(raw):
        p=root
        for c in w:
            p=p.setdefault(c,{})
            p.setdefault(-1,i)
    blank=bytes(len(raw))
    def options(node,depth):
        paths=[blank]
        for c,q in node.items():
            if c==-1: continue
            more=options(q,depth+1)
            paths=[bytes(a|b for a,b in zip(u,v)) for u in paths for v in more if sum(u)+sum(v)<=33]
        if depth:
            one=bytearray(blank)
            one[node[-1]]=depth
            paths.append(bytes(one))
        return paths
    return sorted(options(root,0),key=cost)

def lengths(raw):
    # Independently use pairwise longest common prefixes. A segment
    # cannot be carried by a later panel if an earlier one has it too.
    lcp=[[next((k for k,(g,h) in enumerate(zip(r,s)) if g!=h),len(r)) for s in raw] for r in raw]
    result=[]
    def visit(i,v,budget):
        if i==len(raw):
            result.append(bytes(v))
            return
        visit(i+1,v+[0],budget)
        if any(0<l<=lcp[i][j] for j,l in enumerate(v)): return
        for k in range(1+max(lcp[i][:i],default=0),budget+1):
            visit(i+1,v+[k],budget-k)
    visit(0,[],33)
    return sorted(result,key=cost)

def trial(raw,models,spec,num):
    z=(I*5)()
    k=lib.smallest(83,9,6,37,b''.join(b''.join(m) for m in models),b''.join(raw),
                   num,spec,500000,z)
    return dict(status='cap' if k==-3 else 'above33' if k==-2 else 'proved',
                lengths=list(spec[(k-1)*9:k*9]) if k>0 else None,
                cheaper_or_tied_before=k-1 if k>0 else num if k==-2 else None,
                probes=z[0],splits=z[1:3],maximum=z[3:5])

if __name__=='__main__':
    obs,_=eyes()
    st=cpu()
    packets_out={}
    for name,laws,rows in packets(obs):
        start=cpu()
        raw=[w[1:34] for w in rows]
        if name=='label0':
            plans=trie(raw)
            assert plans==lengths(raw)
            spec=b''.join(plans)
            print(len(plans),flush=True)
        assert all([a==b for a,b in zip(x,y)]==[a==b for a,b in zip(u,v)]
                   for (x,u),(y,v) in it.combinations(zip(raw,[w[1:34] for w in obs]),2))
        ans=trial(raw,laws,spec,len(plans))
        ans['cpu']=cpu()-start
        packets_out[name]=ans
        print(name,ans,flush=True)
        save('shortest',dict(packets=packets_out,candidates=len(plans)))
        if name!='eye' and cpu()-st>21: break
