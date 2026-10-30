"""Post-seal diagnostics. Frozen316 classifier plus preregistered stability rule."""
import hashlib,itertools,json
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,canon
from pool349 import pooled_data,neighborhoods,bootstrap,quantile
from solver_single349 import ball_center

def digest_text(t):return hashlib.sha256(bytes(t)).hexdigest()

def analyze(tag,results,original=None):
    import numpy as np
    p=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())['params']
    answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
    true=canon(x for b in answer['plaintext'] for x in b)
    maps,discovered,draws,source,masses,weights,rows=pooled_data(results)
    if not discovered:return dict(tag=tag,classification='DISCOVERY',planted_class_discovered=False,pooled_success=False,seed_selected_distances=[None]*len(results),seed_selected_center_hashes=[None]*len(results))
    selected=ball_center({t:w for t,w in weights.items() if w},p['a'],sum(p['lengths'])//50) if any(weights.values()) else None
    texts=sorted(set(discovered)|{true});source.setdefault(true,Q(0));masses.setdefault(true,Q(0));weights.setdefault(true,Q(0))
    near=neighborhoods(texts,p['a'],sum(p['lengths'])//50);si=texts.index(selected) if selected is not None else None;ti=texts.index(true);z=sum(weights.values())
    posterior=np.asarray([float(weights[t]/z) if z else 0 for t in texts]);ball=near@posterior
    exactraw=[[source[t]*Q(m[t]['importance_conditional_class_mass']) if t in m else Q(0) for t in texts] for m in maps]
    scale=max((v for rr in exactraw for v in rr),default=Q(0));raw=np.asarray([[float(v/scale) if scale else 0 for v in rr] for rr in exactraw])
    candidates=[i for i,t in enumerate(texts) if weights[t]]
    boot,multiplicities,winners=bootstrap(raw,draws,near,candidates)
    seedcentres=[canon(x for b in result['selected_text'] or [] for x in b) for result in results]
    seedindices=[texts.index(t) if t in texts else None for t in seedcentres]
    signatures=[None if i is None else tuple(np.flatnonzero(near[i])) for i in seedindices]
    same=all(x==signatures[0] for x in signatures);agreement=0 if si is None else sum(i is not None and np.array_equal(near[i],near[si]) for i in seedindices)
    success=si is not None and bool(near[si,ti]);lower=None;delta=None;interval=None
    if si is not None:
        delta=float(ball[si]-ball[ti]);diff=boot[:,si]-boot[:,ti];interval=[quantile(diff,multiplicities,q) for q in (.025,.975)];lower=interval[0]
    old=None;reversal=False
    if original:
        t=canon(x for b in original['selected_text'] or [] for x in b)
        if t in texts:
            old=texts.index(t)
            reversal=si is not None and sum(weights[texts[j]] for j in np.flatnonzero(near[old]))<sum(weights[texts[j]] for j in np.flatnonzero(near[si]))
    stable_information=len(results)==8 and agreement>=7 and not success and lower is not None and lower>0
    seedz=raw.sum(axis=1);seedballs=np.divide(raw@near.T,seedz[:,None],out=np.zeros((len(results),len(texts))),where=seedz[:,None]!=0)
    spread=float(np.std(seedballs[:,si]-seedballs[:,ti],ddof=1)) if si is not None and len(results)>1 else None
    cause=None
    if true not in discovered:cause='DISCOVERY'
    elif stable_information:cause='STABLE-INFORMATION'
    elif not same or reversal:cause='NOISE'
    elif not success and len(results)==4 and delta is not None and delta>(spread or 0) and lower>0:cause='INFORMATION'
    elif not success:cause='UNRESOLVED'
    def distance(t):return min(sum(x!=perm[y] for x,y in zip(true,t)) for perm in itertools.permutations(range(p['a']))) if t else None
    save(f'generated/analysis/classes{tag}.json',rows)
    out=dict(tag=tag,replicates=len(results),classes=len(discovered),classification=cause,pooled_success=success,
        planted_class_discovered=true in discovered,planted_class_discovered_conditional_mass=str(masses[true]),pooled_planted_class_posterior=float(posterior[ti]),
        seed_draws=draws,seed_selected_center_hashes=[digest_text(t) if t else None for t in seedcentres],seed_selected_distances=[distance(t) for t in seedcentres],
        pooled_selected_center_sha256=digest_text(selected) if selected else None,pooled_selected_distance=distance(selected),
        selected_ball=dict(pooled_mass=float(ball[si]) if si is not None else None),planted_ball=dict(pooled_mass=float(ball[ti])),
        selected_minus_planted_ball_mass=delta,seed_delta_sd=spread,bootstrap_delta_95=interval,same_98ball_all_seeds=same,agreement_with_pooled_ball=agreement,
        reversal_of_original_choice=reversal,bootstrap_ordered_resamples=len(results)**len(results),bootstrap_compressed_resamples=len(multiplicities),
        exact_N9_class_posterior='UNKNOWN: incomplete sampled base catalogue',class_mass_receipt_sha256=digest(ROOT/f'generated/analysis/classes{tag}.json'))
    # Radius table is descriptive, never used in recovery selection.
    if stable_information:
        radii=[]
        for radius in [9,19,48]:
            nn=near if radius==9 else neighborhoods(texts,p['a'],radius)
            scores={i:sum(weights[texts[j]] for j in np.flatnonzero(nn[i])) for i in candidates}
            maximum=max(scores.values());ii=min(i for i,v in scores.items() if v==maximum)
            radii.append(dict(radius=radius,best_ball_pooled_mass=float(maximum/z),center_sha256=digest_text(texts[ii]),center_distance_from_planted=distance(texts[ii])))
        out['radius_table']=radii
    return out
