from instrument746 import *
import random,copy

def write_ledger(path,entries,**kwargs):
 z={'step':746,'entries':entries,**kwargs};save(path.name,z,path.parent);save(path.name+'.seal',{'sha256':hashlib.sha256(canonical(z).encode()).hexdigest()},path.parent)
def specimen(arm,t,on=True,s2=60):
 h={'1':627,'3':80,'4':40} if on else {'1':1027}
 r={'id':arm,'trial':746010000+t,'language':'en' if t%2==0 else 'fi','book':{'id':0},'control':arm.endswith('_NULL'),'source_hash':str(t),'key_hash':arm,'R':400 if on else 0,'J':120 if on else 0,'M':280 if on else 0,'component_histogram':h,'b':120. if on else 80.,'S2':s2,'E8':.2,'occupancy_1_4':4/144,'occupancy_5_8':11/144,'triangle_failures':0,'closure_status':'AT_LEAST','passages':18 if on else 0,'extras':13 if on else 0,'closures':69 if on else 0,'noncommuting':119 if on else 0,'triangle_agreements':25 if on else 0}
 r.update(joined(r));r['role_digest']=role_digest(r);return r

def fixture(mode='EDGE_HOLDS'):
 rs=[]
 for t in range(4096):
  for arm in ('K0','R_6_3','R_6_3_NULL','K0_NULL'):
   on=t<(64 if arm=='R_6_3' else 8);s=60
   if arm=='R_6_3' and 16<=t<32:s=30
   if arm=='R_6_3_NULL' and 32<=t<48:s=30
   if arm=='R_6_3_NULL' and 48<=t<64:s=120
   if arm=='R_6_3' and 64<=t<80:s=120
   if mode=='K0_EDGE_LOST' and arm=='R_6_3':on=t<8
   if mode=='CROSSING_ONLY' and arm=='R_6_3_NULL':on=t<64;s=60
   if mode=='UNPOWERED' and arm=='R_6_3_NULL':s=60 if t<6 else 30
   if mode=='INCOMPLETE' and arm=='R_6_3_NULL':continue
   rs.append(specimen(arm,t,on,s))
 return rs

