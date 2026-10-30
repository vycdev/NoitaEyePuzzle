"""Separate materialized-deck replay for all three original arms."""
from physical646 import verify_original,verify_null
def check_original(q):
    if q['id']!='R_6_3':return verify_original(q)
    k=q['key'];assert k['kind']=='RAIL' and k['d']==3 and not k['guard']
    for backward in (False,True):
        out=[]
        for seq in q['S' if backward else 'pt']:
            deck=k['deck'][:];queue=[-1]*3;result=[]
            for v in seq:
                shift=sum(a+1 for a in queue if a>=0)
                bank=[deck[2*((a+shift)%41)] for a in range(len(k['read']))]
                a=bank.index(v) if backward else v;result.append(a if backward else bank[a])
                old=queue.pop(0);U=k['S'] if old<0 else k['actions'][old]
                deck=[deck[p] for p in U];queue.append(a)
            out.append(result)
        assert out==q['pt' if backward else 'S']
    return sum(map(len,q['pt']))
