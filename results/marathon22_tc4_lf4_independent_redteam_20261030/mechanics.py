#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent positional gather and face-location engines for TC4/LF4."""
from itertools import product, permutations
import json

def actions(S,tapes,dose):
    result=[]
    for tape in tapes:
        t=list(range(len(S)))
        for x,y in tape[:dose]: t[x],t[y]=t[y],t[x]
        result.append([S[i] for i in t])
    return result

def gather(deck,read,acts,seq,decode=False,restore=True):
    D=deck[:]; history=[]; previous=None; out=[]; guards=0
    spare=next(i for i in range(len(D)) if i not in read)
    for v in seq:
        pos=D.index(previous) if previous is not None else -1
        if pos in read:
            D[pos],D[spare]=D[spare],D[pos]; guards+=1
        ix=(sum(history))%len(read)
        if decode:
            a=next(a for a in range(len(read)) if D[read[(ix-a)%len(read)]]==v)
        else: a=v
        face=D[read[(ix-a)%len(read)]]; out.append(a if decode else face)
        if pos in read and restore: D[pos],D[spare]=D[spare],D[pos]
        D=[D[i] for i in acts[a]]
        history=(history+[a])[-3:]; previous=face
    return out,guards

def scatter(deck,read,acts,seq,decode=False):
    loc=[deck.index(i) for i in range(len(deck))]; h=[]; previous=None; out=[]; guards=0
    spare=next(i for i in range(len(deck)) if i not in read)
    for v in seq:
        pos=loc[previous] if previous is not None else -1
        if pos in read:
            spareface=loc.index(spare); loc[previous],loc[spareface]=spare,pos; guards+=1
        ix=sum(h)%len(read)
        if decode: a=next(a for a in range(len(read)) if loc[v]==read[(ix-a)%len(read)])
        else: a=v
        face=loc.index(read[(ix-a)%len(read)]); out.append(a if decode else face)
        if pos in read: loc[previous],loc[spareface]=pos,spare
        inv=[acts[a].index(i) for i in range(len(deck))]
        loc=[inv[p] for p in loc]; h=(h+[a])[-3:]; previous=face
    return out,guards

def returns(a,b):
    end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),None)
    return [sum(a[d+k]==b[d+k] for d in [d] if d is not None and d>0 and d+k<end) for k in range(1,65)]

def opportunities(a,b):
    end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),None)
    return [int(d is not None and d>0 and d+k<end) for k in range(1,65)]

def run():
    tests=guards=inactive=wrong=restore=0
    words=[list(w) for n in range(7) for w in product(range(2),repeat=n)]
    tapes=[[(0,1),(1,2),(2,3),(3,4),(0,2),(1,3),(0,4),(2,4)],[(1,2),(0,1),(3,4),(2,3),(0,3),(1,4),(0,2),(1,2)]]
    for deck in permutations(range(5)):
        deck=list(deck); read=[0,2]; S=[1,2,3,4,0]
        for dose in (4,8):
            acts=actions(S,tapes,dose)
            for word in words:
                x,g=gather(deck,read,acts,word); y,h=scatter(deck,read,acts,word)
                assert (x,g)==(y,h)
                assert gather(deck,read,acts,x,True)==(word,g)
                assert scatter(deck,read,acts,x,True)==(word,g)
                assert gather(deck,read,acts,word)==(x,g)
                guards+=g; inactive+=not g; tests+=1
                wrong+=gather(deck,read,actions(S,[list(reversed(t)) for t in tapes],dose),word)[0]!=x
                restore+=gather(deck,read,acts,word,restore=False)[0]!=x
    assert guards and inactive and wrong and restore
    fixtures={}
    pairs=0
    for n in range(7):
        for m in range(7):
            for a in product(range(2),repeat=n):
                for b in product(range(2),repeat=m):
                    d=next((i for i in range(min(n,m)) if a[i]!=b[i]),None)
                    expected=[int(d is not None and d>0 and d+k<min(n,m) and a[d+k]==b[d+k]) for k in range(1,65)]
                    assert returns(a,b)==expected
                    assert opportunities(a,b)==[int(d is not None and d>0 and d+k<min(n,m)) for k in range(1,65)]
                    pairs+=1
    for lag in (8,9,32,33):
        a=[0]*42; b=[0]+[1]*41; b[1+lag]=0
        v=returns(a,b); assert sum(v)==1 and v[lag-1]==1; fixtures[str(lag)]=v[lag-1]
    assert sum(returns([0]*4,[0]*4))==0
    assert sum(returns([0]*4,[1]*4))==0
    assert sum(returns([0]*10,[0,1,0,0,1,0]))==3
    a=[0]*42; b=[0]+[1]*41
    for lag in (8,9,32,33): b[1+lag]=0
    v=returns(a,b); assert sum(v[:32])==3 and sum(v[:8])/sum(v[:32])==1/3
    assert sum(opportunities(a,b))==40
    result={'cases':tests,'deck_permutations':120,'binary_words':len(words),'active_guards':guards,'inactive_cases':inactive,'wrong_order_negative_detections':wrong,'omitted_restore_negative_detections':restore,'exhaustive_pair_cases':pairs,'lag_fixtures':fixtures,'no_divergence_no_return_multiple_unequal':True}
    print(json.dumps(result,indent=2))
if __name__=='__main__': run()
