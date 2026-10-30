from common743 import *
from fixtures743 import *
from study743 import run as produce,jobs,allocation,audit,resamples,rebuild,score,sourcecheck,Old,physical
from power743 import boundaries,power
import subprocess,copy
def run():
 clock('stage3_controls_before');start=time.monotonic();cells=load(P/'MENU.json')['cells'];records={};faults={}
 def catches(name,wrong,right):
  assert wrong!=right,(name,wrong,right);faults[name]={'wrong':wrong,'right':right,'caught':True}
 # Sharing primitives are independent of the Node curve implementation.
 src=list(stream(G/'source_audit.jsonl'));chosen=[r for r in src if r['trial'] in load(P/'PROTOCOL.json')['source_trials'][:8]]
 for r in chosen:
  z=independent_curves(r['pt'])
  for f,v in z.items():assert v==r['curves'][f],(r['law'],f)
 fixture=[[i]+list(range(20))+[200+i] for i in range(9)]
 catches('sharing_wrong_same_clock_in_cross',independent_curves(fixture,True)['cross'],independent_curves(fixture)['cross'])
 def bad_same(S):return [sum(a[g]==b[g] for i,a in enumerate(S) for b in S[i+1:]) for g in range(4)]
 catches('sharing_includes_fork',bad_same(fixture),[36]*4)
 records['sharing']={'status':'PASS','independent_full_sources':len(chosen),'balanced_source_blocks':8,'curves':'all64 counts and exposures, each of13 laws incl baseline'}
 assert C.ov(C.literal([[1,2,1],[3,4,3]],range(2,13)))=={'O':0,'V':2,'total':2,'Omega':0.}
 assert omega_band([dict(O=60,V=72)]*256)['two_sided']==1
 assert omega_band([dict(O=1,V=99)]*99)['OUT']
 def bad_omega(c):return sum(c[::2])/sum(c)
 catches('Omega_odd_even_swapped',bad_omega(C.EYE),C.ov(C.EYE)['Omega'])
 def wrong_band(v):return min(1,2*(1+sum(C.cmpov((r['O'],r['V']),(60,72))<=0 for r in v))/(len(v)+1))
 catches('band_uses_only_lower_tail',wrong_band([dict(O=5,V=125)]*256),omega_band([dict(O=5,V=125)]*256)['two_sided'])
 r=primitive(0,cells[0],False,q=True)
 def wrong_E(r):return r['C5'] or r['Q']
 catches('E_uses_OR',wrong_E(r),r['E'])
 def wrong_corner(r):return r['doubles']==0 and 45<=r['S2']<=95
 catches('corner_omits_structure',wrong_corner(r),r['C5'])
 def wrong_J(r):return len(r['component_sizes'])+1027-sum(r['component_sizes'])
 catches('J_counts_singletons',wrong_J(r),r['J'])
 a=[primitive(t,cells[0],False,j=35) for t in range(128)];b=[primitive(t,BASES[0],False,j=40) for t in range(128)]
 one=copy.deepcopy(a);one[0]['doubles']=1;one=[C.derive(r) for r in one]
 def no_double_mutant(rows):return any(r['doubles']>1 for r in rows)
 catches('NO_DOUBLE_KILL_wrong_threshold',no_double_mutant(one),kills(one,b)['flags']['NO_DOUBLE_KILL'])
 def gap_mutant(rows):return omega_band(rows)['two_sided']<.01
 edge=[dict(O=1,V=99) for _ in range(99)];catches('GAP_KILL_wrong_threshold',gap_mutant(edge),omega_band(edge)['OUT'])
 def map_mutant(rows,base):return paired_delta(rows,base,'J')['median']<0
 catches('MAP_KILL_missing_margin',map_mutant(a,b),kills(a,b)['flags']['MAP_KILL'])
 def band_mutant(rows):m=statistics.median(r['S2'] for r in rows);return m<45 and m>95
 low=copy.deepcopy(a)
 for r in low:r['lag']=[0]*64
 low=[C.derive(r) for r in low];catches('BAND_KILL_and_instead_of_or',band_mutant(low),kills(low,b)['flags']['BAND_KILL'])
 fb=[primitive(t,BASES[0],False,j=100) for t in range(16)];fa=[primitive(t,cells[0],False,j=1 if t==0 else 60) for t in range(16)]
 def floor_mutant(rows,base):return C.quant([r['J'] for r in rows],.05)<C.quant([r['J'] for r in base],.05)/2
 catches('FLOOR_KILL_omits_exact_test',floor_mutant(fa,fb),kills(fa,fb)['flags']['FLOOR_KILL'])
 records['faulty_consumers']={'status':'PASS','actual_wrong_functions':faults}
 # Full serialized rows, finalizer, renderer and whole-cohort validator, one row order.
 ctrl=G/'serialized_controls';ctrl.mkdir(exist_ok=False);branches=[]
 modes=['FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE']
 for mode in modes:
  rr=cohort(cells,mode=mode);s=state(validation_mismatches=int(mode=='FAILED_CONTROL'),no_eligible=mode=='NO_ELIGIBLE_ARM',killed=mode=='KILLED',power_lower=.79 if mode=='UNPOWERED_COHORT' else.95);al={'trials':list(range(128)),'null_trials':list(range(128))}
  save('input.json',{'rows':rr,'state':s,'allocation':al},ctrl);q=load(ctrl/'input.json');z=report(q['rows'],cells,q['state'],ctrl,mode,q['allocation']);assert {d['all']['verdict'] for d in z['cells'].values()}=={mode},(mode,{d['all']['verdict'] for d in z['cells'].values()});assert markdown(load(ctrl/(mode+'.json')))==(ctrl/(mode+'.md')).read_text();branches.append({'expected':mode,'reached':mode,'serialized_input_sha':sha(ctrl/'input.json'),'output':pin(ctrl/(mode+'.json'))})
 # Missing entire body/cell, duplicate key and independently injected incoherence rejected.
 rr=cohort(cells,n=16);al={'trials':list(range(16)),'null_trials':list(range(16))};rejected=[]
 for name,bad in [('missing',rr[:-1]),('duplicate',rr+[rr[0]]),('incoherent',copy.deepcopy(rr))]:
  if name=='incoherent':bad[0]['J']+=1
  try:coherent(bad,cells,al)
  except AssertionError:rejected.append(name)
  else:raise AssertionError(name)
 # Real sensitivity, selection and forecast adapters use the same serialized primitive rows.
 ir=cohort(cells)
 for r in ir:
  if r['id']==BASES[2]:r['passages']=18 if r['trial']<40 else 17;r.update(C.derive(r))
 assert instrument(ir)['pass'] and not instrument(cohort(cells))['pass']
 # Selection sees all cells and every kill, stable corner/J5 ordering.
 selected=select(ir,cells);assert len(selected['selected'])<=2 and selected['instrument']['pass']
 assert allocate(100,80,100)['n']==2048 and allocate(101,80,100)['n']==1024 and allocate(101,81,80)['status']=='TIME_LIMIT'
 records['serialized_finalizer']={'status':'PASS','branches':branches,'row_order':order(cells),'whole_cohort_bad_consumers':rejected,'all_full_nine_body_score_fields':True,'instrument_pass_and_fail':True,'selection_and_allocation_full_shrink_and_stop':True}
 save('COUNT_QUANTILE_BOUNDARIES.json',boundaries());pw=power(64,2,True)
 # All report tables and all2000 resamples traverse the actual empty rebuild before production.
 rr=cohort(cells,n=16);rr=[C.derive(r) for r in rr];st=state();al={'trials':list(range(16)),'null_trials':list(range(16))};report(rr,cells,st,allocation=al);resamples(rr,cells);rb=rebuild(rr,cells,st,al,G/'controls_empty_rebuild');records['rebuild_rehearsal']=rb
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker743.cjs'),'keys',str(P/'MACHINE_IDENTITY.json')],check=True,env=env())
 # Explicit rule controls, disjoint from source-only, pilot and main namespaces.
 rules=[{'trial':t,'stage':'rule_controls','cells':['BASELINE__K0','BASELINE__R_6_3','UNIFORM__K0'],'null':False} for t in balanced(743020000,256)]
 reference=[{'trial':q['trial'],'stage':'independent_K0_reference','cells':['BASELINE__K0'],'null':False,'independent_key':True} for q in rules]
 rr,meta=produce('rule_controls',rules);ref,rmeta=produce('rule_reference',reference);by={a:[r for r in rr if r['id']==a] for a in ['BASELINE__K0','BASELINE__R_6_3','UNIFORM__K0']}
 k0=kills(by['BASELINE__K0'],ref);r63=kills(by['BASELINE__R_6_3'],ref);uniform=kills(by['UNIFORM__K0'],ref)
 rule={'status':'PASS','independent_reference':'Same source/control trial, independently drawn core+key at trial+30000','baseline_K0':k0,'R_6_3':r63,'uniform_no_repeat':uniform,'baseline_own_reference':kills(ref,ref)}
 save('RULE_CONTROLS.json',rule)
 assert 'MAP_KILL' in r63['fires'] and 'MAP_KILL' not in k0['fires'],rule
 assert 'GAP_KILL' in r63['fires'] and 'GAP_KILL' not in k0['fires'],rule
 assert uniform['fires'] and not k0['fires'],rule
 # Excluded two balanced actual all-cell packets exercise every producer/scorer/null/physical adapter.
 js=jobs('adapter_controls',2,cells,2,743040000);actual,ameta=produce('adapter_controls',js);az=report(actual,cells,state(),ctrl,'actual_adapter_packets',allocation(js));av=audit('adapter_controls',[q['trial'] for q in js],cells);records['full_size_adapters']={'status':'PASS','receipt':ameta,'slow_and_seed':av}
 for r in src:
  assert [len(s) for s in r['pt']]==LENGTHS
 records['full_size_source_audit']={'status':'PASS','all13_sources_by64_blocks':len(src),'lengths_and_openings':'Node generator and independent Python full-size source adapter; regenerated below'}
 records['rule_controls']=rule;records['power_entrypoint']={'status':'PASS','receipt':'POWER_REHEARSAL.json','not_a_power_claim':True}
 save('CONTROLS.json',{'status':'PASS','seconds':time.monotonic()-start,**records})
 names_v=['sharing_same_clock_curve','sharing_cross_clock_curve','source_legality','source_duplicate_and_menu_rank','Omega','Omega_integer_two_tail_rank','five_floor_joint','complete_nine_body_C5','R_J_M_and_E','NO_DOUBLE_KILL','GAP_KILL','MAP_KILL','BAND_KILL','FLOOR_KILL','rule_controls','paired_exact_test','J_sign_test','quantile_boundaries_T','NULL_REACHES','whole_rule_power','instrument_gate','forecast_and_selection','all_first_match_verdicts','finalizer','whole_cohort_validator','physical_encoder_decoder','null_validator','source_validator']
 names_d=['same_host_comparisons','language_tables','joint_corner_E_intervals','within_corner_RJM','S2_E8','five_occupancy_bins','gaps2_12','Omega_O_V_total','H_and_passage_lengths','13_run_census','exact_mask_report_only','paired_J_vs_K0_and_null','K0_cell_E_ratio_interval','conditional_source_bits','2000_whole_block_resamples','all_table_renderer','empty_rebuild','whole_cohort_validation_adapter']
 save('CONTROL_CHECKLIST.json',{'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'before_first_study_cipher_block':True,'items':{n:{'class':'VERDICT' if n in names_v else'DESCRIPTIVE','status':'DONE','receipt':'CONTROLS.json','note':'Forecast/selection and instrument decisions additionally rehearsed on serialized primitive counts; actual excluded pilot will supply values.'} for n in names_v+names_d},'late_descriptive':[]})
 save('STAGE3.json',{'status':'PASS','seconds':time.monotonic()-start,'rule_controls':rule,'preblock_repairs':load(P/'REPAIRS.json')});seal('PRE_PILOT_SEAL.json',extra=[P/'RULE_CONTROLS.json',P/'MACHINE_IDENTITY.json']);clock('stage3_controls_checkpoint');assert time.monotonic()-start<=2400
if __name__=='__main__':run()
