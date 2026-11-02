"""Separate inverse-position decoder, no imports from either encoder.
Written after source comparison; one author, not blind independent authorship.
"""
def decode(cipher,k):
    where=[0]*83
    for p,c in enumerate(k['deck']):where[c]=p
    bank={p:a for a,p in enumerate(k['read'])};A=len(bank)
    inverse=[]
    for perm in [k['S'],*k['actions']]:
        q=[0]*83
        for dest,origin in enumerate(perm):q[origin]=dest
        inverse.append(q)
    result=[];previous=None;active=selected=0
    for c in cipher:
        p=where[c]
        if previous is not None and where[previous]in bank:
            active+=1
            if p==k['spare']:
                p=where[previous];selected+=1
        code=bank[p]
        for j in range(1,min(3,len(result))+1):code-=result[-j]+1
        a=code%A
        delay=k['d'];ix=0 if delay and len(result)<delay else 1+(result[-delay]if delay else a)
        where=[inverse[ix][v]for v in where]
        result.append(a);previous=c
    return result,active,selected
