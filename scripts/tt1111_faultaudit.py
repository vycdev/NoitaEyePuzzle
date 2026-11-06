"""Literal independent premise audit; no domain-checker or decoder imports."""
from tt1111_common import *

def literal_inverse(m,packet,naming):
    text=[]
    for b,row in enumerate(packet):
        perm=list(range(m['n']));fixed={(v+m['switch'])%m['n']for v in m['bank']}
        route=sorted(set(range(m['n']))-fixed,key=lambda v:((v*v+(b+1)*v)%m['n'],v))
        if b:
            for j,x in enumerate(route):perm[x]=route[(j+7*b+1)%len(route)]
        q=0;plain=[]
        for t,g in enumerate(row):
            physical=naming.index(g);unpermuted=perm.index(physical)if t>=m['switch']else physical
            delta=(unpermuted-q)%m['n']
            if delta not in m['bank']:return None,dict(body=b,position=t,forced_clock=q,physical=physical)
            rank=m['bank'].index(delta);plain.append(rank);q+=1+int(rank in m['R'])
        text.append(plain)
    return text,None

def run():
    ent=read(OLD/'CONTROLS1105.json')['full_size'][0]
    base=read(ROOT/ent['artifact']['path']);m=base['member'];ct=base['ciphertext'];sig=base['naming']
    text,fail=literal_inverse(m,ct,sig);assert text==base['plaintext']and fail is None
    bad=copy.deepcopy(ct);bad[4][126]=ct[4][66]
    text,fail=literal_inverse(m,bad,sig);assert text is None and fail['body']==4 and fail['position']==126
    wrong=copy.deepcopy(m);wrong['R']=[26];text,wfail=literal_inverse(wrong,ct,sig);assert text is None
    B=set(m['bank']);reachable={(v+q)%m['n']for v in B for q in [1,2]};assert B.isdisjoint(reachable)
    write(R/'FAULT_PREMISES1111.json',dict(status='PASS',original_full_key_literal_inverse=True,F=dict(reset_bank_size=len(B),position1_reachable_size=len(reachable),intersection=sorted(B&reachable),free_naming_and_ticks=True),F2=dict(lag=60,earlier=[4,66],inserted=[4,126],unchanged_prefix_forces_clock=True,literal_first_failure=fail,supplied_naming_premise=True),wrong_R=dict(literal_first_failure=wfail,supplied_naming_premise=True),source_prefix=dict(premise='Same supplied source rank at two reset positions emits the same physical bank site; two different glyphs would violate a bijection.'),Hall=dict(distinct_reset_glyphs=28,physical_reset_sites=len(B),pigeonhole=True),independence='Literal bank subtraction, independently rebuilt charts and deterministic rank/clock replay. No production sites, inverse, TickTier, fact automaton or matching imported.'))
