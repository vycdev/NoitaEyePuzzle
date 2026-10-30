"""Independent direct-deck and inverse-location codecs, supplied keys only.

This is a physical control, not a source/key generator or full study runner.
"""
from collections import deque

def transform(k, seq, decode=False, inverse=False):
    n=len(k['deck']); alphabet=len(k['read']); d=k['d']; queue=deque([-1]*d)
    deck=k['deck'][:]; locations=[0]*n
    for i,v in enumerate(deck): locations[v]=i
    previous=-1; out=[]; guards=0
    for symbol in seq:
        shift=sum(a+1 for a in queue if a>=0)
        sites=[2*((a+shift)%(n//2)) for a in range(alphabet)] if k['kind']=='RAIL' else k['read'][:]
        if inverse:
            def at(site): return locations.index(site)
        else:
            def at(site): return deck[site]
        faces=[at(p) for p in sites]
        if k['guard'] and previous in faces:
            faces[faces.index(previous)]=at(k['spare']); guards+=1
        a=faces.index(symbol) if decode else symbol
        c=faces[a]; out.append(a if decode else c)
        old=queue.popleft() if d else a
        if d: queue.append(a)
        action=k['S'] if old<0 else k['actions'][old]
        if inverse:
            rev=[0]*n
            for i,v in enumerate(action): rev[v]=i
            locations=[rev[p] for p in locations]
        else: deck=[deck[p] for p in action]
        previous=c
    return out,guards
