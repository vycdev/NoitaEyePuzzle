"""Post-seal validation of saved arithmetic; no Eye data input or statistic recount."""
from study import *
from scipy.stats import mannwhitneyu,spearmanr
import bisect,warnings

def main():
 clock('Post-evaluation audit before saved-table validation');checks=0;maxerr=0
 for stage in ['PILOT','REFERENCE']:
  data=load(stage+'_SCORES.json');aucs=load('PILOT.json')['AUC'] if stage=='PILOT' else load('REFERENCE_AUC.json')
  for s,tab in aucs.items():
   for names,z in tab.items():
    a,b=names.split(' / ');x=[r['values'][s] for r in data if r['id']==a];y=[r['values'][s] for r in data if r['id']==b];U=mannwhitneyu(x,y,method='asymptotic').statistic;assert U/(len(x)*len(y))==z['directional'];checks+=1
 p=load('PILOT.json');data=load('PILOT_SCORES.json');rho_checks=0
 for s,c in p['correlations'].items():
  for arm in [None]+ARMS:
   d=data if arm is None else [q for q in data if q['id']==arm]
   for scalar in ['E8','S2','b']:
    with warnings.catch_warnings():warnings.simplefilter('ignore');r=float(spearmanr([q['values'][s] for q in d],[q['card'][scalar] for q in d]).statistic)
    expected=c['pooled'][scalar] if arm is None else c['within_arm_descriptive'][arm][scalar]
    if expected is None:assert math.isnan(r)
    else:assert abs(r-expected)<1e-12;maxerr=max(maxerr,abs(r-expected))
    rho_checks+=1
 seal=load('FINAL_SEAL.json')
 for q in seal['files']:assert pin(q['path'])==q
 # Verify interval/rank/likelihood arithmetic from saved scalar output only.
 result=load('EYE_RESULT.json');tables=load('REFERENCE_TABLES.json');lomo=load('LOMO_REFERENCE_TABLES.json');ranks_checked=0
 allcases=[(result['full'],tables)]+[(z,lomo[str(i)]) for i,z in enumerate(result['leave_one_message_out'].values())]
 for z,t in allcases:
  for a in ARMS:
   probs=[]
   for s in t['statistics']:
    x=z['values'][s];d=z['per_arm'][a][s];ref=t['arms'][a][s];xs=ref['values'];L=sum(v<x for v in xs);E=sum(v==x for v in xs)
    assert d['percentile']==100*(L+.5*E+.5)/(len(xs)+1)
    assert d['inside95']==(ref['central95'][0]<=x<=ref['central95'][1])
    assert d['inside99']==(ref['central99'][0]<=x<=ref['central99'][1])
    b=sum(x>=cut for cut in t['cuts'][s]);mass=(ref['bin_counts'][b]+1)/(len(xs)+8);assert d['rank_mass']==mass;probs.append(mass);ranks_checked+=1
   score=math.prod(probs)**(1/len(probs));assert math.isclose(score,z['rank_composite_likelihood'][a],rel_tol=1e-14)
  for key,ratio in z['pairwise_rank_composite_likelihood_ratios'].items():
   a,b=key.split(' / ');assert ratio==z['rank_composite_likelihood'][a]/z['rank_composite_likelihood'][b]
 # Synthetic IO contains exactly the declared runtime closure plus own jobs.
 allowed={q['path'] for q in load('INPUTS.json')['files']}
 supplements=[]
 for stage in ['pilot','reference']:
  io_pin=load(stage.upper()+'_CLOSED.json')['io'];actual=io_pin['path'];assert pin(actual)==io_pin;q=json.loads(Path(actual).read_text())
  extra=[r for r in q['files'] if r['path'] not in allowed and not r['path'].startswith(str(O)+os.sep)]
  assert [r['path'] for r in extra]==['/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon7_encoders_20261029.cjs']
  for r in extra:assert pin(r['path'])==r
  supplements.append(dict(stage=stage,io_pin=io_pin,lazy_dependency=extra[0]))
 assert supplements[0]['lazy_dependency']==supplements[1]['lazy_dependency']
 save('RUNTIME_CLOSURE_SUPPLEMENT.json',dict(reason='One lazy require is not loaded by the pre-simulation books-only preflight. Its exact bytes were captured in both closed runtime IO streams before analysis and sealed indirectly in FINAL_SEAL via CLOSED.json IO digests. Same published code in both stages; no scientific change.',stages=supplements))
 save('AUDIT.json',dict(pass_=True,scipy_AUC_checks=checks,scipy_Spearman_checks=rho_checks,max_Spearman_difference=maxerr,saved_rank_interval_mass_checks=ranks_checked,Eye_raw_reads=0,Eye_statistic_recounts=0,final_pins_verified=True,synthetic_IO_closure_pass=True))
 clock('Post-evaluation audit checkpoint');print(json.dumps(load('AUDIT.json')),flush=True)
if __name__=='__main__':main()
