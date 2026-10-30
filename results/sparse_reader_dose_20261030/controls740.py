"""Source-free controls; all scientific and report consumers rehearsed before pilot."""
import sys
sys.dont_write_bytecode=True
from common740 import *
import itertools,copy

def fixture_row(t,arm,hit=True,inside=True,J=40,q=False):
 lag=[0]*64;lag[1]=4;lag[5]=12;lag[10]=20;lag[20]=24
 return {'trial':t,'id':arm,'language':'en' if t%2==0 else 'fi','book':'fixture','lag':lag,'opportunities':[36]*64,'raw':[72,60]+[0]*61 if inside else [125,5]+[0]*61,'component_sizes':[4]*(120 if q else J),'closure_status':'EXACT','triangle_failures':0,'doubles':0,'passages':18 if hit else 17,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'opening':{'removed':[0]*63,'dedup':[0]*63,'removed_opp':[36]*63,'dedup_opp':[36]*63,'within_opening':[0]*63},'Lmax':13 if q else 3,'runs13':1 if q else 0,'mask_exact':q}
def coherent(rows):
 seen=set()
 for r in rows:
  z=derive(r);key=r['trial'],r['id'];assert key not in seen;seen.add(key);assert r['id'] in ORDER
  assert len(r['raw'])==63 and all(type(x) is int and x>=0 for x in r['raw'])
  assert len(r['lag'])==len(r['opportunities'])==64 and all(type(x) is int and 0<=x<=o for x,o in zip(r['lag'],r['opportunities']))
  assert all(type(x) is int and x>=2 for x in r['component_sizes']) and sum(r['component_sizes'])<=1027
  assert z['J']==len(r['component_sizes']) and z['M']==z['R']-z['J'] and z['E']==(z['C5'] and z['Q'])
  c=all(r[f]>=v and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_failures']) for f,v in FLOORS.items()) and r['doubles']==0 and 45<=sum(r['lag'][:32])<=95 and sum(r['lag'][:4])*144<=6*sum(r['opportunities'][:4]) and sum(r['lag'][4:8])*144>=8*sum(r['opportunities'][4:8])
  assert c==z['C5'];assert z['total']==z['O']+z['V'];assert z['Omega'] is None if not z['total'] else z['Omega']==z['O']/z['total']
  assert 0<=r['runs13'] and (r['Lmax']>=13)==(r['runs13']>0)
  assert all(len(v)==63 for v in r['opening'].values())
 return len(rows)
def primitives(**kw):
 x={'validation_mismatches':0,'unfinished_verdict_entries':0,'wrong_value_logic_fixes':0,'power_lower':.9};x.update(kw);return x
def fixture(n=1024,new=133,locked=False,allarms=True,null_same=False,J=40):
 out=[];arms=ARMS if allarms else ARMS[:3]
 for i in range(n):
  for a in arms:out.append(fixture_row(i,a,i<(31 if a=='K0' else 154 if a=='R_6_3' else new if a=='IRREG_R6_3' else 0),inside=a!='R_6_3' and not(a=='IRREG_R6_3' and locked),J=J if a=='IRREG_R6_3' else 40))
  if i<min(512,n):
   for a in arms:out.append(fixture_row(i,a+'_NULL',i<(new if null_same and a=='IRREG_R6_3' else 5),J=40))
 return out

def count_boundaries():
 import numpy as np
 from scipy.stats import binom
 cut={}
 for n,alpha in [(1024,.01),(512,.05),(1024,.0025)]:
  vals=[]
  for d in range(n+1):
   pp=binom.sf(np.arange(d+1)-1,d,.5);ok=np.flatnonzero(pp<alpha);j=int(ok[0]) if len(ok) else None
   if j is not None:assert exact_p(j,d-j)<alpha and (j==0 or exact_p(j-1,d-j+1)>=alpha)
   vals.append(j)
  cut[str((n,alpha))]=vals
 # Exhaustive feasible integer excess boundaries, including equality at half.
 d=np.arange(-1024,1025);n=0
 for parent in range(-1024,1025):
  assert np.array_equal(2*d<parent,d<parent/2);n+=len(d)
 # Exhaustive finite band tail count boundary; at n1024 only zero smaller-tail count is OUT.
 for n0 in (512,1023,1024):
  for lower in range(n0+1):
   expected=n0>=1024 and min(1,2*(1+min(lower,n0-lower))/(n0+1))<=.002
   v=[(5,125)]*lower+[(125,5)]*(n0-lower);assert band(v)['OUT']==expected
 return {'paired_cutoffs_by_discordance':cut,'half_excess_comparisons':n,'all_band_tail_count_boundaries':True,'J_quantile_boundaries':[-11,-10,0,10,11],'median_policy':'arithmetic midpoint for even counts; nearest-rank central intervals'}

def run():
 clock('stage2_controls_before');t=time.monotonic();receipts={};audited=0
 toys=[{'S':[[0,1,0,1,0],[0,1,0,1,2],[3,4]],'gaps':[2,3,4,5,12],'counts':[5,0,1,0,0]}, {'S':[[0,1,2,3,0],[4,5,4]],'gaps':[2,3,4],'counts':[1,0,1]}, {'S':[list(range(12))+[0]],'gaps':[11,12,13],'counts':[0,1,0]}]
 save('TOY_EXPECTATIONS.json',toys)
 for f in toys:assert literal(f['S'],f['gaps'])==positions(f['S'],f['gaps'])==f['counts']
 op=opening(toys[0]['S'],[2,3,4]);assert op['removed']==[1,0,1] and op['dedup']==[3,0,1]
 assert ov([0]*11)['Omega'] is None and band([(0,0)]*1024)['undefined']==1024
 assert band([(60,72)]*1024)['two_sided']==1 and band([(5,125)]*1024)['OUT'] and not band([(5,125)]*1023)['OUT']
 assert scalar_rank([4,4,5,1],4)=={'n':4,'lower':.8,'upper':.8}
 assert qs([1,2,3,4])['median']==2.5 and qs([1,2,3,4])['q025']==1 and qs([1,2,3,4])['q975']==4
 receipts['primitive_counters']={'status':'DONE','toys':len(toys),'opening_removed_dedup':True,'inclusive_ties':True,'undefined_count':1024,'small_cohort_cannot_OUT':True,'quantile_endpoints':True}
 faults={}
 def kill(name,wrong,right):
  assert wrong!=right,(name,wrong,right);faults[name]={'wrong':wrong,'expected':right,'caught':True}
 S=toys[0]['S'];kill('Omega_off_by_one',ov(literal(S,tuple(range(3,14))))['Omega'],ov(literal(S,SHORT))['Omega'])
 def crossed(S):return ov(literal([sum(S,[])],SHORT))['Omega']
 kill('Omega_cross_body_pairs',crossed([[0,1],[0,1]]),ov(literal([[0,1],[0,1]],SHORT))['Omega'])
 def swapped(c):return sum(c[::2])/sum(c) if sum(c) else None
 kill('Omega_odd_even_swap',swapped(EYE),ov(EYE)['Omega'])
 def denominator(c):return sum(c[1::2])/sum(c[::2])
 kill('Omega_wrong_denominator',denominator(EYE),ov(EYE)['Omega'])
 def bad_tail(v):return min(1,2*(1+sum(cmpov(x,(60,72))<=0 for x in v))/(len(v)+1))
 kill('band_wrong_tail',bad_tail([(5,125)]*1024),band([(5,125)]*1024)['two_sided'])
 def bad_excess(di,dp):return 2*di<=dp
 kill('excess_half_inclusive',bad_excess(10,20),2*10<20)
 r=fixture_row(0,'K0',False,q=True);audited+=coherent([r]);z=derive(r)
 def bad_E(r):x=derive(r);return x['C5'] or x['Q']
 kill('E_wrong_conjunction',bad_E(r),z['E'])
 def bad_corner(r):return r['doubles']==0 and 45<=sum(r['lag'][:32])<=95
 kill('combined_corner_omits_floors',bad_corner(r),z['C5'])
 pair=[fixture_row(0,'K0',False),fixture_row(0,'IRREG_R6_3',True)];audited+=coherent(pair)
 def bad_join(rows):return {r['id']:derive(rows[0])['C5'] for r in rows}
 kill('arm_corner_join',bad_join(pair)['IRREG_R6_3'],derive(pair[1])['C5'])
 def bad_J(sizes):return len(sizes)+1027-sum(sizes)
 kill('J_singletons_included',bad_J(r['component_sizes']),derive(r)['J'])
 receipts['faulty_consumers']={'status':'DONE','cases':faults}
 cases=[('FAILED_CONTROL',fixture(),primitives(validation_mismatches=1)),('UNPOWERED',fixture(),primitives(power_lower=.799)),('ARM_STILL_LOCKED',fixture(locked=True),primitives()),('EDGE_LOST',fixture(new=31),primitives()),('EDGE_SHRINKS',fixture(new=61),primitives()),('EDGE_SURVIVES',fixture(),primitives()),('EDGE_UNSUPPORTED',fixture(null_same=True),primitives())]
 branches=[];control_dir=G/'finalizer_controls';control_dir.mkdir(exist_ok=True)
 for i,(expected,rr,state) in enumerate(cases):
  audited+=coherent(rr);save('input.json',{'rows':rr,'primitives':state},control_dir);q=load(control_dir/'input.json');z=report(q['rows'],q['primitives'],control_dir,'case'+str(i));assert z['verdict']==expected,(expected,z['verdict']);assert markdown(load(control_dir/('case'+str(i)+'.json')))==(control_dir/('case'+str(i)+'.md')).read_text();branches.append({'expected':expected,'actual':z['verdict'],'fixture':pin(control_dir/('case'+str(i)+'.json'))})
 # Every dose branch including the logical residual is reached using coherent primitives.
 dose_cases=[('DOSE_ESCAPES',fixture()),('DOSE_SAME_TRADE',fixture(J=20)),('DOSE_NO_EDGE',fixture(new=31))]
 residual=fixture()
 for r in residual:
  if r['id']=='IRREG_R6_3' and r['trial']>=133:r['lag'][21]=25;r['lag'][22]=25
 dose_cases.append(('DOSE_UNSPECIFIED',residual))
 for expected,rr in dose_cases:
  audited+=coherent(rr);z=report(json.loads(json.dumps(rr)),primitives(),control_dir,expected);assert z['dose_label']==expected,(expected,z['dose_label'])
 # Boundary at exactly half stays SURVIVES, with J equality at +/-10 inclusive.
 for j in (29,30,40,50,51):
  rr=fixture(new=93,J=j);audited+=coherent(rr);z=finalize(rr,primitives());d=z['primary_by_language']['all']['details'];assert not d['excess_below_half'];assert z['verdict']==('EDGE_SURVIVES' if abs(j-40)<=10 else 'EDGE_UNSUPPORTED')
 # Nonzero E, 13-run, mask, intervals, all floor flags and occupancy are exercised.
 rr=[fixture_row(t,a,True,q=True) for t in range(16) for a in ORDER];audited+=coherent(rr);z=report(json.loads(json.dumps(rr)),primitives(),control_dir,'complete_fields')
 for g in z['groups'].values():assert g['E']['count']==g['n'] and g['13_run_census']['runs']==g['n'] and g['mask_exact']['count']==g['n'] and len(g['occupancy'])==5 and len(g['gaps2_12'])==11 and g['within_corner']['J']['median']==120
 from study740 import resamples,rebuild,score,runs,graph_sizes,nullcheck,physical
 # Rehearse full2,000 draw writer/rebuild in an empty directory on primitive fixtures.
 rr=[derive(r) for r in rr];report(rr,primitives());resamples(rr);rb=rebuild(rr,primitives(),G/'control_empty_rebuild')
 # Every production counter consumes actual uniform-letter encoded packets before any natural block.
 import subprocess
 from study740 import env,Slow
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'control_packets740.cjs')],check=True,env=env())
 actual=[];parents={};chars=0;nulls=0
 for p in stream(G/'source_free_control_packets.jsonl'):
  if p['control']:nullcheck(p,parents[p['trial'],p['parent_id']]);nulls+=1
  else:parents[p['trial'],p['id']]=p;chars+=physical(p)
  r=score(p);actual.append(r)
  assert literal(p['S'])==positions(p['S'])==r['raw']
  H=Slow.slow_detect(p['S']);assert H==p['H'];slow=Slow.slow_floors(p['S'],H)
  for f in (*FLOORS,'closure_status','triangle_failures'):assert slow[f]==r[f]
  lag,opp=Slow.slow_lags(p['S']);assert lag==r['lag'] and opp==r['opportunities']
 audited+=coherent(actual);report(actual,primitives(),control_dir,'source_free_packets');resamples(actual,control_dir)
 receipts['actual_production_scorer']={'status':'DONE','uniform_letter_blocks':4,'packets':len(actual),'all_original_physical_characters':chars,'nulls':nulls,'every_slow_counter':True,'fixture_pin':pin(G/'source_free_control_packets.jsonl')}
 receipts['serialized_finalizer_renderer']={'status':'DONE','branches':branches,'dose_branches':[x[0] for x in dose_cases],'coherence_audited_rows':audited,'row_order':list(ORDER),'all_statistical_report_fields':True,'all_2000_resamples_empty_rebuild':rb}
 bounds=count_boundaries();save('COUNT_BOUNDARIES.json',bounds)
 receipts['exhaustive_boundaries']={'status':'DONE','receipt':'COUNT_BOUNDARIES.json','count_and_quantile_gates':True}
 # Scientific code/control/input/report pins freeze before any excluded natural pilot block.
 names_verdict=['Omega_literal','Omega_positions','O_V_denominator','Omega_integer_rank','inclusive_two_tail_band','minimum_n_gate','undefined_gate','C5_five_floors','S2_gate','occupancy_gate','doubles_gate','pair_arm_corner_join','paired_exact_tail','half_parent_excess','own_null_gate','J_median_gate','control_gate','power_gate','every_primary_branch','dose_finalizer','finalizer','Markdown_renderer']
 names_desc=['total132_placement','all_gap2_12_placements','opening_removed4_9','opening_dedup4_9','S2_E8_R_J_M_quantiles','within_corner_quantiles_T','Q_E_conjunction','E_exact_intervals','joint_corner_exact_intervals','five_occupancy_bins','13_run_census','exact_mask','language_tables','all_reference_and_null_comparisons','2000_whole_block_resamples','empty_rebuild','keysize_formula','K0_SPARSE_absence','final_note_tables']
 check={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'before_first_natural_block':True,'items':{name:{'class':'VERDICT' if name in names_verdict else 'DESCRIPTIVE','status':'DONE','receipt':'CONTROLS.json#'+('faulty_consumers' if name in names_verdict[:9] else 'serialized_finalizer_renderer')} for name in names_verdict+names_desc},'ordering_rule':'Unfinished VERDICT at first block ->FAILED_CONTROL. New descriptive consumer later is LATE_DESCRIPTIVE without other penalty. All planned now.','late_descriptive':[]}
 save('CONTROLS.json',{'status':'PASS','seconds':time.monotonic()-t,**receipts});save('CONTROL_CHECKLIST.json',check)
 pins=[pin(x) for x in sorted(P.iterdir()) if x.suffix in ('.py','.cjs') or x.name in ('THEORY.md','PROTOCOL.json','AUTHENTICATION.json','CONTROL_CHECKLIST.json','CONTROLS.json','COUNT_BOUNDARIES.json')];save('PRE_NATURAL_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':pins,'stage2_seconds':time.monotonic()-t})
 clock('stage2_checkpoint');assert time.monotonic()-t<=2400

if __name__=='__main__':run()
