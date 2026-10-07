"""Fixed-insertion deck: independently verify repeat ranks from routed side bits."""
import hashlib
import itertools
import json
import random
import sys
from datetime import datetime,timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(value,f,indent=2);f.write('\n')

def check(initial,k,outputs):
    deck=list(initial);n=len(deck);owner={};side={};last={};repeat_checks=0;adjacent_checks=0
    for t,c in enumerate(outputs):
        actual=deck.index(c)
        if t:
            assert deck[k]==outputs[t-1]
            assert {v for v in owner.values() if v is not None}==set(side)
            assert sum(side[v]<0 for v in side)==k
            for i,label in enumerate(deck):
                want=0 if i==k else (-1 if i<k else 1)
                got=0 if owner[label] is None else side[owner[label]]
                assert got==want
            if c in last:
                if owner[c] is None:predicted=k;adjacent_checks+=1
                else:
                    sign=side[owner[c]]
                    recent=sum(label!=c and when>last[c] and owner[label] is not None and side[owner[label]]==sign for label,when in last.items())
                    predicted=k+sign*(1+recent)
                assert actual==predicted,(initial,k,outputs,t,actual,predicted)
                repeat_checks+=1
            old=deck[k];owner[old],owner[c]=owner[c],owner[old]
        deck.pop(actual);deck.insert(k,c);last[c]=t
        if not t:
            owner={label:(None if i==k else label) for i,label in enumerate(deck)}
            side={label:(-1 if i<k else 1) for i,label in enumerate(deck) if i!=k}
    return repeat_checks,adjacent_checks

def main():
    menu={'exhaustive':[{'N':3,'all_permutations':True,'all_k':True,'all_output_sequences_length':5},
                        {'N':4,'all_permutations':True,'all_k':True,'all_output_sequences_length':4}],
        'random':{'seed':2026100721,'N':[5,8,83],'trials_per_N':100,'output_length':200},
        'include_immediate_repeats':True}
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(Path(__file__)),
        'model':'Emit card at selected rank, remove it, insert at fixed k without rotation. Initial deck is any permutation.',
        'prediction':'After first output, unknown left/right bits belong to nonpivot labels. Exchange bit owners between old pivot and emitted card at each output. A repeated nonpivot card is at k plus its sign times one plus number of more recently output nonpivot cards on its current side. First occurrences remain unspecified.',
        'menu':menu,'scope':'Generated data only. Full literal deck replay is the independent reference; no actual/snapshot/raw/ninth/private/book data or outside code execution.'})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
    trials=checks=adjacent=0
    for n,length in [(3,5),(4,4)]:
        for initial in itertools.permutations(range(n)):
            for k in range(n):
                for outputs in itertools.product(range(n),repeat=length):
                    r,a=check(initial,k,outputs);trials+=1;checks+=r;adjacent+=a
    rng=random.Random(2026100721);large=[]
    for n in [5,8,83]:
        rsum=asum=0
        for _ in range(100):
            initial=list(range(n));rng.shuffle(initial);k=rng.randrange(n)
            outputs=[rng.randrange(n) for _ in range(200)]
            r,a=check(initial,k,outputs);rsum+=r;asum+=a
        checks+=rsum;adjacent+=asum
        large.append({'N':n,'trials':100,'repeated_rank_checks':rsum,'immediate_repeat_checks':asum})
    save('RESULT.json',{'status':'PASS','source_sha256':sha(Path(__file__)),'exhaustive_traces':trials,
        'total_repeat_rank_checks':checks,'including_immediate_repeat_checks':adjacent,'random_suites':large,
        'consequence':'For 83 cards, repeated-output ranks are computable from k and 82 initial side bits (with exactly k left), independent of the unknown within-side initial order. Owner routing and recency timestamps come from ciphertext. This is a reduction, not unknown-key recovery.',
        'limits':['First-occurrence ranks still depend on unknown initial order.', 'A shared plaintext rank key and full stream consistency remain required.',
            'These controls do not establish Eye compatibility, intent or plaintext.'], 'eye_access':False})
    print(json.dumps({'status':'PASS','exhaustive_traces':trials,'repeat_rank_checks':checks}))

if __name__=='__main__':
    if sys.flags.optimize:raise ValueError('Optimized Python')
    main()