def main():
 clock('stage1_controls_before');receipts={};pairs=list(itertools.combinations(range(5),2))
 for mask in range(1024):
  es=[p for k,p in enumerate(pairs) if mask&(1<<k)];assert union(es,5)==bfs(es,5)
 receipts['graph_oracles']={'graphs':1024,'UF_BFS':True}
 truth=union([(100,200),(200,300)])
 receipts['faulty_graph_consumers']={f:union([(100,200),(200,300)],fault=f)!=truth for f in ('singleton','opening','rank')};assert all(receipts['faulty_graph_consumers'].values())
 z=specimen('K0',0);z['S2']=67
 assert joined(z)['context_corner']==False and joined(z,'corner')['context_corner']==True
 z['S2']=45;assert joined(z)['band'] and not joined(z,'band')['band']
 receipts['actual_corner_and_band_faults']={'S2_67_upper_removed_caught':True,'S2_45_strict_lower_caught':True}
 # Every floor and each kill/exclusion, at equality and one below.
 for k,cut in FLOORS.items():
  a=specimen('K0',1);assert joined(a)['hits'][k];a[k]=cut-1;assert not joined(a)['joint']
 for k,v in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
  a=specimen('K0',1);a[k]=v;assert not joined(a)['joint']
 for k,v in [('occupancy_1_4',7/144),('occupancy_5_8',7/144),('S2',44),('S2',96)]:
  a=specimen('K0',1);a[k]=v;assert not joined(a)['group_corner']
 a=specimen('K0',1);a['J']=110;assert not joined(a)['E'];receipts['floors_kills_conjunctions']='PASS'
 for n in range(21):
  for w in range(n+1):
   exact=sum(math.comb(n,k) for k in range(w,n+1))/2**n if n else 1.;assert abs(paired([True]*w+[False]*(n-w),[False]*w+[True]*(n-w))['p']-exact)<1e-14
 assert paired([],[])['p']==1 and paired([False]*20,[False]*20)['p']==1
 assert quant([1,2,3,4],.5)==2 and quant([1,2,3,4],.025)==1 and quant([1,2,3,4],.975)==4
 assert cp(0,10)[0]==0 and cp(10,10)[1]==1
 receipts['tails_quantiles_intervals']='PASS'
 rng=random.Random(746001000);S=[[rng.randrange(83) for _ in range(n)] for n in L];core=[rng.randrange(12) for _ in range(35)];S[0][30:65]=core;S[1][40:75]=[(x+29)%83 for x in core];S[0][29]=S[0][65]=core[0];S[1][39]=S[1][75]=(core[0]+30)%83
 H=discover(S);assert H==slow_discover(S);p={'S':S,'H':H,'id':'FIXTURE','trial':746001000,'control':False,'key':{'id':'FIXTURE'},'book':{},'language':'en','source_hash':'fixture'};rr=score(p);assert (rr['R'],rr['J'],rr['M'])==(70,35,35);receipts['detector_packet']={'passages':len(H),'R':rr['R'],'J':rr['J'],'M':rr['M']}
 # Predeclared 16,384-row fixture: 4096 blocks x4 roles. R63 has 64
 # context corners (16 below45), 48 banded; K0/null each8. Of56
 # R63-only context corners,16 occur with null below and16 with null above.
 save('FIXTURE_EXPECTATIONS.json',{'before_fixture_execution':True,'rows':16384,'blocks':4096,'R63_context':64,'R63_banded':48,'K0_context_and_banded':8,'R63_null_context_and_banded':8,'context_discordances_R63_null':[56,0],'banded_discordances_R63_K0':[40,0],'inband_common_banded_R63_null':[8,0],'note':'16 R63-only context corners have original below45;16 have null below45;16 have null above95;remaining8 both in band'})
 path=G/'fixture_controls.json';entries=[{'name':'fixture_control','role':'VERDICT','status':'DONE','receipt':'controls746.py'}];write_ledger(path,entries)
 rs=json.loads(canonical(fixture()));assert len(rs)==16384;adapter(rs);q=summary(rs);assert q['all']['R_6_3']['context_corner']['count']==64 and q['all']['R_6_3']['banded_context_corner']['count']==48
 b=band_final(rs,rs,path);assert b['label']=='EDGE_HOLDS' and b['vs_K0']['wins']==40 and b['vs_own_null_in_band_common']['wins']==8,b
 assert test_pairs(by_pair(rs,'R_6_3','R_6_3_NULL'),'context_corner')['wins']==56
 (G/'fixture_rows.jsonl').write_text(''.join(canonical(r)+'\n' for r in rs))
 branch=[]
 for mode in ('EDGE_HOLDS','CROSSING_ONLY','K0_EDGE_LOST','UNPOWERED','INCOMPLETE'):
  rows=json.loads(canonical(fixture(mode)));adapter(rows);v=band_final(rows,rows,path);assert v['label']==mode,(mode,v);render(summary(rows));branch.append({'expected':mode,'actual':v['label']})
 bad=G/'fixture_failed.json';write_ledger(bad,[{'name':'not_done','role':'VERDICT','status':'PENDING'}]);assert band_final(rs,rs,bad)['label']=='FAILED_CONTROL';branch.append({'expected':'FAILED_CONTROL','actual':'FAILED_CONTROL'})
 receipts['band_branches']=branch
 # Actual tension finalizer with serialized fixture rows, and sealed control overrides.
 tension_cases=[]
 for expected,ke,re,repair,override in [('TENSION_HOLDS',20,0,False,None),('REPAIRED',20,0,True,None),('NO_TENSION',4,4,False,None),('INCONCLUSIVE',0,0,False,None),('FAILED_CONTROL',20,0,False,'FAILED_CONTROL'),('UNPOWERED',20,0,False,'UNPOWERED'),('DEFINITION_ARTEFACT',20,0,False,'DEFINITION_ARTEFACT')]:
  rows=[]
  for t in range(256):
   for arm in ORDER:rows.append(specimen(arm,t,t//2<(ke if arm=='K0' else re if arm=='R_6_3' else 80 if repair and arm=='R_6_2' else 0)))
  led=G/('fixture_'+expected+'.json');write_ledger(led,entries if expected!='FAILED_CONTROL' else [{'name':'missing','role':'VERDICT','status':'PENDING'}],tension_override=override)
  rows=json.loads(canonical(rows));adapter(rows);v=tension(rows,led);assert all(x['verdict']==expected for x in v.values()),(expected,v);render(summary(rows));assert tension(list(reversed(rows)),led)==v;tension_cases.append({'expected':expected,'actual':[v[s]['verdict'] for s in SCOPES]})
 receipts['tension_branches']=tension_cases
 labels=[(False,True,'a','a',[],False,'FAILED_CONTROL'),(True,False,'a','a',[],False,'INCOMPLETE'),(True,True,'a','b',[],False,'DISAGREES_VERDICT'),(True,True,'a','a',[1],False,'DISAGREES_COUNT'),(True,True,'a','a',[],True,'AGREES_SUBSET'),(True,True,'a','a',[],False,'AGREES_ALL')]
 for args in labels:assert replication(*args[:-1])==args[-1]
 receipts['replication_branches']=[x[-1] for x in labels]
 swapped=copy.deepcopy(rs);swapped[0]['id'],swapped[1]['id']=swapped[1]['id'],swapped[0]['id']
 try:adapter(swapped);raise RuntimeError('missed arm swap')
 except AssertionError:pass
 try:render(q,list(reversed(ORDER)));raise RuntimeError('missed row order')
 except AssertionError:pass
 try:adapter(rs+[rs[0]]);raise RuntimeError('missed duplicate')
 except AssertionError:pass
 receipts['faulty_identity_report_consumers']={'within_block_arm_swap':'caught by role digest','report_row_order':'caught by frozen order','duplicate':'caught','reversed_storage':'same finalizer'}
 # Rehearse every descriptive table, validator, real renderer and bootstrap now.
 for name,obj in [('summary',q),('band',band_tables(rs)),('cross',cross_table(by_pair(rs,'R_6_3','R_6_3_NULL'))),('census',census(rs)),('bootstrap',bootstrap_contrast(by_pair(rs,'R_6_3','K0'),'banded_context_corner'))]:
  save('fixture_'+name+'.json',obj,G);assert load(G/('fixture_'+name+'.json'))==obj
 empty=G/'fixture_empty';empty.mkdir(exist_ok=True);save('summary.json',summary(list(stream(G/'fixture_rows.jsonl'))),empty);assert load(empty/'summary.json')==q
 assert sensitivity_label({24:T},{'24':{'R_6_3':{'J':{'q975':100}},'K0':{'J':{'q025':50,'q975':120}}}})=='DEFINITION_ROBUST'
 assert sensitivity_label({24:T},{'24':{'R_6_3':{'J':{'q975':112}},'K0':{'J':{'q025':50,'q975':120}}}})=='DEFINITION_SENSITIVE'
 assert necessary_cap(6)['maximally_nested']['p']>=.01 and necessary_cap(7)['maximally_nested']['p']<.01
 receipts['descriptive_consumers']='summary, band, cross, census, 2000 block bootstrap, sensitivity, empty rebuild PASS'
 save('CONTROLS.json',{'status':'PASS','receipts':receipts,'readable_unknown_text':False});names=['packet_parser','passage_reader','UF_R_J_M_histogram','BFS_R_J_M_histogram','opening_singleton_rank_faults','lag_S2_E8','five_floor_counters','AE_exclusion','closure_UNKNOWN_kill','triangle_conflict_kill','floor_join','occupancy_corner','scalar_upper66','band_lower45','context_corner_E','paired_exact','CP_interval','nearest_rank','role_block_join','arm_swap','report_order','replication_labels','tension_all_labels','band_all_labels','sealed_ledger_finalizer','actual_renderer','validation_adapter']
 entries=[{'name':n,'role':'VERDICT','status':'DONE','receipt':'CONTROLS.json'} for n in names]
 entries += [{'name':n,'role':'DESCRIPTIVE','status':'DONE','receipt':'CONTROLS.json'} for n in ['band_split_reducer','cross_table','class_census_intervals','whole_block_2000_bootstrap','sensitivity_labels','empty_table_rebuild']]
 write_ledger(D/'CONTROL_CHECKLIST.json',entries,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_first_full_scan=True)
 save('STAGE1_CONTROLS_CHECKPOINT.json',{'status':'PASS','controls':len(entries),'seconds_from_start':(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()});clock('stage1_controls_checkpoint')
if __name__=='__main__':main()
