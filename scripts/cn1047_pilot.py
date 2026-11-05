from cn1047_common import *
import ctypes as C,collections
LENGTHS=[98,102,117,101,136,123,118,119,113];SHAPE=[24,24,24,5,9,5,20,20,20]
def lcp(a,b):
 for i,(x,y)in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
null=pure(ROOT/'scripts/cl1031_nulls.py',{'Hit','arr','pattern','null'},dict(C=C,GEN=G,ROOT=ROOT,subprocess=subprocess,LENGTHS=LENGTHS,SHAPE=SHAPE,lcp=lcp,collections=collections,itertools=itertools,pin=pin))['null']
def keyword(ident,a):
 w=[0]*4
 for j in range(3,-1,-1):w[j]=ident%a;ident//=a
 assert ident==0;return w
def prepare():
 clock('stage2_prepare');assert read(R/'CONTROLS1047.json')['status']=='PASS';cases=[]
 f=read(ROOT/'results/cl_short_1035_20261104/LADDER_PROTOCOL1035.json');ids=read(ROOT/'results/cl_short_1035_20261104/TRUE_ROOTS_TARGET1035.json')['checks']
 for i in range(4):
  old=next(c for c in f['calls']if c['cell']=='eye_shape'and c['plant']==i);p=read(locate(old['packet']['path']));p.update(cap=300,dom=[[v]for v in keyword(ids[i]['true_id'],27)])
  name=f'EN_short32_{i}';write(G/f'{name}_packet.json',p);cases.append(dict(name=name,alphabet=27,shape=[len(x)for x in p['cr']],true_keyword=ids[i]['true_id'],packet=pin(G/f'{name}_packet.json'),answer=pin(locate(old['answer'])),exposed_parent=old['packet'],kind='positive'))
 f=read(ROOT/'results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json');anatomy=read(ROOT/'results/finnish_cl_1041_20261105/GATE_ANATOMY1041.json')
 for i in (1,3):
  old=next(c for c in f['calls']if c['name']==f'gate_positive{i}');p=read(locate(old['packet']['path']));ident=next(x['true_keyword']for x in anatomy['rows']if x['name']==old['name']);p.update(cap=300,dom=[[v]for v in keyword(ident,30)])
  name=f'FI_gate_{i}';write(G/f'{name}_packet.json',p);cases.append(dict(name=name,alphabet=30,shape=[len(x)for x in p['cr']],true_keyword=ident,packet=pin(G/f'{name}_packet.json'),answer=pin(locate(old['answer']['path'])),exposed_parent=old['packet'],kind='positive'))
 negatives=[]
 for a in (27,30):
  parents=[c for c in cases if c['alphabet']==a][:2]
  for i,c in enumerate(parents):
   p=read(c['packet']['path']);seed=1047200000+a*100+i;child,cert=null(p['ct'],seed);name=f'null_A{a}_{i}';np=dict(p,ct=child,cap=30);write(G/f'{name}_packet.json',np);write(G/f'{name}_certificate.json',cert)
   negatives.append(dict(name=name,alphabet=a,kind='structural_null',parent=c['name'],packet=pin(G/f'{name}_packet.json'),certificate=pin(G/f'{name}_certificate.json'),seed=seed))
 arms=[dict(name='1031',algorithm=0,engine='baseline'),dict(name='A',algorithm=1,engine='naming'),dict(name='B',algorithm=2,engine='naming')];calls=[]
 for ai,arm in enumerate(arms):
  for ci,c in enumerate(cases+negatives):calls.append(c|dict(arm=arm,name=arm['name']+'_'+c['name'],case_name=c['name'],solver_seed=1047300000+ci))
 write(R/'PILOT_PROTOCOL1047.json',dict(status='FROZEN_BEFORE_PILOT_SOLVING',cases=cases,negatives=negatives,calls=calls,arms=arms,positive_cap=300,null_cap=30,one_numerical_worker=True,model_pins=[pin(G/f'models/A{a}_order5.bin')for a in(27,30)],build=pin(R/'BUILD1047.json'),controls=pin(R/'CONTROLS1047.json'),seeds='1047300000+case_index, same seed across all three arms',rule='>=2more owner-rule positive recoveries than1031 AND>=3of4ENshort32one-root recoveries AND zero emissions on all4structuralnulls; all outputs sealed before grading; only complete physical keys emit',owner_rule='>=98%characters correct; each residual certified by two legal complete CL keys yielding identical full ciphertext; every9body re-encrypts exactly; trivial residuals exact',null_limit='30seconds each arm: zero-output caps remainUNKNOWNfor exclusion. Equal300second budgets apply to each positive in every arm. This separately declared null cap makes the required90minute worst-case positive pilot plus6minute null comparison fit the Stage2 deadline.',no_owner_gate_credit=True,retuning=False))
 clock('stage2_pilot_frozen',positive_cases=6,negative_cases=4,calls=30)
