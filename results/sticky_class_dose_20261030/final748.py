from common748 import *
def score_lower(w,l,n,alpha=.05):
 """One-sided paired score bound, nuisance fitted under each difference.

 Marginal event intervals and McNemar tests are exact. This score bound has
 nominal95% coverage, not finite-sample exact coverage; frozen before screen.
 """
 from scipy.optimize import brentq
 from scipy.stats import norm
 if not n:return None
 d=(w-l)/n;z=norm.isf(alpha)
 def test(delta):
  m=w+l;h=w-l;b=m+h*delta;c=h*delta-(n-m)*delta*delta
  q=(b+math.sqrt(max(0,b*b-4*n*c)))/(2*n);q=min(1,max(abs(delta),q));var=q-delta*delta
  return (d-delta)*math.sqrt(n/var) if var>0 else 0 if d==delta else math.inf
 if d<=-1:return -1.
 return float(brentq(lambda x:test(x)-z,-1+1e-12,d-1e-12))
def holds(w,l,n):
 if not n:return False
 d=(w-l)/n;delta=-.02;m=w+l;h=w-l;b=m+h*delta;c=h*delta-(n-m)*delta*delta;q=(b+math.sqrt(max(0,b*b-4*n*c)))/(2*n);q=min(1,max(abs(delta),q));var=q-delta*delta
 return d>=delta and (d-delta)*math.sqrt(n/var)>=1.6448536269514722
def write_ledger(z,path=P/'CONTROL_LEDGER.json'):
 save(path.name,z,path.parent);save(path.name+'.seal',dict(sha256=sha(path)),path.parent)
def state(path=P/'CONTROL_LEDGER.json'):
 z=load(path);seal=load(str(path)+'.seal');assert sha(path)==seal['sha256'];rep=load(P/'REPAIRS.json') if path==P/'CONTROL_LEDGER.json' else z['repairs'];assert z['repairs']==rep
 return z
def decision(ds,st):
 rep=st['repairs'];bad=any(x['class']=='VERDICT' and x['status']!='DONE' for x in st['items']) or st.get('validation_mismatches',0)>0
 if bad or len(rep['post_main_no_value'])>2 or len(rep['wrong_value'])>2 or len(rep['formatting'])>3:return 'FAILED_CONTROL'
 if not st['complete']:return 'INCOMPLETE'
 if not st['selected']:return 'NO_FLAT_DOSE'
 if not st['instrument_pass']:return 'INSTRUMENT_WEAK'
 if not st['reachable']:return 'UNPOWERED'
 eligible=[d for d in ds if not d['Omega_OUT']]
 if any(d['corner_K0_p']<.01 and d['corner_null_p']<.01 and d['J_median']>=-5 for d in eligible):return 'FLAT_GAINS'
 if any(d['difference_lower95']>=-.02 and d['J_median']>=-5 for d in eligible):return 'FLAT_HOLDS'
 if eligible and all(d['J_median']<-5 for d in eligible):return 'LEVEL_COSTS_MAP'
 if any(d['J_median']>=-5 for d in eligible) and not any(d['difference_lower95']>=-.02 and d['J_median']>=-5 for d in eligible):return 'LEVEL_COSTS_CORNER'
 return 'MIXED'
def from_counts(w,l,n,wn,ln,nn,j,st,arm='X',out=False):
 from scipy.stats import binom
 ds=dict(arm=arm,corner_K0_p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.,corner_null_p=float(binom.sf(wn-1,wn+ln,.5)) if wn+ln else 1.,J_median=j,difference_lower95=score_lower(w,l,n),Omega_OUT=out)
 return decision([ds],st),ds
def finalize(rows,arms,ledger=P/'CONTROL_LEDGER.json',allocation=None):
 st=state(ledger);validation=validate(rows,allocation,arms);out={};summ=summarize(rows,['K0','R_6_3',*arms] if any(r['id']=='R_6_3' for r in rows) else ['K0',*arms]);primitives=[]
 for a in arms:
  out[a]={}
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];n=[r for r in rows if r['id']==a+'_NULL' and (lang=='all' or r['language']==lang)]
   if not v:continue
   pk=paired(rows,a,'K0','C5',lang);pn=paired(rows,a,a+'_NULL','C5',lang);dj=delta(rows,a,'K0',lang=lang);lower=score_lower(pk['wins'],pk['losses'],pk['n']);s=summ[a+'/'+lang]
   _,ds=from_counts(pk['wins'],pk['losses'],pk['n'],pn['wins'],pn['losses'],pn['n'],dj['median'],st,a,s['Omega_band']['OUT']);assert ds['difference_lower95']==lower
   out[a][lang]=dict(primitives=ds,paired_C5_K0=pk,paired_C5_own_null=pn,paired_J=dj,paired_E_K0=paired(rows,a,'K0','E',lang),paired_E_own_null=paired(rows,a,a+'_NULL','E',lang),difference_lower95_method='paired score; nominal one-sided95, nuisance fitted under difference; marginal event intervals and paired discordance tails exact',own_null_band_cross=I.cross_table(pairs(rows,a,a+'_NULL',lang)),corner_b_report_only=paired(rows,a,'K0','C5_b',lang))
   if lang=='all':primitives.append(ds)
 label=decision(primitives,st)
 return dict(label=label,validation=validation,state=st,groups=summ,arms=out,row_order=[a for a in ORDER if a in ['K0','R_6_3',*arms]]+[a+'_NULL' for a in ['K0','R_6_3',*arms] if any(r['id']==a+'_NULL' for r in rows)],weights_applied={},scoreboard='lead after review; no Eye key bits removed')
def render(z):
 lines=[z['label'],'','|Scope|Arm|n|Total2–12 mean|S2|E8|J|C5 [exact95]|E [exact95]|','|---|---|---:|---:|---:|---:|---:|---|---|']
 for lang in ('all','en','fi'):
  for a in z['row_order']:
   q=z['groups'].get(a+'/'+lang)
   if q:lines.append('|'+ '|'.join(map(str,[lang,a,q['n'],round(q['total']['mean'],4),q['S2']['median'],q['E8']['median'],q['J']['median'],str(q['C5']['count'])+' '+str(q['C5']['exact95']),str(q['E']['count'])+' '+str(q['E']['exact95'])]))+'|')
 return '\n'.join(lines)+'\n'
def report(rows,arms,base=P,name='TABLES',ledger=P/'CONTROL_LEDGER.json',allocation=None):
 z=finalize(rows,arms,ledger,allocation);save(name+'.json',z,base);(base/(name+'.md')).write_text(render(z));return z
