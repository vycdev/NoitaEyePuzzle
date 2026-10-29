"""Post-seal seed bootstrap and catalogue diagnostics; never changes solver output."""
import itertools,json,math
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,digest,canon,history

def neighborhoods(texts,a,radius):
    import numpy as np
    if not texts:return np.zeros((0,0),dtype=bool)
    mat=np.asarray(texts,dtype=np.uint8);length=mat.shape[1]
    indicators=[np.asarray(mat==j,dtype=np.float64) for j in range(a)]
    out=np.empty((len(texts),len(texts)),dtype=bool)
    for first in range(0,len(texts),32):
        last=min(first+32,len(texts));matches=np.zeros((last-first,len(texts)))
        confusion=[[indicators[j][first:last]@indicators[k].T for k in range(a)] for j in range(a)]
        for perm in itertools.permutations(range(a)):
            np.maximum(matches,sum(confusion[j][perm[j]] for j in range(a)),out=matches)
        out[first:last]=length-matches<=radius
    return out

def choose(weights,near,texts):
    # Exact rational comparisons preserve the unchanged lexicographic ball rule.
    import numpy as np
    positive=[i for i,w in enumerate(weights) if w>0]
    if not positive:return None
    scores={i:sum(weights[j] for j in np.flatnonzero(near[i])) for i in positive}
    maximum=max(scores.values());return min(i for i,w in scores.items() if w==maximum)

