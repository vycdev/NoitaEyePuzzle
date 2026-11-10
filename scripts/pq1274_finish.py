"""Summarize frozen puzzle reference tests and hand on model-conditional soft ties."""
from pq1274_run import *
import csv

def wilson(k,n):
 if not n:return [None,None]
 z=1.959963984540054;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [max(0,c-h),min(1,c+h)]

def run():
 clock('stage3_placements_before');status=read(R/'MAIN_STATUS.json');eye=read(R/'EYE.json');obs=eye['statistics'];arows=[];brows=[];sets={};cache={};best=[]
 if 'A' in status['completed']:
  for lang,model in itertools.product(('en','fi'),('P','T1','T2','T4')):
   a=collect('main','C0nd',lang,model);assert len(a)==4096
   for si,sname in enumerate(ASTATS):arows.append(dict(language=lang,model=model,statistic=sname,**placement(a[:,si],obs[si],24)))
 if 'B' in status['completed']:
  for law,lang,model in itertools.product(('L1249','W4','W8'),('en','fi'),MODELS):
   a=collect('main',law,lang,model);assert len(a)==16384
   cache[(law,lang,model)]=aggregate('main',law,lang,model)
   for si,sname in enumerate(ASTATS):brows.append(dict(law=law,language=lang,model=model,q=None if model=='P' else int(model[1:])/8,statistic=sname,**placement(a[:,si],obs[si],84,True)))
  for law in ('L1249','W4','W8'):
   sets[law]={}
   for sname in ASTATS:
    bylang={lang:[m for m in MODELS if next(r for r in brows if (r['law'],r['language'],r['model'],r['statistic'])==(law,lang,m,sname))['corrected_p']>=.01] for lang in ('en','fi')}
    union=[m for m in MODELS if any(m in bylang[l] for l in ('en','fi'))]
    sets[law][sname]=dict(by_language=bylang,union_models=union,q=[int(m[1:])/8 for m in union if m!='P'],independent_prose='P' in union)
   for lang in ('en','fi'):
    eligible=[r for r in brows if r['law']==law and r['language']==lang and r['statistic']=='primary' and r['model']!='P']
    fit=min(eligible,key=lambda r:(abs(r['reference_mean']-obs[0]),r['q']))
    best.append(dict(law=law,language=lang,q=fit['q'],model=fit['model'],reference_mean=fit['reference_mean'],compatible=fit['corrected_p']>=.01,rule='Smallest absolute difference of primary means; descriptive selection only'))
 reject=bool(arows) and all(r['corrected_p']<.01 for r in arows if r['statistic']=='primary')
 dump('MAIN',dict(A_free_moves_rejected=reject,A_rows=arows,B_rows=brows,q_confidence_sets=sets,best_q=best,scope='A family Bonferroni24. B each conditional key law separately:42 tests,2 tails, factor84. Language union retains q if either EN/FI not rejected; separate sets do not have joint99% coverage across different key laws.',status=status))
 clock('stage3_placements_checkpoint',free_moves_rejected=reject,q_sets={law:sets[law]['primary']['q'] for law in sets})
 # Entire distance curve is descriptive. Denominators censor each shorter body.
 with (R/'DECAY.csv').open('w') as f:
  fields=['distance','scope','eye_agreements','opportunities']+[f'{b["law"]}_{b["language"]}_q{b["q"]}' for b in best]
  wr=csv.DictWriter(f,fieldnames=fields);wr.writeheader()
  ct=read(ROOT/'data/derived/messages.json')['messages'];ct=[ct[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
  for scope,si,pp in [('primary',0,DEDUP),('raw16',1,PAIRS),('leave_E1_W1_out',2,[p for p in DEDUP if p[:2]!=(0,1)])]:
   for d in range(max(min(L[i],L[j])-l for i,j,l in pp)):
    den=sum(l+d<min(L[i],L[j]) for i,j,l in pp);eq=sum(l+d<min(L[i],L[j]) and ct[i][l+d]==ct[j][l+d] for i,j,l in pp)
    row=dict(distance=d,scope=scope,eye_agreements=eq,opportunities=den)
    for b in best:
     a=cache[(b['law'],b['language'],b['model'])];row[f'{b["law"]}_{b["language"]}_q{b["q"]}']=int(a['curve'][d,si])/a['N']
    wr.writerow(row)
 clock('stage3_decay_checkpoint')
 clock('stage4_ties_before');ties=[];accepted=[]
 if sets:
  for lang in ('en','fi'):
   for model in sets['L1249']['primary']['by_language'][lang]:
    if model!='P':accepted.append((lang,model))
 for c in eye['aligned_postdiv_agreements']:
  z=next(z for z,p in enumerate(PAIRS) if p[:2]==(c['i'],c['j']));t=c['position'];rr=[]
  for lang,m in accepted:
   a=cache[('L1249',lang,m)];n=int(a['agree'][z,t]);k=int(a['same'][z,t]);base=int(a['letters'][z,t])/a['N']
   rr.append(dict(language=lang,q=int(m[1:])/8,same_and_agree=k,agree=n,probability=k/n if n else None,unconditional_same_probability=base,monte_carlo95=wilson(k,n)))
  k=sum(r['same_and_agree'] for r in rr);n=sum(r['agree'] for r in rr);vals=[r['probability'] for r in rr if r['probability'] is not None]
  ties.append(dict(**c,probability=k/n if n else None,mixture_same_and_agree=k,mixture_agree=n,mixture_monte_carlo95=wilson(k,n),model_probability_range=[min(vals),max(vals)] if vals else None,models=rr))
 probs=[r['probability'] for r in ties if r['probability'] is not None];h16=[r['probability'] for r in ties if r['H16'] and r['probability'] is not None];dedup=[r['probability'] for r in ties if r['H16'] and r['dedup'] and r['probability'] is not None]
 tie_summary=dict(cells=len(ties),H16_cells=sum(c['H16'] for c in ties),primary_cells=sum(c['H16'] and c['dedup'] for c in ties),typical_probability_median=float(np.median(probs)) if probs else None,H16_median=float(np.median(h16)) if h16 else None,primary_median=float(np.median(dedup)) if dedup else None,accepted_language_q=[dict(language=l,q=int(m[1:])/8) for l,m in accepted])
 dump('TIES',dict(schema='POSTDIVTEXT1274-soft-ties-v1',framing=eye['framing'],law='L1249',conditioning='Local event: equal emitted glyph at this pair and aligned body position, under the listed source/key prior. Random reset label symmetry makes glyph identity irrelevant. Does not condition on the whole observed Eye pattern.',mixture='Ratio of pooled same-and-agree counts to pooled agree counts across equally sized accepted language/q cells. This is a descriptive equal-prior grid mixture, not an inferred posterior over q.',use='Optional soft preferences for equality of hidden letters at the two listed cells. Keep model sensitivity and denominators. Never impose as a hard equality, multiply98 probabilities as independent evidence, or infer a named letter. Existing hard model constraints remain authoritative.',uncertainty='Wilson95 intervals describe Monte Carlo error only. Per-model range describes grid sensitivity; neither includes arbitrary source/key-prior misspecification.',summary=tie_summary,cells=ties))
 latent=[]
 for lang,m in accepted:
  a=cache[('L1249',lang,m)];vals=collect('main','L1249',lang,m)
  latent.append(dict(language=lang,q=int(m[1:])/8,mean_same_primary=float(vals[:,3].mean()/80),mean_same_raw16=float(vals[:,4].mean()/576),mean_same_leave=float(vals[:,5].mean()/64),mean_same_full_tail=int(a['letters'].sum())/(a['N']*3611)))
 dump('TEXT_SHARING',dict(L1249_compatible_grid=latent,scope='Derived hidden-letter agreement in the accepted template plants; conditional source-model bracket, not recovered Eye text.',stateless_expected_primary='75*(1-q) exactly for the five first-child/second-child representative pairs: five forced unequal fork cells,75 later cells each differing with probability q.',stateless_q_for_12_of80=1-12/75))
 clock('stage4_ties_checkpoint',**tie_summary)
 # Frozen supplementary text-only comparison. Every slow call is foreground,
 # timed and reaped, with one numerical worker at a time.
 stateless=[]
 for lang in ('en','fi'):
  clock('stateless_batch_before',language=lang)
  out=G/f'stateless_{lang}.json'
  subprocess.run([str(G/'native'),'stateless',str(G/f'corpus_{lang}.txt'),str(out),'4096'],check=True,timeout=180)
  rows=read(out);near=min(rows,key=lambda r:abs(r['mean_primary']-12));stateless.append(dict(language=lang,best_grid=near,rows=rows))
  clock('stateless_batch_checkpoint',language=lang)
 dump('STATELESS',dict(rows=stateless,analytic_q=.84,analytic_expectation='E(primary)=75*(1-q)',scope='Same-position injective position-keyed encoders have equality iff hidden letters agree. q here is an assumed template substitution rate, not a fitted cipher key. Descriptive source-only check.'))
 dump('SUMMARY',dict(free_moves_rejected=reject,primary=12,raw16=29,leave_E1_W1_out=4,free_primary_corrected_p_range=[min(r['corrected_p'] for r in arows if r['statistic']=='primary'),max(r['corrected_p'] for r in arows if r['statistic']=='primary')] if arows else None,leave_corrected_p_range=[min(r['corrected_p'] for r in arows if r['statistic']=='leave_E1_W1_out'),max(r['corrected_p'] for r in arows if r['statistic']=='leave_E1_W1_out')] if arows else None,q_sets={law:sets[law]['primary']['q'] for law in sets},independent_prose_compatible={law:sets[law]['primary']['independent_prose'] for law in sets},ties=tie_summary,latent_sharing=latent,stateless_q=.84,readable_eye_text=False,eye_decoder_calls=0,eye_key_fits=0,hard_width_bound=None))
 clock('stage4_checkpoint')

if __name__=='__main__':run()
