"""Independent positional LF3 machine and inverse-location cross-check."""
from itertools import product, permutations

def machine(deck, read, actions, values, decode=False, guard=True, mode="LF3"):
    deck=list(deck); history=[0,0]; previous=None; out=[]; activations=0
    amax=len(read)
    for value in values:
        bank=[deck[p] for p in read]
        if guard and previous in bank:
            bank[bank.index(previous)]=deck[next(p for p in range(len(deck)) if p not in read)]
            activations+=1
        if decode:
            j=bank.index(value); a=(sum(history)-j)%amax if mode=="LF3" else j; c=value
        else:
            a=value; c=bank[(sum(history)-a)%amax if mode=="LF3" else a]
        out.append(a if decode else c)
        previous=c
        deck=[deck[p] for p in actions[a]]
        history=[history[1],a]
    return out,activations

def location(deck,read,actions,values,decode=False,guard=True,mode="LF3"):
    pos=[0]*len(deck)
    for i,v in enumerate(deck): pos[v]=i
    h0=h1=0; prev=None; out=[]; count=0; A=len(read)
    spare=next(p for p in range(len(deck)) if p not in read)
    for v in values:
        positions=list(read)
        if guard and prev is not None and pos[prev] in positions:
            positions[positions.index(pos[prev])]=spare; count+=1
        if decode:
            site=pos[v]; j=positions.index(site); a=(h0+h1-j)%A if mode=="LF3" else j; c=v
        else:
            a=v; site=positions[(h0+h1-a)%A if mode=="LF3" else a]; c=pos.index(site)
        out.append(a if decode else c); prev=c
        inverse=[0]*len(pos)
        for dst,src in enumerate(actions[a]): inverse[src]=dst
        pos=[inverse[p] for p in pos]
        h0,h1=h1,a
    return out,count

def tests():
    actions=[[1,0,2,3,4],[0,2,1,3,4]]; read=[0,2]
    assert [actions[0][actions[1][i]] for i in range(5)] != [actions[1][actions[0][i]] for i in range(5)]
    n=activated=off=0; witness=None
    for deck in permutations(range(5)):
        for length in range(7):
            for word in product(range(2),repeat=length):
                for guard in (False,True):
                    c,g=machine(deck,read,actions,word,guard=guard)
                    assert (c,g)==location(deck,read,actions,word,guard=guard)
                    assert machine(deck,read,actions,c,True,guard)[0]==list(word)
                    assert location(deck,read,actions,c,True,guard)[0]==list(word)
                    if guard:
                        assert all(x!=y for x,y in zip(c,c[1:]))
                        activated+=g
                        if g and witness is None:witness={'deck':deck,'word':word,'output':c,'activations':g}
                    else:off+=1
                    n+=1
    for A in (27,30):
        for h0 in range(A):
            for h1 in range(A):
                assert len({(h0+h1-a)%A for a in range(A)})==A
                for a in range(A):assert (h0+h1-((h0+h1-a)%A))%A==a
    assert witness is not None
    return {'cases':n,'guard_activations':activated,'guard_off_cases':off,'guard_witness':witness,'alphabet_sizes':[27,30], 'noncommuting':True}
if __name__=='__main__':
    import json
    print(json.dumps(tests(),sort_keys=True))
