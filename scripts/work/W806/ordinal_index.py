"""Index mandatory shared observations by (owner, position in ordered group)."""
from collections import defaultdict
from inputs806 import I,W


def signatures(w, t, common, g, sizes, seed, mode, r):
    # Masks retain exactly the alternatives for the initial owner's name
    # as far as the first deletion and any later direct visit are concerned.
    full = (1<<len(sizes))-1
    if g<0:
        choices = [(False,full)]
    elif g in w:
        x = t[w.index(g)]
        choices = [(x==t[0],1<<x)]
    else:
        mask = 1<<t[0]
        choices = [(True,mask),(False,full^mask)]
    result = {}
    for same,mask in choices:
        state = seed
        by = {}
        last = g
        for i,(v,x) in enumerate(zip(w,t)):
            if i:
                same = x==t[i-1]
            k = sizes[x]-same
            if not k:
                break
            if r==0:
                q = 0
                if k>1 or mode=='always':
                    state,q = W.draw_round(state,k)
                j = q+(same and last<v)
            else:
                if mode=='always' or k!=1:
                    state=I.step(state)
                j = sizes[x]-1-I.draw(k,2147483647-state)-(same and last>v)
            if v in common:
                if v in by and by[v]!=(x,j):
                    break
                by[v]=(x,j)
            last=v
        else:
            key = tuple(by[v] for v in common)
            result[key] = result.get(key,0)|mask
    return result


def joins(wires,hits,g,s,sizes,mode,r):
    a,b=wires
    left,right=hits
    shared = tuple(sorted(set(a)&set(b)))
    if r:
        # Reverse the outer loop as well as counting from the other end.
        a,b,left,right = b,a,right,left
    index = defaultdict(list)
    for u in right:
        for key,bits in signatures(b,u,shared,g,sizes,s,mode,r).items():
            index[key].append((u,bits))
    for t in left:
        visited = set()
        for key,bits in signatures(a,t,shared,g,sizes,s,mode,r).items():
            for u,other in index.get(key,()):
                if bits&other and u not in visited:
                    visited.add(u)
                    yield (u,t) if r else (t,u)


def validate(cases,sizes):
    from ordered import decide
    checked = 0
    for events,g,s,mode,k in cases:
        if k==7:
            continue
        for n in (1,4,8,11,17,20,24,40,64):
            sides = tuple(w[:n] for w,_ in events)
            choices = set(t[:n] for _,t in events)
            for law in ('pause','always'):
                hits = [{t:1 for t in choices if decide(sizes,[(w,t)],g,s,law,0)=='ok'}
                        for w in sides]
                pairs = [set(joins(sides,hits,g,s,sizes,law,r)) for r in (0,1)]
                assert pairs[0]==pairs[1]
                for a in hits[0]:
                    for b in hits[1]:
                        if decide(sizes,list(zip(sides,(a,b))),g,s,law,1)=='ok':
                            assert (a,b) in pairs[0]
                        checked += 1
    return checked
