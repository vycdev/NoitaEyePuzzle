"""Exhaust short equality vectors and synthetic nonphysical boundary instruments."""
import itertools, json, pathlib
from counters import direct, stream

def make(bits):
    # Parallel parity lanes keep both inputs free of adjacent repeated values.
    return [i%2 for i in range(len(bits))], [(i%2 if b else 2+i%2) for i,b in enumerate(bits)]

def oracle(bits):
    try: d=bits.index(False)
    except ValueError: return None,False,False
    return d, bool(d>0 and len(bits)>=d+25), bool(d>0 and bits[d:d+25]==[False]*4+[True]*4+[False]*4+[True]*13)

def verify(bits):
    a,b=make(bits); x=direct(a,b); y=stream(a,b)
    assert x==y,(bits,x,y)
    d,eligible,mask=oracle(bits)
    assert (x['d'],x['mask_eligible'],x['mask'])==(d,eligible,mask)
    assert all(a[i]!=a[i-1] and b[i]!=b[i-1] for i in range(1,len(a)))
    return x

count=0
for n in range(13):
    for bits in itertools.product((False,True),repeat=n):
        verify(list(bits));count+=1
pattern=[False]*4+[True]*4+[False]*4+[True]*13
cases={}
for run in (13,17):
    bits=[True]*24+pattern+[True]*(run-13)+[False]*40
    cases[f'exact{run}']=verify(bits)
    assert cases[f'exact{run}']['mask']
    for k in range(25):
        broken=bits.copy();broken[24+k]=not broken[24+k]
        assert not verify(broken)['mask']
for name,bits in {'d0':pattern+[False]*70,'no_divergence':[True]*100,
                  'short':[True]*24+pattern[:-1], 'late_only':[True]*24+[False]*30+pattern,
                  'censored_body':[True]*24+[False]+[True]*13,
                  'censored_window':[True]*24+[False]+[True]*70}.items():
    cases[name]=verify(bits)
assert not cases['d0']['eligible'] and not cases['short']['mask_eligible'] and not cases['late_only']['mask']
assert cases['censored_body']['runs'][-1][3]=='body' and cases['censored_window']['runs'][-1][3]=='window'
a,b=make([True]*24+pattern+[False]*15);assert direct(a,b[:-3])==stream(a,b[:-3])
print(json.dumps({'exhaustive_vectors':count,'single_position_breaks':50,'named_boundary_cases':list(cases),'unequal_length':True,'discrepancies':0},indent=2))
