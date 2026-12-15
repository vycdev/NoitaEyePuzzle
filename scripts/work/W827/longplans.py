"""Distinct raw prefix requirements at bounded total cost."""
from common827 import W,it
from minimum827 import cost

def tree(raw,bound):
    root={}
    for i,w in enumerate(raw):
        node=root
        for g in w[:bound]:
            node=node.setdefault(g,{})
            node.setdefault(-1,i)
    blank=bytes(len(raw))
    def visit(node,t):
        out=[blank]
        for edge,child in node.items():
            if edge<0:continue
            add=visit(child,t+1)
            out=[bytes(a|b for a,b in zip(u,v)) for u in out for v in add if sum(u)+sum(v)<=bound]
        if t:
            single=bytearray(blank)
            single[node[-1]]=t
            out.append(bytes(single))
        return out
    return sorted(visit(root,0),key=cost)

def pairwise(raw,bound):
    lcp=[[W.A.common(r,s) for s in raw] for r in raw]
    seq=[]
    def walk(v,left):
        i=len(v)
        if i==len(raw):
            seq.append(bytes(v));return
        walk(v+[0],left)
        if any(0<j<=lcp[i][h] for h,j in enumerate(v)):return
        for k in range(1+max(lcp[i][:i],default=0),min(left,len(raw[i]))+1):
            walk(v+[k],left-k)
    walk([],bound)
    return sorted(seq,key=cost)

def menu(raw,bound):
    plans=tree(raw,bound)
    assert pairwise(raw,bound)==plans
    return plans

if __name__=='__main__':
    raw=[r[1:48] for r in W.eyes()[0]]
    plans=menu(raw,47)
    print(len(plans),list(plans[-1]))
