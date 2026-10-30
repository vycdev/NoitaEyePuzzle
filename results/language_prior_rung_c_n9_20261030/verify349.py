"""Independent physical certificates and N7 oracle controls, no search."""
import copy,itertools,json,math
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,canon,history
from solver270 import legal,physical,aligned_distance

def grade(tag,result,stem):
    packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())
    answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text());p=packet['params'];ct=packet['ciphertext']
    assert legal(answer['key']) and physical(answer['key'],answer['plaintext'])==ct
    text=result['selected_text'];key=result['selected_key'];distance=None;accuracy=0.;cert=None
    if text is not None:
        assert legal(key) and physical(key,text)==ct
        true=[x for b in answer['plaintext'] for x in b];ret=[x for b in text for x in b]
        distance,perm=min((sum(x!=pp[y] for x,y in zip(true,ret)),pp) for pp in itertools.permutations(range(p['a'])))
        accuracy=1-distance/len(true);aligned=[[perm[x] for x in b] for b in text];order=[perm.index(j) for j in range(p['a'])]
        alignedkey={**key,**{field:[key[field][j] for j in order] for field in ('read','actions','pairs')}}
        assert legal(alignedkey) and physical(alignedkey,aligned)==ct
        residual=[(b,t) for b,(rr,ss) in enumerate(zip(answer['plaintext'],aligned)) for t,(x,y) in enumerate(zip(rr,ss)) if x!=y]
        assert len(residual)==distance
        cert=ROOT/f'generated/certificates/{stem}.json'
        save(str(cert.relative_to(ROOT)),dict(tag=tag,ciphertext=ct,planted=answer,returned=dict(key=alignedkey,plaintext=aligned),residual=residual,both_legal_exact_reencryptions=True,global_permutation=perm))
    return dict(tag=tag,distance=distance,accuracy=accuracy,success=accuracy>=.98 and cert is not None,exact_reencryption=cert is not None,residual_equivalence_certified=cert is not None,certificate_sha256=digest(cert) if cert else None)

def n7_control():
    import numpy as np
    tag=197450000;progress=json.loads((ROOT/'STAGE1_COMPUTE.json').read_text())
    results=[json.loads((ROOT/f"generated/solver/{r['stem']}.output.json").read_text()) for r in progress['rows'] if r['tag']==tag]
    assert len(results)==4
    saved=json.loads((REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json').read_text())
    exact={tuple(r['plaintext']):Q(r['posterior']) for r in saved['normalized_weights']}
    vals=[];rows=[]
    for result in results:
        found={tuple(r['plaintext']):Q(r['weight']) for r in result['classes']};z=sum(found.values());normalized={t:v/z for t,v in found.items() if v}
        tv=.5*sum(abs(exact.get(t,Q(0))-normalized.get(t,Q(0))) for t in exact.keys()|normalized.keys())
        raw={tuple(r['plaintext']):Q(r['source'])*Q(r['importance_conditional_class_mass']) for r in result['classes']};rz=sum(raw.values());raw={t:v/rz for t,v in raw.items() if v}
        vals.append(raw)
        exactmass=sum(Q(r['class_mass']) for r in result['classes'])*Q(7,3)
        estimate=result['stats']['conditional_mass_estimate'];se=result['stats']['conditional_mass_standard_error']
        rows.append(dict(draws=result['stats']['draws'],exact_posterior_TV=float(tv),importance_posterior_TV=.5*sum(abs(float(exact.get(t,0)-raw.get(t,Q(0)))) for t in exact.keys()|raw.keys()),exact_consistency_mass=str(exactmass),estimate=estimate,native_SE=se,standardized_mass_error=(estimate-float(exactmass))/se))
    spread=[]
    for t,v in exact.items():
        vv=[float(r.get(t,Q(0))) for r in vals];sd=float(np.std(vv,ddof=1));mean=float(np.mean(vv));half=3.182446305*sd/2
        spread.append(dict(class_sha256=__import__('hashlib').sha256(bytes(t)).hexdigest(),exact=str(v),seed_values=vv,seed_SD=sd,mean=mean,mean_t95=[mean-half,mean+half],exact_inside_t95=mean-half<=float(v)<=mean+half))
    good=all(r['exact_posterior_TV']<1e-12 and abs(r['standardized_mass_error'])<4 for r in rows) and all(r['exact_inside_t95'] for r in spread)
    save('N7_SEED_CONTROL.json',dict(status='PASS' if good else 'FAIL',rows=rows,spread=spread,criterion='All exact tally posteriors match; each consistency estimate within4 native SE; each exact class posterior inside four-seed Student-t95 interval.',checkpoint=clock('N7_seed_control_checkpoint')))
    assert good,'Binding exact-control failure'

if __name__=='__main__':n7_control()