def run():
 clock('stage2_pilot_start');f=read(R/'PILOT_PROTOCOL1047.json');assert sha(G/'naming')==read(R/'BUILD1047.json')['builds'][0]['binary']['sha256'];records=[]
 for c in f['calls']:
  clock('stage2_pilot_call',name=c['name']);assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+read(c['packet']['path'])['cap']+30<110*60,'Stage2 deadline'
  p=read(c['packet']['path']);alg=c['arm']['algorithm'];hs,r=call(c['name'],p,4,c['solver_seed'],True,c['arm']['engine'],[alg,12,1]if alg else())
  records.append(dict(case=c,call=r));write(G/'pilot_progress.json',dict(completed=records))
  print(c['name'],r['summary']['status'],r['summary']['seconds'],r['summary']['best_depth'],len(hs),flush=True)
 seal=R/'PILOT_OUTPUT_SEAL1047.json';write(seal,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_grading=True,exposed_cases=True,outputs=[x['call']['output']for x in records]));grades=[];totals={}
 for x in records:
  c=x['case'];p=read(c['packet']['path']);out=list(map(json.loads,Path(x['call']['output']['path']).read_text().splitlines()));hs=[h for h in out if 'w'in h]
  if c['kind']=='positive':
   ans=read(c['answer']['path']);ans['text']=ans.get('text',ans.get('source',{}).get('plaintext'));g=grade(p,hs[0]if hs else None,ans)
  else:g=dict(owner_pass=not hs,emissions=len(hs),capped=x['call']['summary']['status']=='UNKNOWN')
  d=next((h for h in out if h.get('naming_diagnostics')),{});root=next(h for h in out if h.get('root_record'))['portfolio_roots'];forced=root[0]['forced']if root else None
  anatomy=dict(forced_names=forced,free_names=83-forced if forced is not None else None,best_depth=x['call']['summary']['best_depth'],best_logp=x['call']['summary']['best_logp'],evaluations=x['call']['summary']['anneal_evaluations'],beam_expansions=d.get('beam_expansions',0),beam_pruned=d.get('beam_pruned',0),best_named=d.get('best_named'),last_improvement_seconds=d.get('last_improvement_seconds'),exchange_trials=d.get('exchange_trials',0),exchange_accepts=d.get('exchange_accepts',0))
  grades.append(dict(case=c,grade=g,anatomy=anatomy,call=x['call']))
 for arm in ('1031','A','B'):
  rows=[g for g in grades if g['case']['arm']['name']==arm];pos=[g for g in rows if g['case']['kind']=='positive'];short=[g for g in pos if g['case']['alphabet']==27];neg=[g for g in rows if g['case']['kind']!='positive']
  totals[arm]=dict(owner_passes=sum(g['grade']['owner_pass']for g in pos),exact=sum(g['grade']['exact']for g in pos),positive_total=6,short32_passes=sum(g['grade']['owner_pass']for g in short),short32_total=4,null_emissions=sum(g['grade']['emissions']for g in neg),null_total=4)
 passing=[]
 for arm in ('A','B'):
  t=totals[arm];t['gain_over_1031']=t['owner_passes']-totals['1031']['owner_passes'];t['passed']=t['gain_over_1031']>=2 and t['short32_passes']>=3 and t['null_emissions']==0
  if t['passed']:passing.append(arm)
 selected=max(passing,key=lambda a:(totals[a]['owner_passes'],totals[a]['short32_passes'],a=='A'))if passing else None
 write(R/'PILOT1047.json',dict(status='PASS'if selected else'NAMING_NO_GAIN',totals=totals,selected_arm=selected,grades=grades,output_seal=pin(seal),owner_gate_credit=False,retuning=False))
 clock('stage2_complete',totals=totals,selected_arm=selected)
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
