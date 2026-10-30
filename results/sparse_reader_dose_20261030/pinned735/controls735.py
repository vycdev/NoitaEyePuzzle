from common735 import *
import random,sys

def fixture_row(t,arm,hit=True,inside=True,J=40,q=False):
 lag=[0]*64;lag[1]=4;lag[5]=12;lag[10]=20;lag[20]=24
 counts={'passages':18 if hit else 17,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
 return {'trial':t,'id':arm,'language':'en' if t%2==0 else 'fi','book':'fixture','lag':lag,'opportunities':[36]*64,'raw':[72,60]+[0]*61 if inside else [125,5]+[0]*61,'component_sizes':[4]*(120 if q else J),'closure_status':'EXACT','triangle_failures':0,'doubles':0,**counts}
def coherent(rows):
 seen=set()
 for r in rows:
  z=derive(r);k=(r['trial'],r['id']);assert k not in seen;seen.add(k);assert r['id'] in ORDER
  assert all(isinstance(x,int) and x>=0 for x in r['raw']) and len(r['raw'])==63
  assert len(r['lag'])==len(r['opportunities'])==64 and all(0<=x<=o for x,o in zip(r['lag'],r['opportunities']))
  assert all(isinstance(x,int) and x>=2 for x in r['component_sizes'])
  assert z['M']==z['R']-z['J'] and z['E']==(z['Q'] and z['C5']) and z['total']==z['O']+z['V']
  assert z['C5']==(z['joint'] and not z['doubles'] and 45<=z['S2']<=95 and sum(r['lag'][:4])*144<=6*sum(r['opportunities'][:4]) and sum(r['lag'][4:8])*144>=8*sum(r['opportunities'][4:8]))
 return len(rows)
def fixture(n=1024,new=154,locked=False,parent_inside=False):
 out=[]
 for i in range(n):
  for a,hit,inside in [('K0',i<32,True),('R_6_3',i<184,parent_inside),('IRREG_R6_3',i<new,not locked)]:out.append(fixture_row(i,a,hit,inside))
  if i<512:
   for a in ('K0','R_6_3','IRREG_R6_3'):out.append(fixture_row(i,a+'_NULL',i<8,True))
 return out
def state(**kw):
 # Logical flags are functions of primitive receipt outcomes, never free fixture labels.
 x={'control_logic_errors':0,'validation_mismatches':0,'pilot_K_ratios':[[60,72]]*32,'pilot_R_ratios':[[5,125]]*32,'power_lower':.9,'proof':None};x.update(kw)
 sep=max(Fraction(*[o,o+v]) for o,v in x['pilot_R_ratios'])<min(Fraction(*[o,o+v]) for o,v in x['pilot_K_ratios'])
 return {'controls_pass':x['control_logic_errors']<3 and x['validation_mismatches']==0,'pilot_separates':sep,'powered':x['power_lower']>=.8,'no_arm_proof':x['proof'] is not None}
def run():
 clock('stage2_before');t=time.monotonic();receipts={}
 # Written expectations precede evaluation, including gap endpoints and unequal bodies.
 toys=[{'S':[[0,1,0,1,0],[0,1,0,1,2],[3,4]],'gaps':[2,3,4,5,12],'counts':[5,0,1,0,0],'opportunities':[6,4,2,0,0]}, {'S':[[0,1,2,3,0],[4,5,4]],'gaps':[2,3,4],'counts':[1,0,1],'opportunities':[4,2,1]}, {'S':[list(range(12))+[0]],'gaps':[11,12,13],'counts':[0,1,0],'opportunities':[2,1,0]}]
 save('TOY_EXPECTATIONS.json',toys)
 for f in toys:
  assert literal(f['S'],f['gaps'])==f['counts']==positions(f['S'],f['gaps'])
  assert [sum(max(0,len(s)-g) for s in f['S']) for g in f['gaps']]==f['opportunities']
 op=opening(toys[0]['S'],[2,3,4]);assert op['removed']==[1,0,1] and op['dedup']==[3,0,1]
 assert ov([0]*11)['Omega'] is None and band([(0,0)]*1024)['undefined']==1024
 assert cmpov((60,72),(5,6))==0 and band([(60,72)]*1024)['two_sided']==1
 assert band([(5,125)]*1024)['OUT'] and not band([(5,125)]*1023)['OUT']
 assert scalar_rank([4,4,5,1],4)=={'n':4,'lower':.8,'upper':.8}
 receipts['counters_opening_rank']={'status':'DONE','toy_count':len(toys),'zero_undefined':1024,'ties':'inclusive','integer_cross_product':True}
 # Actual faulty programs: each called on unchanged valid primitives.
 faults={}
 def kill(name,wrong,right):assert wrong!=right,(name,wrong,right);faults[name]={'wrong':wrong,'expected':right,'caught':True}
 S=toys[0]['S'];kill('off_by_one_gap',literal(S,[3]),literal(S,[2]))
 def crossed(S,g):
  s=sum(S,[]);return sum(s[i]==s[i+g] for i in range(len(s)-g))
 kill('cross_body_pairs',crossed([[0,1],[0,1]],2),literal([[0,1],[0,1]],[2])[0])
 def swapped(c):return {'O':sum(c[::2]),'V':sum(c[1::2])}
 kill('odd_even_swapped',swapped(EYE)['O'],ov(EYE)['O'])
 def bad_den(c):x=ov(c);return x['O']/x['V'] if x['V'] else None
 kill('wrong_denominator',bad_den(EYE),ov(EYE)['Omega'])
 def bad_tail(v,t):return min(1,2*(1+sum(cmpov(x,t)<=0 for x in v))/(len(v)+1))
 kill('wrong_tail',bad_tail([(5,125)]*1024,(60,72)),band([(5,125)]*1024)['two_sided'])
 rr=[fixture_row(0,'K0',False),fixture_row(0,'R_6_3',True)]
 def wrong_join(rows):return {r['id']:derive(rows[0])['C5'] for r in rows}
 kill('wrong_arm_corner_join',wrong_join(rr)['R_6_3'],derive(rr[1])['C5'])
 def omit_combined(r):return derive(r)['Q']
 cq=fixture_row(0,'K0',False,q=True);kill('combined_corner_omitted',omit_combined(cq),derive(cq)['E'])
 receipts['faulty_consumers']={'status':'DONE','cases':faults}
 cases=[];base=fixture();coherent_count=coherent(base)
 setups=[('FAILED_CONTROL',base,state(control_logic_errors=3)),('OBSERVATION_FAILS',base,state(pilot_R_ratios=[[60,72]]*32)),('PARENT_INSIDE',fixture(parent_inside=True),state()),('UNPOWERED',base,state(power_lower=.79)),('NO_LEGAL_ARM',[r for r in base if not r['id'].startswith('IRREG')],state(proof={'formal':'abstract fixture only'})),('ARM_STILL_LOCKED',fixture(locked=True),state()),('LOCK_CARRIES_EDGE',fixture(new=32),state()),('LOCK_CARRIES_EDGE',fixture(new=90),state()),('EDGE_SURVIVES',base,state())]
 for j,(expected,rows,flags) in enumerate(setups):
  coherent_count+=coherent(rows);save('fixture_input.json',{'rows':rows,'state':flags},G);data=load(G/'fixture_input.json');z=write_final(data['rows'],data['state'],f'case{j}',G/'finalizer_controls');assert z['verdict']==expected,(expected,z['verdict']);assert markdown(load(G/'finalizer_controls'/f'case{j}.json'))==(G/'finalizer_controls'/f'case{j}.md').read_text();cases.append({'expected':expected,'actual':z['verdict'],'file':f'generated/finalizer_controls/case{j}.json'})
 # The requested EDGE_SHRINKS path is a mathematical subset of the earlier branch.
 shadow=finalize(fixture(new=90),state());d=shadow['paired']['IRREG_R6_3'];assert d['corner_vs_K0']['p']<.01 and d['excess_below_half'] and shadow['verdict']=='LOCK_CARRIES_EDGE'
 residual=fixture()
 for r in residual:
  if r['id']=='IRREG_R6_3':r['component_sizes']=[4]*80
 coherent_count+=coherent(residual);assert finalize(residual,state())['verdict']=='VERDICT_UNSPECIFIED'
 receipts['finalizer_renderer']={'status':'DONE','cases':cases,'unreachable_branch':{'name':'EDGE_SHRINKS','proof':'p<.01 and below-half implies earlier (p>=.01 OR below-half); real finalizer returns LOCK_CARRIES_EDGE','fixture':'case7'},'uncovered_residual':'in-band significant >=half but J differs>10 or null p>=.05: no specified matching verdict; no weights','coherence_audited_rows':coherent_count,'frozen_row_order':list(ORDER)}
 receipts['power_entrypoint']={'status':'DONE','receipt':'POWER_CONTROL.json','production_function':'common735.write_final -> finalize -> derive; same path as Stage 4'}
 # Full-rule stochastic instruments, including actual Omega band and every C5 primitive.
 power=powercheck(1024,200,control=True);save('POWER_CONTROL.json',power)
 assert power['lower95_min']>=.8
 receipts['power_entrypoint']['lower95_min']=power['lower95_min']
 names=['literal_counter','position_counter','opening_tree_reducer','O_V_reducer','Omega_integer_rank','total_rank','own_corner_stratification','C5_Q_E_reducer','pair_join','paired_exact_tail','undefined_gate','sample_size_gate','pilot_gate','power_gate','verdict_first_match','finalizer','Markdown_renderer','report_consumer','stage5_selection_max','stage5_gap_endpoints']
 # Extended/max consumer fixture is computed here before any natural row.
 ex=[[i%4 for i in range(100)]];cc=literal(ex);assert cc==positions(ex) and cc[2]==96 and max(cc)==96 and cc[7]==0
 receipts['extended_selection']={'status':'DONE','gap4':cc[2],'gap9':cc[7],'max':max(cc),'opportunities':[100-g for g in GAPS]}
 checklist={'status':'PASS','before_any_natural_row':True,'repairs':{'crashes_without_values':[],'wrong_value_logic_fixes':[],'budget':2},'items':{n:{'status':'DONE','receipt':'CONTROLS.json#'+('finalizer_renderer' if any(x in n for x in ('gate','verdict','finalizer','Markdown','report','join','tail','C5')) else 'extended_selection' if n.startswith('stage5') else 'counters_opening_rank')} for n in names},'faults':'CONTROLS.json#faulty_consumers'}
 save('CONTROLS.json',{'status':'PASS','seconds':time.monotonic()-t,**receipts});save('CONTROL_CHECKLIST.json',checklist);clock('stage2_checkpoint')

def powercheck(n,reps,control=False):
 import numpy as np
 from scipy.stats import beta
 rng=np.random.default_rng(735000101+n);hits={k:0 for k in ('EDGE_SURVIVES','LOCK_CARRIES_EDGE')};dist={k:collections.Counter() for k in hits}
 out=G/('power_controls' if control else 'power_main');out.mkdir(exist_ok=True)
 for wanted in hits:
  for rep in range(reps):
   # Planning alternatives, not a guarantee at the half-excess or significance boundary.
   rates={'K0':.03,'R_6_3':.18,'IRREG_R6_3':.15 if wanted=='EDGE_SURVIVES' else .035}
   vals={a:rng.random(n)<p for a,p in rates.items()};rows=[]
   for i in range(n):
    for a in ('K0','R_6_3','IRREG_R6_3'):rows.append(fixture_row(i,a,bool(vals[a][i]),a!='R_6_3',J=40 if a=='R_6_3' else 45))
    if i<min(512,n):
     for a in ('K0','R_6_3','IRREG_R6_3'):rows.append(fixture_row(i,a+'_NULL',bool(rng.random()<.015),True,J=40))
   coherent(rows);payload=json.loads(json.dumps(rows,separators=(',',':')));z=write_final(payload,state(),f'{wanted}_last',out);dist[wanted][z['verdict']]+=1;hits[wanted]+=z['verdict']==wanted
 lower={k:float(beta.ppf(.025,hits[k],reps-hits[k]+1)) if hits[k] else 0 for k in hits}
 return {'n':n,'replicates_per_alternative':reps,'seed':735000101+n,'planning_rates':{'K0':.03,'parent':.18,'kept':.15,'lost':.035,'own_null':.015},'Omega_planning':'parent out; new arm exact Eye tie in band','J_planning':'parent40,new45','power':{k:hits[k]/reps for k in hits},'lower95':lower,'lower95_min':min(lower.values()),'distribution':{k:dict(v) for k,v in dist.items()},'through_actual_serialized_finalizer_and_markdown':True,'limitation':'Conditional alternative power; no guarantee at half-excess, band, null or J boundaries.'}
if __name__=='__main__':run()
