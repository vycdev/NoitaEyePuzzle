"""Post-seal, definition-driven 24-site fixed-mask omission witness."""
import json,math,random,sys
from collections import Counter
from fractions import Fraction
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/'reference_adapter'))
import features as reference
from detector import detect
from partial import extract_card

r=random.Random(325000002);lengths=(98,102,117,101,136,123,118,119,113);opens=(24,24,24,5,9,5,20,20,20)
S=[]
for n in lengths:
    s=[]
    for i in range(n):
        choices=[x for x in range(83) if not s or x!=s[-1]];s.append(r.choice(choices))
    S.append(s)
S[1][:24]=S[0][:24]
while S[1][24] in (S[1][23],S[1][25],S[0][24]):S[1][24]=(S[1][24]+1)%83
S[0][39]=1;S[1][39]=5;S[0][64]=0;S[1][64]=4
S[0][40:64]=[i%3 for i in range(24)];S[1][40:64]=[3+i%3 for i in range(24)]
for j in (0,1):
    s=S[j]
    for t in (38,65):
        while s[t]==s[t-1] or (t+1<len(s) and s[t]==s[t+1]):s[t]=(s[t]+9)%83
assert all(a!=b for s in S for a,b in zip(s,s[1:]))
assert S[0][:24]==S[1][:24]
cuts,H=detect(S);refH=reference.detect(S)
refwindows=sorted([h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end']] for h in refH)
assert sorted(map(list,H))==refwindows
assert [0,1,40,64,40,64] in refwindows
surv=[i for i in range(9) if i!=0]
def flat(seq,bins):
    c=Counter(seq);n=sum(c.values());return Fraction(bins*sum(x*x for x in c.values())-n*n,n) if n else Fraction(0)
def masks(full):
    masks=[set(range(n)) for n in opens]
    for i,j,a,b,c,d in H:
        if not full and (i==0 or j==0):continue
        masks[i].update(range(a,b));masks[j].update(range(c,d))
    return masks
def scalars(full):
    m=masks(full);labels=[v for i in surv for t,v in enumerate(S[i]) if t not in m[i]]
    trans=[(s[t],s[t+1]) for i in surv for s in [S[i]] for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i] and s[t]!=s[t+1]]
    return {'C.bc':flat(labels,83),'C.T_bc':flat(trans,6806),'labels':len(labels),'transitions':len(trans)}
fixed=scalars(True);subset=scalars(False);ours,_=extract_card(S,0,(cuts,H));theirs,_=reference.features(S,0,refH)
for k in ('C.bc','C.T_bc'):
    assert ours[k]==fixed[k]
    assert math.isclose(float(subset[k]),theirs[k],abs_tol=1e-12,rel_tol=1e-12)
    assert not math.isclose(float(fixed[k]),theirs[k],abs_tol=1e-12,rel_tol=1e-12)
out={'description':'24-site maximal partial-bijection window; omit its first endpoint','lengths':lengths,'dropped':0,'all_windows':refwindows,'fixed':{k:str(v) for k,v in fixed.items()},'producer_surviving_only':{k:str(v) for k,v in subset.items()},'reference_values':{k:theirs[k] for k in ('C.bc','C.T_bc')},'independent_direct_recount':'PASS','minimum_window_length':24}
(root/'MASK_WITNESS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
