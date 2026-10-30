"""Inverse-location forward implementation; no assumption of invertible reader."""
def forward(k, word, r):
    n=len(k['deck']); pos=[0]*n
    for i,x in enumerate(k['deck']): pos[x]=i
    moves=[]
    for a in k['actions']:
        inv=[0]*n
        for i,x in enumerate(a): inv[x]=i
        moves.append(inv)
    last=None;out=[];trace=[]
    for a in word:
        site=k['read'][a%r]; guard=last is not None and pos[last]==site
        effective=k['spare'] if guard else site
        face=pos.index(effective);out.append(face)
        pos=[moves[a][p] for p in pos]
        deck=[0]*n
        for face2,p in enumerate(pos):deck[p]=face2
        trace.append([face,site,guard,deck]);last=face
    return out,trace
