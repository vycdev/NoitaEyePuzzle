import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
def eye_map():
 r=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');H=[]
 for g in r['passage_only']['classes']:
  a=g[0]
  for b in g[1:]:H.append(dict(i=a['body'],j=b['body'],start=a['position'],other_start=b['position'],length=1))
 return H

def main():
 t0=time.monotonic();clock('stage4_before');seal=load(P/'STAGE3_SEAL.json');assert sha(P/'MODELS.json')==seal['models_sha'];assert sha(P/'GATES.json')==seal['gates_sha'];assert not(P/'SITE_SCORES.json').exists(),'Eye feature extraction is one-shot'
 assert all(sha(P/n)==seal["code"][n]for n in("common758.py","model758.py","stage3_758.py","stage4_758.py")),"frozen science code changed"
 models=load(P/'MODELS.json');gates=load(P/'GATES.json');ss=load(O/'SITES.json')['surviving'];ev=features(None,eye_map(),ss);assert len(ev)==73
 pp={k:score(m,[e['x']for e in ev]).tolist()for k,m in models.items()};held=collections.defaultdict(list)
 for q in stream(G/'heldout_predictions.jsonl'):held[q['fit']].append(q['row'])
 groups={'pooled':list(range(len(ev))),'E1W1':[k for k,e in enumerate(ev)if(e['i'],e['j'])==(0,1)],'E4E5':[k for k,e in enumerate(ev)if(e['i'],e['j'])==(6,8)],'rest':[k for k,e in enumerate(ev)if(e['i'],e['j'])not in((0,1),(6,8))]}
 groups.update({'bin'+str(b):[k for k,e in enumerate(ev)if e['bin']==b]for b in range(5)})
 results={};tails={}
 for group,ix in groups.items():
  out={};means=[]
  for name,vals in pp.items():
   v=float(np.mean([vals[k]for k in ix]))if ix else None
   if name.startswith('machine/'):means.append(v)
   fits=gates['score'][name]
   for m,g in fits.items():
    lo,hi=interval(v,g['residual_interval']);out[name+'/'+m]=dict(estimate=v,lower=lo,upper=hi,calibration_n=g['calibration_n'])
  results[group]=dict(n=len(ix),estimate=float(np.mean(means)),lower=min(v['lower']for v in out.values()),upper=max(v['upper']for v in out.values()),heldout_fits=out,interval_scope='Whole-block conformal residuals reused for subgroup; subgroup coverage unvalidated'if group!='pooled'else'Widest union over frozen heldout fits')
 pooled=results['pooled'];lowq={};highq={}
 for machine in MACHINES:
  key='machine/'+machine+'/'+machine;rr=held[key];low=[r['estimate']for r in rr if r['t']<=.35];high=[r['estimate']for r in rr if r['t']>=.60]
  lowq[machine]=float(np.quantile(low,.975))if low else 1.;highq[machine]=float(np.quantile(high,.025))if high else 0.
  v=pooled['heldout_fits'][key]['estimate'];tails[machine]=dict(heldout_fit_eye=v,low_n=len(low),high_n=len(high),low_q975=lowq[machine],high_q025=highq[machine],midrank_low=(sum(x<v for x in low)+.5*sum(x==v for x in low))/len(low)if low else None,midrank_high=(sum(x<v for x in high)+.5*sum(x==v for x in high))/len(high)if high else None)
 eye=dict(estimate=pooled['estimate'],lower=pooled['lower'],upper=pooled['upper'],low_q975=lowq,high_q025=highq)
 scores=[]
 for k,e in enumerate(ev):
  p=float(np.mean([pp['machine/'+m][k]for m in MACHINES]));scores.append(dict(event=k,site=[e['i'],e['j'],e['c']],aliases=e['aliases'],lag=e['lag'],bin=e['bin'],features=e['x'],score=p))
 bysite={tuple(h):r for r in scores for h in r['aliases']};site_scores=[dict(site=h,event=bysite[tuple(h)]['event'],score=bysite[tuple(h)]['score'])for h in ss]
 save('SITE_SCORES.json',dict(conditional_on_model=True,evidence_for_single_letter=False,feature_names=FEATURES,one_Eye_feature_pass=True,events=scores,probabilities_by_fit=pp,sites=site_scores,site_count=len(ss),event_count=len(ev)))
 save('EYE_ESTIMATES.json',dict(groups=results,tails=tails,eye=eye,conditional='Synthetic fitted event classifier; unusable as evidence if gate fails',point_estimate='Mean of three leave-machine-out event probabilities; widest interval over all heldout fits binds'))
 z=finalizer(next(iter(held.values())),eye);save('VERDICT.json',z);(P/'VERDICT.txt').write_text(render(z));checkpoint('stage4',t0,status='PASS',label=z['label'],eye=eye)
if __name__=='__main__':main()
