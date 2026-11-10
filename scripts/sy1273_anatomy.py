"""Post-seal equation purity; no search, tuning, or fresh validation."""
from sy1273_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment

def main():
    assert (R/'SEAL1273.json').exists();clock('post_seal_anatomy');rows=[];rs=rules().banks(83,27)
    cases=read(R/'INPUTS1273.json')['cases']
    for c in cases:
        if c['type']!='plant':continue
        p=read(ROOT/c['input']['path']);ans=read(ROOT/c['answer']['path']);o=read(G/'outputs'/(c['tag']+'.json'))
        bands={k:dict(observations=0,planted_equations=0,fitted_equations=0,
                      selected_true_equations=0,selected_false_equations=0)
               for k in ('0-9','10-29','30-59','60-99','100-135')}
        for text,ct in zip(p['crib'],p['ciphertext']):
            for t,(a,y) in enumerate(zip(text,ct)):
                b=next(v for k,v in bands.items() if int(k.split('-')[0])<=t<=int(k.split('-')[1]))
                true=(ans['q'][y]-rs[a]-t)%83==0
                fit=(o['pi'][y]-o['offsets'][a]-t)%83==0
                b['observations']+=1;b['planted_equations']+=true;b['fitted_equations']+=fit
                b['selected_true_equations']+=fit and true
                b['selected_false_equations']+=fit and not true
        for b in bands.values():b['selected_equation_purity']=b['selected_true_equations']/max(1,b['fitted_equations'])
        true=sum(b['planted_equations'] for b in bands.values());fit=sum(b['fitted_equations'] for b in bands.values())
        overlap=sum(b['selected_true_equations'] for b in bands.values())
        grouped=collections.defaultdict(list)
        for bi,(text,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
            for t,(a,y) in enumerate(zip(text,ct)):grouped[a,y,t%83].append((bi,t))
        false_groups=[]
        for (a,y,t),locations in grouped.items():
            if (o['pi'][y]-o['offsets'][a]-t)%83==0 and (ans['q'][y]-rs[a]-t)%83:
                false_groups.append(dict(letter=a,glyph=y,depth_mod83=t,multiplicity=len(locations),locations=locations))
        false_groups.sort(key=lambda z:(-z['multiplicity'],z['letter'],z['glyph'],z['depth_mod83']))
        votes=np.zeros((27,83),dtype=np.int64)
        for text,ct in zip(p['crib'],p['ciphertext']):
            for t,(a,y) in enumerate(zip(text,ct)):votes[a,(ans['q'][y]-t)%83]+=1
        ri,oi=linear_sum_assignment(-votes);best_true_names=int(votes[ri,oi].sum())
        rows.append(dict(tag=c['tag'],bands=bands,planted_score=true,fitted_score=fit,
            overlap=overlap,selected_false=fit-overlap,missed_true=true-overlap,
            selected_equation_purity=overlap/max(1,fit),fitted_minus_planted=fit-true,
            exact_best_score_with_true_names_and_free_distinct_offsets=best_true_names,
            fitted_minus_best_true_name_score=fit-best_true_names,
            distinct_equations=len(grouped),max_equation_multiplicity=max(map(len,grouped.values())),
            largest_selected_false_groups=false_groups[:12]))
    dump('ANATOMY1273',dict(utc=utc(),post_seal=True,rows=rows,
        distinction='A never-touched card is sufficient for a planted equation; a previously touched card can also satisfy it after cancellation. This receipt measures exact planted-equation purity, separately from the conservative never-touched fraction.'))
    print(json.dumps(rows),flush=True)
if __name__=='__main__':main()
