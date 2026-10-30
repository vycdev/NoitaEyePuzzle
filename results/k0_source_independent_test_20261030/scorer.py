"""Ciphertext-only pivots; no file access or model fitting."""
import itertools

ORDERINGS=list(itertools.permutations(range(3)))

def score(S):
    distinct=list(dict.fromkeys(S[0]))[:3]
    if len(distinct)<3:
        return [distinct[0],int(distinct[0]<distinct[1]),None]
    ranks=tuple(sorted(range(3),key=lambda i:distinct[i]))
    return [distinct[0],int(distinct[0]<distinct[1]),ORDERINGS.index(ranks)]

def leave_one_out(S):
    # The selected body is always the lowest surviving original body index.
    # Dropping any body except0 therefore changes none of these pivots.
    return [score(S[:j]+S[j+1:]) for j in range(len(S))]

def region(values):
    # NumPy linear sample quantile, implemented without numerical workers.
    def q(p):
        h=(len(values)-1)*p;i=int(h);f=h-i
        return values[i]*(1-f)+values[min(i+1,len(values)-1)]*f
    values=sorted(values)
    assert values
    return [q(.025),q(.975)]

def outside(value,limits):
    assert value is not None
    return value<limits[0] or value>limits[1]

def pvalue(value,cal):
    return min(1.,2*min((1+sum(x<=value for x in cal))/(len(cal)+1),(1+sum(x>=value for x in cal))/(len(cal)+1)))

def final_verdict(candidates,selected=None,values=None,calibration=None):
    if not candidates:return 'NO_PIVOT'
    eligible=[x for x in candidates if x['pivotality_spread']<=.10]
    powered=[x for x in eligible if x['power']>=.80]
    if not powered:return 'UNPOWERED' if eligible else 'NOT_PIVOTAL'
    if values is None:return 'SELECTED'
    assert selected and calibration
    ps=sorted(pvalue(values[j],calibration[j]) for j in selected)
    rejected=any(p<=.05/(len(ps)-i) for i,p in enumerate(ps) if all(ps[k]<=.05/(len(ps)-k) for k in range(i)))
    return 'K0_REJECTED' if rejected else 'K0_CONSISTENT'

def render(result):
    rows=['Verdict: '+result['verdict']+'.', 'No readable text was sought or appeared.']
    for c in result.get('candidates',[]):
        rows.append(f"{c['name']}: pivotality spread {c['pivotality_spread']:.6f}; maximum contrast rejection {c['power']:.6f}.")
    rows.append('Selected: '+(', '.join(result.get('selected',[])) or 'none')+'.')
    return '\n'.join(rows)+'\n'
