"""Independently recount sealed per-feature omission-mask discrepancy witnesses."""
import json,math,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
from pipeline import rename

root=Path(__file__).resolve().parent
witness=json.loads((root/'generated/reference_witnesses.json').read_text())
needed={int(w['packet']) for w in witness.values()};packets={};rows={}
with (root/'generated/main_ciphertext.jsonl').open() as src,(root/'generated/main_vectors.jsonl').open() as vec:
    for i,(a,b) in enumerate(zip(src,vec,strict=True)):
        if i in needed:packets[i]=json.loads(a);rows[i]=json.loads(b)['payload']
def flat(seq,bins):
    c=Counter(seq);n=sum(c.values());return Fraction(bins*sum(v*v for v in c.values())-n*n,n) if n else Fraction(0)
def scalar(S,H,drop,full,kind):
    cuts=(24,24,24,5,9,5,20,20,20);mask=[set(range(x)) for x in cuts]
    for i,j,a,b,c,d in H:
        if not full and drop in (i,j):continue
        mask[i].update(range(a,b));mask[j].update(range(c,d))
    if kind=='C.bc':return flat((x for i,s in enumerate(S) if i!=drop for t,x in enumerate(s) if t not in mask[i]),83)
    if kind=='C.T_bc':return flat(((s[t],s[t+1]) for i,s in enumerate(S) if i!=drop for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i] and s[t]!=s[t+1]),6806)
    raise ValueError('unsupported independent witness '+kind)
verified=[]
for feature,w in witness.items():
    i=int(w['packet']);p=packets[i];data=rows[i];S=p['S'] if w['side']=='original' else rename(p['S'],p['seed']);H=data[w['side']]['windows'];drop=w['drop']
    fixed=scalar(S,H,drop,True,feature);subset=scalar(S,H,drop,False,feature)
    assert [fixed.numerator,fixed.denominator]==w['own']
    assert math.isclose(float(subset),w['reference'],rel_tol=1e-12,abs_tol=1e-12)
    assert not math.isclose(float(fixed),float(subset),rel_tol=1e-12,abs_tol=1e-12)
    verified.append({'feature':feature,'packet':i,'drop':drop,'side':w['side'],'fixed_mask':str(fixed),'surviving_passages_only':str(subset)})
out={'witnesses':verified,'count':len(verified),'method':'independent direct character/transition histograms and exact rational chi-square','status':'PASS'}
(root/'WITNESS_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
