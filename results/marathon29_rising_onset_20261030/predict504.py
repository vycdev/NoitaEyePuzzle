"""Exact N^2 moment recursion, no Monte Carlo or physical text generation."""
from common504 import *
import re
import numpy as np
from machines504 import IDS,key,validate

def normalized(raw,lang):
    s=raw.decode('utf8')
    m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
    if m:s=s[m.end():]
    m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
    if m:s=s[:m.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()

def source_laws():
    nat=json.loads((ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json').read_text())
    rows=[]
    for b in nat['books']:
        p=ROOT/b['path']
        if not p.exists():p=Path('/Users/vycdev/code/NoitaEyePuzzle')/b['path']
        raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256'] and len(raw)==b['bytes']
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        text=normalized(raw,b['language']);assert len(text)==b['normalized_length']
        counts=[text.count(a) for a in alphabet]
        rows.append(dict(book=b['book'],language=b['language'],pin=pin(p),alphabet=alphabet,
                         counts=counts,total=len(text),K_histogram=b['histogram'],K_total=b['eligible_fork_pairs']))
    save('SOURCE_LAWS.json',dict(books=rows,definition='Equal book weights within language; within each book the exact normalized order-0 counts and natural K histogram. K independent of letters, unequal pair law pi_a*pi_b conditional a!=b. This is a moment surrogate, not prose. Overflow K>=128 affects no requested lag.',natural_K_pin=pin(ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json')))
    return rows

def operators(k,pi):
    U=np.asarray(k['actions'],int);r=np.asarray(k['read'],int);N=k['N']
    M=np.zeros((N,N));ix=np.arange(N)
    for p,u in zip(pi,U):M[ix,u]+=p
    q=float(pi@pi)
    def common(H):
        out=np.zeros_like(H)
        for p,u in zip(pi,U):out+=p*H[np.ix_(u,u)]
        return out
    def same_weighted_square(H):
        out=np.zeros_like(H)
        for p,u in zip(pi,U):out+=p*p*H[np.ix_(u,u)]
        return out
    def different(H):return (M@H@M.T-same_weighted_square(H))/(1-q)
    def reward(H,diff):
        B=H[np.ix_(r,r)]
        return float((pi@B@pi-np.dot(pi*pi,np.diag(B)))/(1-q)) if diff else float(pi@np.diag(B))
    return common,different,reward

def curve(k,pi,hist,T=64):
    C,B,reward=operators(k,pi)
    # D is the conditional divergent-state moment; all still-divergent K ages
    # have the same state. S is the unconditional already-shared moment mass.
    probs=np.asarray(hist,float);probs/=probs.sum()
    D=B(np.eye(k['N']));S=probs[1]*D;survival=1-probs[1];out=[]
    for ell in range(1,T+1):
        out.append(reward(S,False)+survival*reward(D,True))
        D=B(D);S=C(S)+probs[ell+1]*D;survival-=probs[ell+1]
    return np.array(out)

def main():
    clock('stage1_exact_predictions_start',3600)
    laws=source_laws();out=[]
    for name in IDS:
        clock('predict_'+name,3600)
        bs=[]
        for b in laws:
            k=key(name,len(b['alphabet']));v=validate(k)
            pi=np.asarray(b['counts'],float)/b['total']
            z=curve(k,pi,b['K_histogram'])
            assert np.min(z)>-1e-10 and np.max(z)<1+1e-10
            bs.append(dict(book=b['book'],language=b['language'],lag=z.tolist(),validation=v))
        langs={l:np.mean([x['lag'] for x in bs if x['language']==l],axis=0) for l in ('en','fi')}
        mixed=(langs['en']+langs['fi'])/2
        early=float(mixed[:4].mean());late=float(mixed[4:8].mean())
        valid=all(x['validation']['universal_doubles']==0 for x in bs)
        row=dict(id=name,lag=mixed.tolist(),early=early,late=late,ratio=late/early if early else None,
                 expected_S2_isolated=36*float(mixed[:32].sum()),tail33_64=float(mixed[32:].mean()),
                 qualifies=bool(valid and early<=.05 and late>=1.5*early),valid_no_doubles=valid,
                 languages={l:dict(early=float(v[:4].mean()),late=float(v[4:8].mean())) for l,v in langs.items()},books=bs)
        out.append(row);print(json.dumps({x:row[x] for x in ('id','early','late','ratio','qualifies','expected_S2_isolated','tail33_64','valid_no_doubles')}),flush=True)
        save('PREDICTIONS_CHECKPOINT.json',out)
    eligible=sorted([x for x in out if x['qualifies']],key=lambda x:(-x['ratio'],IDS.index(x['id'])))
    chosen=[x['id'] for x in eligible[:4]]
    non=[x['id'] for x in eligible if x['id'] in ('D41','Q80','ADD83','AFF83')]
    if non and not any(x in non for x in chosen):chosen=chosen[:3]+[non[0]]
    save('PREDICTIONS.json',dict(method='Exact finite-sum N^2 recurrence evaluated in Float64; no sampled keys or texts. Rational input counts and histogram define exact mathematical expectations. Whole-group predictions require actual prose correlations, so isolated expected S2 is not a NAT-cohort S2 forecast.',rows=out,kept=chosen,gate=dict(early_max=.05,ratio_min=1.5,max_arms=4),selection='Descending late/early, stable catalogue order; reserve last slot for top qualifying register if necessary.',status='ARMS_KEPT' if chosen else 'RISING_UNREACHABLE_IN_MENU'))
    clock('stage1_exact_predictions_checkpoint',3600)

if __name__=='__main__':main()