def analyze(tag,results,original=None):
    import numpy as np
    packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text());p=packet['params']
    answer=json.loads((ROOT/f'generated/evaluator/packet{tag}.answer.json').read_text())
    true=canon(x for b in answer['plaintext'] for x in b);maps=[]
    for result in results:maps.append({tuple(c['plaintext']):c for c in result['classes']})
    discovered=set().union(*(set(m) for m in maps));texts=sorted(discovered);row=dict(tag=tag,replicates=len(results),classes=len(texts),requested_four_complete=len(results)==4)
    if not texts:
        return dict(**row,classification='DISCOVERY',planted_class_discovered=False,reason='No complete class in any seed',same_98ball_all_seeds=True,seed_draws=[r['stats'].get('draws') for r in results])
    # Include an undiscovered planted centre only as a zero-estimate diagnostic;
    # it is never eligible for selection or counted as a discovered class.
    texts=sorted(discovered|{true})
    draws=[r['stats'].get('draws',0) for r in results];total=sum(draws)
    # Each replicate carries its raw mean over base draws, not a normalized posterior.
    raw=[[Q(m[t]['importance_conditional_class_mass']) if t in m else Q(0) for t in texts] for m in maps]
    exactw=[[Q(m[t]['weight']) if t in m else Q(0) for t in texts] for m in maps]
    source=[next((Q(m[t]['source']) for m in maps if t in m),Q(0)) for t in texts]
    masses=[sum(rr[j]*d for rr,d in zip(raw,draws))/total for j in range(len(texts))]
    weights=[s*v for s,v in zip(source,masses)]
    if p['n']==7:
        # N7 complete coefficient tallies, used by unchanged v2 selection.
        weights=[next(ew[j] for ew in exactw if ew[j]) if any(ew[j] for ew in exactw) else Q(0) for j in range(len(texts))]
    near=neighborhoods(texts,p['a'],sum(p['lengths'])//50);selected=choose(weights,near,texts)
    planted=texts.index(true) if true in texts else None;z=sum(weights)
    seedpost=[];seedball=[];seedselected=[]
    for result,rr in zip(results,raw):
        ww=[s*v for s,v in zip(source,rr)];zz=sum(ww)
        norm=np.asarray([float(w/zz) if zz else 0. for w in ww]);seedpost.append(norm);seedball.append(near@norm)
        ret=canon(x for b in result['selected_text'] or [] for x in b);seedselected.append(texts.index(ret) if ret in texts else None)
    post=np.asarray([float(w/z) if z else 0. for w in weights]);ball=near@post
    selected_signature=[tuple(np.flatnonzero(near[i])) if i is not None else None for i in seedselected]
    same=all(x==selected_signature[0] for x in selected_signature)
    def sd(values):return float(np.std(values,ddof=1)) if len(values)>1 else None
    boot=[]
    scale=max((w for ew in exactw for w in ew),default=Q(0))
    seedraw=np.asarray([[float(source[j]*rr[j]/scale) if scale else 0. for j in range(len(texts))] for rr in raw])
    for sample in itertools.product(range(len(results)),repeat=len(results)):
        dd=sum(draws[i] for i in sample)
        wm=sum(seedraw[i]*draws[i] for i in sample)/dd
        zz=wm.sum();pp=wm/zz if zz else wm;boot.append(near@pp)
    boot=np.asarray(boot);delta=None;lower=None;spread=None
    if selected is not None and planted is not None:
        delta=float(ball[selected]-ball[planted]);deltas=boot[:,selected]-boot[:,planted]
        lower=float(np.quantile(deltas,.025));spread=sd([b[selected]-b[planted] for b in seedball])
    old=None
    if original is not None:
        oldtext=canon(x for b in original['selected_text'] or [] for x in b);old=texts.index(oldtext) if oldtext in texts else None
    # Frozen protocol says reversal of the original CHOICE. The pooled winner
    # can be a third centre whose ball contains the planted class; comparing
    # only the old centre against the planted centre would miss that reversal.
    reversal=old is not None and selected is not None and sum(weights[j] for j in np.flatnonzero(near[old]))<sum(weights[j] for j in np.flatnonzero(near[selected]))
    success=selected is not None and planted is not None and bool(near[selected,planted])
    cause=None
    if true not in discovered:cause='DISCOVERY'
    elif not same or reversal:cause='NOISE'
    elif not success and len(results)==4 and delta is not None and delta>(spread or 0) and lower>0:cause='INFORMATION'
    elif not success:cause='UNRESOLVED'
    classrows=[]
    for j,t in enumerate(texts):
        vals=[float(rr[j]) for rr in raw]
        classrows.append(dict(plaintext=t,pooled_conditional_mass=str(masses[j]),pooled_posterior=float(post[j]),seed_conditional_mass=vals,seed_mass_sd=sd(vals),seed_posterior=[float(pp[j]) for pp in seedpost],seed_posterior_sd=sd([pp[j] for pp in seedpost])))
    save(f'generated/analysis/classes{tag}.json',classrows)
    compact=dict(**row,classification=cause,pooled_success=success,planted_class_discovered=true in discovered,
        same_98ball_all_seeds=same,seed_draws=draws,seed_selected_center_hashes=[digest_text(texts[i]) if i is not None else None for i in seedselected],
        seed_selected_distances=[None if i is None else min(sum(x!=perm[y] for x,y in zip(true,texts[i])) for perm in itertools.permutations(range(p['a']))) for i in seedselected],
        pooled_selected_center_sha256=digest_text(texts[selected]) if selected is not None else None,
        pooled_selected_class_posterior=float(post[selected]) if selected is not None else None,
        pooled_planted_class_posterior=float(post[planted]) if planted is not None else None,
        selected_minus_planted_ball_mass=delta,seed_delta_sd=spread,bootstrap_delta_95=[float(np.quantile(boot[:,selected]-boot[:,planted],q)) for q in (.025,.975)] if selected is not None and planted is not None else None,
        reversal_of_original_choice=reversal,exact_N9_class_posterior='UNKNOWN: sampled base catalogue is not exhaustive' if p['n']!=7 else 'exact coefficient tally',
        class_mass_receipt_sha256=digest(ROOT/f'generated/analysis/classes{tag}.json'))
    for name,i in [('selected',selected),('planted',planted),('original',old)]:
        if i is None:continue
        compact[name+'_ball']=dict(pooled_mass=float(ball[i]),seed_masses=[float(b[i]) for b in seedball],seed_sd=sd([b[i] for b in seedball]),bootstrap95=[float(np.quantile(boot[:,i],q)) for q in (.025,.975)],classes=int(near[i].sum()))
    return compact

def digest_text(text):
    import hashlib
    return hashlib.sha256(bytes(text)).hexdigest()

def main():
    clock('stage1_analysis_before');compute=json.loads((ROOT/'STAGE1_COMPUTE.json').read_text());rows=[]
    from experiment316 import TAGS,MISSES
    for tag in TAGS+[197450000]:
        entries=[r for r in compute['rows'] if r['tag']==tag]
        if not entries:
            rows.append(dict(tag=tag,replicates=0,classification='NOT RUN',reason='Stage1 time limit'));continue
        results=[json.loads((ROOT/f"generated/solver/{r['stem']}.output.json").read_text()) for r in entries]
        original=None;path=REPO/f'results/ciphertext_only_rung_n9_20261029/generated/solver/n9dev{tag}.output.json'
        if tag<316000000 and tag!=197450000 and path.exists():original=json.loads(path.read_text())
        row=analyze(tag,results,original);rows.append(row)
        print(json.dumps(row),flush=True)
    save('STAGE1.json',dict(status='PARTIAL_TIME_LIMIT',rows=rows,original289_misses={r['tag']:r['classification'] for r in rows if r['tag'] in MISSES},checkpoint=clock('stage1_checkpoint')))

if __name__=='__main__':main()
