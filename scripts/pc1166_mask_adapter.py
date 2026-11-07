"""Explicit 0/1 opening-mask interface for the chronological puzzle solver.

The campaign uses this same -1 blank representation internally. This adapter
accepts the user-facing mask directly and does not alter the frozen search.
"""
from pc1166_common import *

def masked_crib(rows,mask,A=27):
    if not isinstance(mask,list) or any(v not in (0,1) for v in mask):raise ValueError('opening_mask must be a list of 0/1 values')
    result=[]
    for row in rows:
        if len(row)<len(mask):raise ValueError('Each named opening must cover the mask length')
        values=[]
        for a,keep in zip(row,mask):
            if keep and (not isinstance(a,int) or not 0<=a<A):raise ValueError('Named positions require public alphabet ranks')
            values.append(a if keep else -1)
        result.append(values)
    return result

if __name__=='__main__':
    from pc1166_solver import solve
    x=read(sys.argv[1]);crib=masked_crib(x['named_openings'],x['opening_mask'])
    if len(crib)!=len(x['ciphertext']):raise ValueError('One named opening per message is required')
    o=solve(x['design'],x['ciphertext'],x['tag'],x.get('seconds',600),crib=crib,dials=x.get('dials'),support=x.get('support',False));write(sys.argv[2],o)
