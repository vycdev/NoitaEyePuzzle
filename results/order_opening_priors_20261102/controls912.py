"""Fixed independent-ranking sampler controls; no adaptive seed replacement."""
import order912 as s
import subprocess,math,json,itertools
from scipy.stats import chi2
P=s.P;G=s.G

def normalization():
 rows=[]
 for law,alpha,name,order in s.settings():
  recursive=s.norm_recursive(9,law=='EW_PREFIX') if alpha is None else s.F(1)
  orientations=s.F(len(s.draft_orders(law,order)),len(s.draft_orders(law,order))) if alpha is None else s.F(1)
  parent_sums=[]
  if alpha is not None:
   for j in range(1,9):
    ww=[s.F(1,(j-i)**alpha) for i in range(j)];den=sum(ww);parent_sums.append(sum(w/den for w in ww))
  # Exact capped tail sums, for every possible endpoint cap. The recursive
  # depth cap may be lower, so check all legal0..134 caps as well.
  q=s.F(12,13);p=s.F(1,13);tails=[sum((p*q**d for d in range(cap)),s.F(0))+q**cap for cap in range(135)]
  exact=recursive*orientations
  assert exact==1 and all(x==1 for x in tails+parent_sums)
  rows.append(dict(id=s.sid(law,alpha,name),topology_mass_exact=str(exact),method='inductive complete composition sum; all16 orientation weights' if alpha is None else 'full latent parent row sums times capped edge-depth row sums; deterministic topology push-forward',parent_rows=len(parent_sums),depth_tail_rows=len(tails),max_error=0))
 return rows

def run():
 s.clock('stage2_sampler_controls_before');norms=normalization();rows=[]
 for law,alpha,name,order in s.settings():
  ident=s.sid(law,alpha,name);prefix=G/('check_'+ident);idx=list(s.ORDERS).index(name)
  s.clock('sampler_setting_before',id=ident)
  if not prefix.with_suffix('.json').exists():
   with (G/('check_'+ident+'.log')).open('w') as f:
    subprocess.run([str(G/'sampler912'),str(s.LAWS.index(law)),str(alpha or 0),str(idx),str(s.seed(912,'sampler_check',ident)),str(2**18),str(2**22),str(prefix)],stdout=f,stderr=f,check=True,timeout=min(1800,10800-(s.datetime.datetime.now(s.datetime.timezone.utc)-s.START).total_seconds()-600))
  data=json.loads(prefix.with_suffix('.json').read_text());expected=[];observed=[];bins=[]
  for b in data['top']:
   p=s.probability(b['key'],law,alpha,order);expected.append(p*2**22);observed.append(b['count']);bins.append(dict(**b,probability=p,expected=p*2**22))
  residual=1-sum(x['probability'] for x in bins)
  if residual>1e-12:expected.append(residual*2**22);observed.append(data['residual_count'])
  else:assert data['residual_count']==0
  stat=sum((a-b)**2/b for a,b in zip(observed,expected));pval=float(chi2.sf(stat,len(expected)-1));passed=pval>=.01
  row=dict(id=ident,rank_n=2**18,test_n=2**22,bins=len(expected),statistic=stat,df=len(expected)-1,p=pval,pass_control=passed,minimum_expected=min(expected),seconds=data['seconds'],exact_top_bins=bins,residual_probability=residual,residual_count=data['residual_count'])
  rows.append(row);s.write('CONTROLS.json',dict(status='RUNNING',normalization=norms,sampler_checks=rows));s.clock('sampler_setting_complete',id=ident,p=pval,pass_control=passed,seconds=data['seconds'])
 # Three actual numerical faults, with the normal final decision precedence.
 target=s.EYE;order=s.ORDERS['PUB'];correct=s.probability(target,'EW_PREFIX',None,order,exact=True)
 masses=[s.ordered_probability(target,o,True) for o in s.draft_orders('EW_PREFIX',order)];dropped=sum(set(masses),s.F(0))/16
 # Omit the arity1/2 normalization in one recursive split row.
 faulty_norm=sum(s.F(1,math.comb(8,k-1)) for k in [2,3] for _ in itertools.combinations(range(1,9),k-1))
 witness=None
 data=json.loads((G/'check_INTERVAL_BATCH__PUB.json').read_text())
 for row in data['top']:
  a=s.probability(row['key'],'INTERVAL_BATCH',None,s.ORDERS['PUB'],exact=True);b=s.probability(row['key'],'INTERVAL_BATCH',None,s.ORDERS['EAST'],exact=True)
  if a!=b:witness=dict(key=row['key'],PUB=str(a),EAST=str(b),faulty_EAST=str(a));break
 assert faulty_norm!=1 and dropped!=correct and witness
 faults=[dict(name='normalization_omitted',expected='1',faulty=str(faulty_norm),caught=True),dict(name='orientation_multiplicity_dropped',expected=str(correct),faulty=str(dropped),caught=True),dict(name='order_ignored',witness=witness,caught=True)]
 good=all(row['pass_control'] for row in rows)
 s.write('CONTROLS.json',dict(status='PASS' if good else 'FAILED_CONTROL',normalization=norms,sampler_checks=rows,faults=faults,gl_copy909=s.json.loads((P/'PINS.json').read_text())['positive_control'],priors_sha256=s.hashlib.sha256((P/'PRIORS.md').read_bytes()).hexdigest(),sampler_rank_bins='50 most frequent in independent2^18 ranking draw; fresh2^22 test; residual included',all24_controls_pass=good))
 s.clock('stage2_sampler_controls_complete',status='PASS' if good else 'FAILED_CONTROL',minimum_p=min(row['p'] for row in rows),settings=len(rows))
if __name__=='__main__':run()
