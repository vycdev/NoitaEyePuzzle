"""Serial staged genealogy census. Public books/synthetic data only."""
import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[key]='1'
import collections, datetime, hashlib, json, math, pathlib, sys, time
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
import genealogy893 as g
r=g.r
START=datetime.datetime.fromisoformat('2026-11-02T10:07:13+00:00')
def write(name,x):(P/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 rec=dict(stage=stage,utc=now.isoformat(),awake_seconds_conservative=elapsed,**kw)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 assert elapsed<10800,'10800-second awake cap'
 print(json.dumps(rec),flush=True)
 return rec
def active():return json.loads((P/'TREE_CENSUS.json').read_text())['active_grids']
def settings(grids=None):
 for law,grid in (grids or active()).items():
  for mu in grid:yield law,tuple(mu) if isinstance(mu,list) else mu
def sid(law,mu):return g.setting(law,mu) if not isinstance(mu,tuple) else f'{law}_K{mu[0]}_mu{mu[1]:02d}'
def cell(law,mu,source):return sid(law,mu)+':'+source
def price(x,n):return -math.log2(x/n) if x else None
def card_price(x,n):return {'matches':x,'n':n,'empirical_price_bits':price(x,n),'zero_count_95pct_price_lower_bound_bits':-math.log2(-math.expm1(math.log(.05)/n)) if not x else None}
def census_cell(law,mu):
 shapes=collections.Counter();single=above=cert=upper=card=labelled=0;records=[]
 for i in range(4096):
  tree=g.tree_for(law,mu,i,'r1|tree-census');f=g.frontier(tree);a,b=g.reach(tree)
  sh=g.shape(tree);shapes[sh]+=1;single+=sum(len(x)==1 for x in f)>=2;above+=max(map(len,f))<=4;cert+=a;upper+=b;card+=g.card(tree);labelled+=tree==g.SUPPLIED
  records.append({'index':i,'tree':tree,'shape':sh,'certified':a,'upper':b,'card':g.card(tree)})
 with (G/(sid(law,mu)+'_trees.jsonl')).open('w') as f:
  for row in records:f.write(json.dumps(row,separators=(',',':'))+'\n')
 return {'n':4096,'frontier_shapes':dict(shapes),'two_or_more_singletons':single,'two_or_more_singletons_share':single/4096,'no_frontier_above_four':above,'certified_all_MAPW_tree_witness':cert,'tree_only_satisfiable_share_lower_bound':cert/4096,'capacity_relaxation_upper':upper,'uncertified_gap':upper-cert,'unlabelled_tree_card':card_price(card,4096),'labelled_tree_card':card_price(labelled,4096),'tree_card_outside_model_support':law in ['GL_SPLIT','GL_HEADER']}
def census():
 clock('stage1_tree_census_before');tables={};grids=dict(g.GRIDS);replaced=[]
 # Supplied path agrees with the exact committed matrix, depths and frontier.
 assert g.card(g.SUPPLIED) and g.shape(g.SUPPLIED)=='1,1,3,4'
 proto=json.loads(pathlib.Path('results/grammar_map_20261102/PROTOCOL.json').read_text())
 assert sorted(map(tuple,proto['framing']['tree']))==sorted(map(tuple,g.SUPPLIED))
 for law,grid in list(grids.items()):
  for mu in grid:tables[sid(law,mu)]=census_cell(law,mu)
  if max(tables[sid(law,mu)]['certified_all_MAPW_tree_witness'] for mu in grid)<409.6:replaced.append(law)
 if replaced:
  spare=[(K,mu) for K in [3,4,5] for mu in [6,12]]
  for mu in spare:tables[sid('GL_HEADER',mu)]=census_cell('GL_HEADER',mu)
  for law in replaced:del grids[law]
  grids['GL_HEADER']=spare
  assert max(tables[sid('GL_HEADER',mu)]['certified_all_MAPW_tree_witness'] for mu in spare)>=409.6,'spare NOT_REACHABLE'
 write('TREE_CENSUS.json',{'tables':tables,'active_grids':grids,'NOT_REACHABLE':replaced,'reachability_interpretation':'constructive sufficient witness; upper relaxation and gap reported, not an exact arbitrary-text satisfiability census','supplied_agrees':True})
 clock('stage1_tree_census_complete',active_grids=grids,NOT_REACHABLE=replaced)
def invariant(p):
 return p['threshold']==4 and p['frontier']==[list(x) for x in g.frontier(p['tree'],4)] and g.exact(p['texts'],p['tree']) and list(map(len,p['texts']))==r.LENGTHS
def null_invariant(p,n):
 prefix=[max(d for a,b,d in p['tree'] if i in (a,b)) for i in range(9)]
 return invariant(n) and n['tree']==p['tree'] and n['atoms_preserved'] and all(n['texts'][b][:prefix[b]]==p['texts'][b][:prefix[b]] for b in range(9)) and collections.Counter(''.join(t[k:] for t,k in zip(n['texts'],prefix)))==collections.Counter(''.join(t[k:] for t,k in zip(p['texts'],prefix))) and n['texts']!=p['texts']
def controls():
 clock('stage2_controls_before');books=r.Books();g.bind(g.SUPPLIED)
 import hand893
 hand=hand893.run();good=all(x['pass'] for x in hand);forks=[];faults=[]
 for law,grid in active().items():
  for i in range(64):
   mu=grid[(i//4)%len(grid)];mu=tuple(mu) if isinstance(mu,list) else mu
   p=g.generate('C1' if (i//2)%2==0 else 'G3L',law,mu,i,'r1|controls',books);n=g.null(p,'r1|controls')
   yes=invariant(p) and null_invariant(p,n) and not r.forbidden(p['texts']);good &= yes
   forks.append({'law':law,'setting':p['setting'],'index':i,'language':p['language'],'source':p['law'],'source_all36_exact':g.exact(p['texts'],p['tree']),'null_all36_exact':g.exact(n['texts'],n['tree']),'pass':yes})
 # One generated tree with a genuinely different frontier, no outcome selection.
 law,mu=next(settings());p=g.generate('C1',law,mu,999,'r1|faults',books)
 import copy
 wrong=copy.deepcopy(p);wrong['frontier']=[list(x) for x in g.frontier(g.SUPPLIED)]
 if wrong['frontier']==p['frontier']:
  p=g.generate('C1',law,mu,1000,'r1|faults',books);wrong=copy.deepcopy(p);wrong['frontier']=[list(x) for x in g.frontier(g.SUPPLIED)]
 faults.append(('supplied_frontier_in_generated_arm',invariant(wrong)))
 wrong=copy.deepcopy(p);a,b,d=p['tree'][0];t=list(wrong['texts'][b]);t[d]=wrong['texts'][a][d];wrong['texts'][b]=''.join(t)
 faults.append(('nonexact_fork',invariant(wrong)))
 wrong=copy.deepcopy(p);wrong['threshold']=5;wrong['frontier']=[list(x) for x in g.frontier(p['tree'],5)]
 faults.append(('silent_threshold_change',invariant(wrong)))
 wrong=copy.deepcopy(p);wrong['atoms_preserved']=True
 faults.append(('alignment_preserving_null',null_invariant(p,wrong)))
 faultrows=[{'name':name,'mutated_invariant_pass':okay,'final_label':g.final_label({},controls=okay,control_only=True)} for name,okay in faults]
 good &= all(x['final_label']=='FAILED_CONTROL' for x in faultrows)
 supplied={}
 for source,ref in [('C1',337),('G3L',354)]:
  count=0
  for i in range(256):
   p=g.generate(source,'SUPPLIED',0,i,'r1|supplied-control',books);m,w=r.count(p['texts']);count+=r.passes(m);good &= invariant(p)
  test=r.two_proportion(count,256,ref,2048);yes=test['p']>=.01;good &= yes
  supplied[source]={'MAPW':count,'n':256,'test':test,'pass':yes}
 write('CONTROLS.json',{'pass':good,'label':g.final_label({},controls=good,control_only=True),'hand_texts':hand,'generated_and_null_forks':forks,'deliberate_faults':faultrows,'SUPPLIED':supplied,'repair_rounds':1})
 clock('stage2_controls_complete',pass_controls=good,SUPPLIED=supplied)
 assert good,'FAILED_CONTROL'
def metrics_row(p,namespace,source):
 g.bind(p['tree'],p['threshold']);m,w=r.count(p['texts']);m['hist']={str(k):v for k,v in m['hist'].items()}
 return {'source':p,'namespace':namespace,'cell':source,'metrics':m,'windows':w,'MAPW':r.passes(m),'card':g.card(p['tree']),'frontier_shape':g.shape(p['tree'],p['threshold'])}
def clauses(m):return {'M':m['M']>=12,'R':327<=m['R']<=399,'J':100<=m['J']<=122,'largest':m['largest']<=5,'unused':m['unused']>=2,'confinement':m['confined']}
def summary(rows,seconds,grid=1):
 n=len(rows);count=sum(x['MAPW'] for x in rows);hist=collections.Counter();fail=collections.Counter();marg=collections.Counter();front=collections.Counter();proposals=0;rejections=0;framing=0
 for row in rows:
  hist.update(row['metrics']['hist']);cc=clauses(row['metrics']);bad=[k for k,v in cc.items() if not v]
  fail[bad[0] if bad else 'PASS']+=1;marg.update(bad)
  if row['MAPW']:front[row['frontier_shape']]+=1
  proposals+=row['source'].get('proposals',0);rejections+=row['source'].get('source_rejections',0);framing+=row['source'].get('framing_retries',0)
 cardrows=[x for x in rows if x['card']]
 return {'n':n,'MAPW':count,'share':count/n,'seconds':seconds,'languages':{lang:{'n':sum(x['source']['language']==lang for x in rows),'MAPW':sum(x['MAPW'] and x['source']['language']==lang for x in rows)} for lang in ['en','fi']},'whole_nontrivial_class_histogram':dict(sorted(hist.items(),key=lambda v:int(v[0]))),'first_failing_clause':dict(fail),'marginal_clause_failures':dict(marg),'all_source_frontier_mix':dict(collections.Counter(x['frontier_shape'] for x in rows)),'accepted_frontier_mix':dict(front),'source_proposals':proposals,'source_rejections':rejections,'source_rejection_price_bits':price(n,proposals) if proposals else None,'MAPW_rejection_price_bits':price(count,n),'grid_price_bits':math.log2(grid),'MAPW_plus_grid_price_bits':price(count,n)+math.log2(grid) if count else None,'framing_retries':framing,'TREE_CARD_conditioned':{'n':len(cardrows),'MAPW':sum(x['MAPW'] for x in cardrows)},'all_trees_two_singleton_share':sum(x['frontier_shape'].split(',').count('1')>=2 for x in rows)/n}
def run_cell(source,law,mu,n,namespace,books,null_parents=None,threshold=4):
 name=cell(law,mu,source);path=G/(namespace if threshold==4 else namespace+'|frontier'+str(threshold));path.mkdir(exist_ok=True);start=time.monotonic();rows=[]
 with (path/(name.replace(':','__')+'.jsonl')).open('w') as f:
  for i in range(n):
   if i%256==0:clock('cell_progress',namespace=namespace,cell=name,n=i)
   p=g.null(null_parents[i]['source'],namespace) if null_parents else g.generate(source,law,mu,i,namespace,books,threshold=threshold)
   row=metrics_row(p,namespace,name);rows.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
 return rows,summary(rows,time.monotonic()-start,len(active().get(law,[0])))
def power():
 import numpy as np
 from scipy.stats import binom
 out=[];n=2048;x=np.arange(n+1)
 for ref in [337,354]:
  for alt in [.082,.041]:
   px=binom.pmf(x,n,alt);total=0.
   for y,py in enumerate(binom.pmf(x,n,ref/n)):
    pp=(x+y)/(2*n);v=pp*(1-pp)*2/n;z=np.divide(x/n-y/n,np.sqrt(v),out=np.zeros(n+1),where=v>0)
    total+=py*px[abs(z)>2.5758293035489004].sum()
   out.append({'reference':[ref,n],'alternative':alt,'power':float(total),'pass':bool(total>=.9)})
 write('POWER.json',{'method':'exact joint-binomial summation, two-sided pooled z test alpha .01, independent Bin(2048, alternative) and Bin(2048, reference rate)','tests':out,'pass':all(x['pass'] for x in out)})
 assert all(x['pass'] for x in out),'insufficient specified power'
def pilot():
 clock('stage3_pilot_before');assert json.loads((P/'CONTROLS.json').read_text())['pass'];books=r.Books();tables={}
 for law,mu in settings():
  for source in ['C1','G3L']:
   rows,s=run_cell(source,law,mu,256,'r1|pilot',books);tables[cell(law,mu,source)]=s
   write('PILOT.json',{'tables':tables,'status':'RUNNING'})
 forecast=sum(v['seconds']*4 for v in tables.values())+sum(max(v['seconds'] for k,v in tables.items() if k.startswith(law+'_'))*32 for law in active())
 power();label='NOTHING_ACCEPTED_PILOT' if not any(v['MAPW'] for v in tables.values()) else 'CONTINUE'
 write('PILOT.json',{'tables':tables,'label':label,'forecast_selection_plus_confirmation_seconds':forecast,'status':'COMPLETE'})
 clock('stage3_pilot_complete',label=label,forecast_seconds=forecast)
def selection():
 clock('stage4_selection_before');assert json.loads((P/'POWER.json').read_text())['pass'];books=r.Books();tables={};selected={}
 for law,mu in settings():
  for source in ['C1','G3L']:
   rows,s=run_cell(source,law,mu,1024,'r1|selection',books);tables[cell(law,mu,source)]=s
   write('SELECTION.json',{'tables':tables,'status':'RUNNING'})
 for law,grid in active().items():
  for source in ['C1','G3L']:
   choices=[tuple(mu) if isinstance(mu,list) else mu for mu in grid]
   winner=min(choices,key=lambda mu:(-tables[cell(law,mu,source)]['MAPW'],sid(law,mu)))
   selected[law+':'+source]={'law':law,'mu':winner,'setting':sid(law,winner),'selection_MAPW':tables[cell(law,winner,source)]['MAPW']}
 write('SELECTION.json',{'tables':tables,'selected':selected,'status':'COMPLETE'});clock('stage4_selection_complete',selected=selected)
def confirm():
 clock('stage4_confirmation_before');books=r.Books();selected=json.loads((P/'SELECTION.json').read_text())['selected'];tables={};files={}
 for key,spec in selected.items():
  law=spec['law'];mu=spec['mu'];mu=tuple(mu) if isinstance(mu,list) else mu;source=key.split(':')[1]
  rows,s=run_cell(source,law,mu,2048,'r1|confirmation',books);tables[key]=dict(s,setting=spec['setting']);files[key]=cell(law,mu,source)
  nulls,ns=run_cell(source+'_NULL',law,mu,2048,'r1|confirmation',books,null_parents=rows);tables[key+'_NULL']=dict(ns,setting=spec['setting']);files[key+'_NULL']=cell(law,mu,source+'_NULL')
  write('MAIN_TABLES.json',{'tables':tables,'files':files,'status':'RUNNING'})
 # Once-only prose: every selected law/source component receives 512 draws
 # (for two laws), balanced English/Finnish. Generalized to active component count.
 specs=list(selected.values());prose=[];start=time.monotonic();folder=G/'r1|confirmation'
 with (folder/'PROSE.jsonl').open('w') as f:
  for i in range(2048):
   spec=specs[(i//2)%len(specs)];mu=spec['mu'];mu=tuple(mu) if isinstance(mu,list) else mu
   p=g.generate('PROSE',spec['law'],mu,i,'r1|prose',books);row=metrics_row(p,'r1|confirmation','PROSE');prose.append(row);f.write(json.dumps(row,separators=(',',':'))+'\n')
 tables['PROSE']=summary(prose,time.monotonic()-start);files['PROSE']='PROSE'
 label=g.final_label(tables)
 write('MAIN_TABLES.json',{'tables':tables,'files':files,'status':'COMPLETE','label':label,'selected':selected})
 write('CLAUSE_FAILURES.json',{k:{a:v[a] for a in ['first_failing_clause','marginal_clause_failures']} for k,v in tables.items()})
 clock('stage4_confirmation_complete',label=label,counts={k:v['MAPW'] for k,v in tables.items()})
def sensitivity():
 clock('report_only_threshold_before');books=r.Books();selected=json.loads((P/'SELECTION.json').read_text())['selected'];out={}
 for key,spec in selected.items():
  law=spec['law'];mu=spec['mu'];mu=tuple(mu) if isinstance(mu,list) else mu;source=key.split(':')[1];out[key]={}
  for threshold in [3,5]:
   rows,s=run_cell(source,law,mu,2048,'r1|confirmation',books,threshold=threshold)
   out[key][str(threshold)]=s
 write('SENSITIVITY.json',out);clock('report_only_threshold_complete')
if __name__=='__main__':
 {'census':census,'controls':controls,'pilot':pilot,'selection':selection,'confirm':confirm,'sensitivity':sensitivity}[sys.argv[1]]()
