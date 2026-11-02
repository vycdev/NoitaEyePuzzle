"""True exact top50 bins; stronger completion of the task's sampler control."""
import order912 as s
import independent912 as ind
import collections,subprocess,math,json
from scipy.stats import chi2

def run():
 s.clock('stage4_exact_top50_before');copy=s.json.loads((s.G/'EXACT50_COPY.json').read_text());assert copy['status']=='PASS';selected={}
 for row in copy['settings']:
  alpha=row['alpha'];name=list(s.ORDERS)[row['order']];ident=s.sid('RECENCY_COPY',alpha,name)
  assert row['evaluated']+row['pruned']==12818912
  assert row['maximum_pruned_upper_bound']<row['minimum_top50_probability']/1.00001
  selected[ident]=row['top']
 rows=[];rankings=[]
 for law,alpha,name,order in s.settings():
  ident=s.sid(law,alpha,name)
  if alpha is None:
   out=collections.defaultdict(s.F);oo=s.draft_orders(law,order)
   for o in oo:
    for key,p in ind.histories(o,law=='EW_PREFIX').items():out[key]+=p/len(oo)
   assert sum(out.values())==1
   top=sorted(out.items(),key=lambda kv:(kv[1],kv[0]),reverse=True)[:50]
   selected[ident]=[dict(key=[0]*(8-len(key))+list(key),probability=float(p),exact=str(p)) for key,p in top]
  top=selected[ident];query=s.G/('query_'+ident+'.txt');query.write_text('\n'.join(' '.join(map(str,b['key'])) for b in top)+'\n')
  for b in top:
   p=s.probability(b['key'],law,alpha,order);assert abs(p-b['probability'])<max(p,1e-300)*1e-11
  output=s.G/('exactcheck_'+ident+'.json');s.clock('exact_sampler_setting_before',id=ident)
  if not output.exists():
   with (s.G/('exactcheck_'+ident+'.log')).open('w') as f:subprocess.run([str(s.G/'query_sampler912'),str(s.LAWS.index(law)),str(alpha or 0),str(list(s.ORDERS).index(name)),str(s.seed(912,'exact_top50_check',ident)),str(2**22),str(query),str(output),'marginal_topology'],stdout=f,stderr=f,check=True,timeout=1800)
  data=json.loads(output.read_text());probs=[b['probability'] for b in top];probs.append(1-sum(probs));ex=[p*data['n'] for p in probs];stat=sum((a-b)**2/b for a,b in zip(data['counts'],ex));pval=float(chi2.sf(stat,50))
  row=dict(id=ident,n=data['n'],exact_top50=True,statistic=stat,df=50,p=pval,pass_control=pval>=.01,min_expected=min(ex),seconds=data['seconds'],counts=data['counts'],top=top)
  rows.append(row);s.write('EXACT_TOP50_CONTROLS.json',dict(status='RUNNING',rows=rows));s.clock('exact_sampler_setting_complete',id=ident,p=pval,pass_control=pval>=.01)
 good=all(r['pass_control'] for r in rows);s.write('EXACT_TOP50_CONTROLS.json',dict(status='PASS' if good else 'FAILED_CONTROL',rows=rows,copy_enumeration={k:v for k,v in copy.items() if k!='settings'},copy_ranking_proofs=[{k:v for k,v in row.items() if k!='top'} for row in copy['settings']],minimum_p=min(row['p'] for row in rows)))
 c=json.loads((s.P/'CONTROLS.json').read_text());c['exact_top50_completion']=dict(status='PASS' if good else 'FAILED_CONTROL',settings=len(rows),minimum_p=min(row['p'] for row in rows),receipt='EXACT_TOP50_CONTROLS.json');c['status']='PASS' if good and c['all24_controls_pass'] else 'FAILED_CONTROL';s.write('CONTROLS.json',c)
 s.clock('stage4_exact_top50_complete',status='PASS' if good else 'FAILED_CONTROL')
if __name__=='__main__':run()
