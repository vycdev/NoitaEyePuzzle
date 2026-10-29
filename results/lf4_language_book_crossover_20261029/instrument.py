#!/usr/bin/env python3
"""Independent LF4 positional machine; synthetic inputs only."""
from itertools import product, permutations

def gather(key, seq, mode='LF4', decode=False):
    deck=key['deck'][:]; read=key['read']; A=len(read); hist=[]; last=None; out=[]; guards=0
    for v in seq:
        bank=[deck[p] for p in read]
        if last in bank:
            spare=next(p for p in range(len(deck)) if p not in read)
            bank[bank.index(last)]=deck[spare]; guards+=1
        if decode:
            j=bank.index(v)
            a=(sum(hist)-j)%A if mode=='LF4' else j
        else:
            a=v; j=(sum(hist)-a)%A if mode=='LF4' else a
        c=bank[j]
        if c==last: raise ValueError('double')
        out.append(a if decode else c); last=c
        deck=[deck[p] for p in key['actions'][a]]
        hist=(hist+[a])[-3:]
    return out,guards

def scatter(key,seq,mode='LF4',decode=False):
    # inverse-location representation: each label maps to its position.
    loc=[0]*len(key['deck'])
    for p,label in enumerate(key['deck']): loc[label]=p
    R=key['read']; A=len(R); history=[]; prev=None; output=[]; guards=0
    for v in seq:
        locbank={loc[label]:label for label in range(len(loc)) if loc[label] in R}
        swap=loc[prev] if prev is not None and loc[prev] in R else None
        spare=next(p for p in range(len(loc)) if p not in R)
        if swap is not None:
            guards+=1
            sparelabel=loc.index(spare); locbank[swap]=sparelabel
        if decode:
            candidates=[a for a in range(A) if locbank[R[(sum(history)-a)%A if mode=='LF4' else a]]==v]
            if len(candidates)!=1: raise ValueError('invalid ciphertext')
            a=candidates[0]; c=v
        else:
            a=v; c=locbank[R[(sum(history)-a)%A if mode=='LF4' else a]]
        if c==prev: raise ValueError('double')
        output.append(a if decode else c); prev=c
        inv=[0]*len(loc)
        for dst,src in enumerate(key['actions'][a]): inv[src]=dst
        loc=[inv[p] for p in loc]
        history=(history+[a])[-3:]
    return output,guards

def test():
    # All initial permutations, all binary words through length 6, two
    # noncommuting actions. No physical key-distribution claim.
    acts=[[1,0,2,3,4],[0,2,1,3,4]]
    assert [acts[0][acts[1][p]] for p in range(5)] != [acts[1][acts[0][p]] for p in range(5)]
    total=guards=0
    for deck in permutations(range(5)):
      k={'deck':list(deck),'read':[0,2], 'actions':acts}
      for n in range(7):
       for seq in product(range(2),repeat=n):
        for mode in ('LF4','K0'):
         s,g=gather(k,seq,mode); t,h=scatter(k,seq,mode)
         assert s==t and g==h
         assert gather(k,s,mode,True)[0]==list(seq)
         assert scatter(k,s,mode,True)[0]==list(seq)
         assert gather(k,seq,mode)==gather(k,seq,mode) # reset
         total+=1; guards+=g
    try: scatter({'deck':[0,1,2], 'read':[0,1], 'actions':[[0,1,2]]*2},[2],decode=True)
    except ValueError: pass
    else: raise AssertionError('corrupted witness accepted')
    return {'cases':total,'guard_activations':guards,'noncommuting':True,'corrupted_witness_rejected':True}
if __name__=='__main__':
 import json
 print(json.dumps(test()))
