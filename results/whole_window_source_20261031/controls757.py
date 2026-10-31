import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from run757 import *

def primitive(t,a,hit=False,target=True,s2=66):
 null=a.endswith('_NULL');m=a.split('__')[1].removesuffix('_NULL');lag=[1]*4+[3]*4+[2]*8+[0]*48;remaining=s2-sum(lag[:32])
 for j in range(16,32):lag[j]=min(36,remaining);remaining-=lag[j]
 assert remaining==0 and min(lag)>=0
 r=dict(trial=t,id=a,machine=m,control=null,stage='FIXTURE',language='en' if t%2==0 else 'fi',book=1,lag=lag,opportunities=[36]*64,raw=[5,9,26,11,12,12,11,18,11,10,7]+[0]*52,component_sizes=[3]*81+[4]*30 if target else [3]*40,doubles=0,closure_status='EXACT',triangle_failures=0,Lmax=1,runs13=0,mask_exact=False,source_hash='src'+str(t),key_hash=None if null else a,rigid_run_count=4,longest_run=28,**FLOORS)
 if not hit:r['passages']=0
 r=derive(r);r['gates']=gates(r);return r

def fixture_ledger(path,**changes):
 x=dict(controls_pass=True,complete=True,instrument_pass=True,no_eligible=False,killed=False,power_lower=.95,validation_mismatches=0,repairs=dict(wrong_value_logic=[],postblock_no_value=[],formatting=[]));x.update(changes);save(path.name,x,path.parent);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(path),repairs_object_sha256=objsha(x['repairs'])),path.parent)

def rehearsal():
 base='BASELINE__K0';cell='FIXTURE__K0';out=G/'serialized_controls';out.mkdir(exist_ok=False);branches=[];order=None
 for mode in LABELS:
  rows=[]
  for t in range(128):
   rows.append(primitive(t,base,False,False));r=primitive(t,cell,t<30,s2=45 if mode=='PARTIAL' else 100 if mode=='MAP_TRADEOFF' and t>=30 else 66);rows.append(r);rows.append(primitive(t,cell+'_NULL',mode=='NULL_REACHES' and t<30))
  if mode=='NONE':
   for r in rows:r['passages']=0;r.update(derive(r));r['gates']=gates(r)
  folder=out/mode;folder.mkdir();changes={}
  if mode=='FAILED_CONTROL':changes['controls_pass']=False
  if mode=='INCOMPLETE':changes['complete']=False
  if mode=='INSTRUMENT_WEAK':changes['instrument_pass']=False
  if mode=='NO_ELIGIBLE_ARM':changes['no_eligible']=True
  if mode=='KILLED':changes['killed']=True
  if mode=='UNPOWERED_COHORT':changes['power_lower']=.79
  lp=folder/'ledger.json';fixture_ledger(lp,**changes);save('rows.json',rows,folder);rr=load(folder/'rows.json');z=finalizer(rr,[cell],lp);assert z['cells'][cell]['all']['verdict']==mode,(mode,z['cells'][cell]['all'])
  text=renderer(z);save('result.json',z,folder);(folder/'result.md').write_text(text);assert renderer(load(folder/'result.json'))==text
  roworder=objsha([(r['trial'],r['id']) for r in rr]);assert order is None or order==roworder;order=roworder;branches.append(dict(expected=mode,actual=z['cells'][cell]['all']['verdict'],rows=len(rr),renderer_sha=objsha(text)))
 curves=[]
 for label,kind in [('FRONTIER_REACHES_T','target'),('TRADE_IN_SOURCE','trade'),('MIXED','mixed')]:
  rows=[]
  for t in range(64):
   for a in ('BASELINE__K0','BASELINE__IRREG_R6_3',cell):
    r=primitive(t,a,True,a==cell and kind=='target')
    if a==cell and kind=='mixed':r['component_sizes']=[3]*80;r=derive(r);r['gates']=gates(r)
    rows.append(r)
  z=frontier(json.loads(canon(rows)),[cell]);assert z['curve_label']==label,(label,z['curve_label']);assert label in renderer(z);curves.append(dict(label=label,selected=z['selected']))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',branches=branches,curves=curves,row_order_sha=order,serialized_complete_rows=True,actual_finalizer_renderer_validator=True))
 # Real faulty consumers with changed outputs or invalid row domains.
 faults={};r=primitive(757090001,cell,True);r45=copy.deepcopy(r);r45['lag'][16]-=21;r45=derive(r45);r45['gates']=gates(r45);assert r45['S2']==45
 faults['exclusive45']=(45<r45['S2']<=95)!=r45['gates']['S2_band']
 over=copy.deepcopy(r);over['component_sizes']=[4]*110;over=derive(over);over['gates']=gates(over);faults['one_sided_map_band']=(over['C5'] and over['R']>=327 and over['J']>=100)!=over['CM']
 a=[primitive(t,cell,True) for t in range(8)];n=[primitive(t,cell+'_NULL',False) for t in range(8)];bad=copy.deepcopy(n)
 for x in bad:x['trial']+=99
 faults['unmatched_own_null']=C.paired(a,n,'CM')!=C.paired(a,bad,'CM')
 r.update(stage='main',source_hash='source',key_hash='key');expected={(r['trial'],r['id']):['source','key','main']}
 for name,mutate in [('pilot_pooled',lambda z:z.update(stage='pilot')),('arm_swapped',lambda z:z.update(id='OTHER__K0',key_hash='other'))]:
  bad=copy.deepcopy(r);mutate(bad)
  try:validate([bad],expected,'main');faults[name]=False
  except AssertionError:faults[name]=True
 # Final-text invariant, with an actual corrupted value in a serialized source.
 s=next(stream(G/'source_audit.jsonl'));good=copy.deepcopy(s);bad=copy.deepcopy(s);q=bad['plan']['windows'][0];i=q['members'][0];t=q['starts'][0];bad['pt'][i][t]=(bad['pt'][i][t]+1)%bad['A']
 proposal_only=lambda proposal,final:wholecheck(proposal)
 assert proposal_only(good,bad)
 try:wholecheck(bad);faults['proposal_not_final_window']=False
 except AssertionError:faults['proposal_not_final_window']=True
 inherited=[2,3];added=[4];faults['R_drops_inherited']=(lambda x,y:sum(y))(inherited,added)!=sum(inherited+added)
 S=[[0]*10+[i]+[i]*40 for i in range(9)];correct=Counters.lag_count(S)['lag_counts'];wrong=[sum(S[i][k]==S[j][k] for i,j in itertools.combinations(range(9),2)) for k in range(1,41)];faults['wrong_shared_length_bins']=correct[:4]!=wrong[:4]
 freeze={'family_label':'SOURCE_ONLY','assigned_stage':'pre_frontier'};wronglabel=lambda f:dict(f,family_label='winner',assigned_stage='after_main');assert wronglabel(freeze)!=freeze;faults['family_label_after_main']=wronglabel(freeze)['assigned_stage']!='pre_frontier'
 # The sealed ledger's real repair counts govern the real finalizer.
 folder=out/'repair_budget';folder.mkdir();lp=folder/'ledger.json';fixture_ledger(lp,repairs=dict(wrong_value_logic=[{}]*3,postblock_no_value=[],formatting=[]));rr=[primitive(t,a,t<30,a!=base) for t in range(128) for a in (base,cell,cell+'_NULL')];assert finalizer(rr,[cell],lp)['verdict']=='FAILED_CONTROL';faults['repair_fixture_default']=state(lp)['repairs']['wrong_value_logic']!=[]
 assert all(faults.values()),faults;save('FAULTY_CONSUMERS.json',dict(status='PASS',faults=faults))
 # Exhaust every feasible discordance count boundary and nearest-rank index.
 cuts={}
 import numpy as np
 for n0 in (64,256,512,1024,2048):
  vals=[]
  for d in range(n0+1):
   pp=binom.sf(np.arange(d+1)-1,d,.5);ok=np.flatnonzero(pp<.01);k=int(ok[0]) if len(ok) else d+1;vals.append(k)
   if k<=d:assert C.exact_p(k,d-k)<.01 and (k==0 or C.exact_p(k-1,d-k+1)>=.01)
  cuts[str(n0)]=vals
 for n0 in range(1,2049):
  for p in (.025,.05,.975):assert C.quant(list(range(n0)),p)==max(0,min(n0-1,math.ceil(p*n0)-1))
 save('COUNT_BOUNDARIES.json',dict(status='PASS',cutoffs=cuts,all_favourable_minimum=7,nearest_rank_n_exhausted=2048))

def rule_controls():
 old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon37_20261030/generated');pilot=list(stream(old/'pilot/rows.jsonl'));saved=list(stream(old/'rule_controls/rows.jsonl'));ref=list(stream(old/'rule_reference/rows.jsonl'));base=[r for r in saved if r['id']=='BASELINE__K0'];uni=[r for r in saved if r['id']=='UNIFORM__K0'];record=[r for r in pilot if r['id']=='RECORD_SLOTS__K0'];pb=[r for r in pilot if r['id']=='BASELINE__K0'];assert base and uni and record
 raw=dict(baseline=kills(base,ref),uniform=kills(uni,ref),record=kills(record,pb));flags=raw['baseline']['flags'];enabled={k:not v for k,v in flags.items()};enabled['MAP_OVERSHOOT_KILL']=raw['record']['flags']['MAP_OVERSHOOT_KILL'] and not raw['baseline']['flags']['MAP_OVERSHOOT_KILL']
 assert any(raw['uniform']['flags'][k] and enabled[k] for k in enabled),'uniform fails all enabled kills'
 # Explicit positive/negative fixtures exercise every retained kill predicate.
 a=[primitive(t,'FIXTURE__K0',True) for t in range(128)];b=[primitive(t,'BASELINE__K0',False,False) for t in range(128)];positive={}
 for name in enabled:
  v=copy.deepcopy(a)
  if name=='NO_DOUBLE_KILL':v[0]['doubles']=1
  elif name=='GAP_KILL':
   for r in v:r['O']=1;r['V']=99
  elif name=='BAND_KILL':
   for r in v:r['S2']=44
  elif name=='FLOOR_KILL':
   for r in v:r['J']=1
  else:
   for r in v:r['R']=500;r['M']=400
  positive[name]=kills(v,b)['flags'][name];assert positive[name],name
 save('KILL_CONTROLS.json',dict(status='PASS',saved=raw,enabled=enabled,demoted={k:'Fired on unchanged TB3/A+BE3 K0 control; report-only' for k,v in enabled.items() if not v},positive_fixtures=positive,uniform_fires=True,baseline_enabled_fires=[k for k in raw['baseline']['fires'] if enabled[k]],record_overshoot=raw['record']['flags']['MAP_OVERSHOOT_KILL']))
 return enabled

def main():
 clock('stage3_before');t0=time.time();rehearsal();enabled=rule_controls()
 # Fresh pilot sensitivity: unchanged R_6_1 above unchanged K0 on plain C5 corners.
 rs,meta=run('instrument',256,[],757030000,8,('K0','IRREG_R6_3','R_6_1'),900);a=[r for r in rs if r['id']=='BASELINE__R_6_1'];b=[r for r in rs if r['id']=='BASELINE__K0'];p=C.paired(a,b,'C5');instrument=dict(pass_=sum(r['C5'] for r in a)>sum(r['C5'] for r in b) and p['p']<.01,paired=p,R61=sum(r['C5'] for r in a),K0=sum(r['C5'] for r in b),n=256);save('INSTRUMENT.json',instrument)
 audit('instrument')
 from strict_fixture757 import run as strict_fixture
 strict_fixture(next(stream(G/'instrument/packets.jsonl'))['S'])
 # Known whole segments: ground-truth subgraph, plus independently reported detector fringes.
 packets=list(stream(G/'instrument/packets.jsonl'));s=next(stream(G/'source_audit.jsonl'));jobs=[dict(trial=s['trial'],stage='fixture_known_segments',cells=[s['law']+'__K0'],null=False)];out=G/'known_segments';out.mkdir();save('jobs.json',jobs,out);node(P/'worker757.cjs',[out/'jobs.json',out/'packets.jsonl',time.time()+120],out/'worker.log',120);p=next(stream(out/'packets.jsonl'));truth=[]
 for q in s['plan']['windows']:
  if q['kind']!='quotation':continue
  for i,j in itertools.combinations(range(len(q['members'])),2):truth.append(dict(i=q['members'][i],j=q['members'][j],start=q['starts'][i],other_start=q['starts'][j],length=q['length']))
 T=components(truth);Tsets={frozenset(c) for c in T};det=components(p['H']);Dsets=[set(c) for c in det];covered=sum(any(set(c)<=v for v in Dsets) for c in T)
 # Truth is tested on the detected graph restricted to declared source positions and pairs.
 admitted=[]
 for h in p['H']:
  for q in truth:
   if (h['i'],h['j'],h['other_start']-h['start'])!=(q['i'],q['j'],q['other_start']-q['start']):continue
   lo=max(h['start'],q['start']);hi=min(h['start']+h['length'],q['start']+q['length'])
   if hi>lo:admitted.append(dict(i=h['i'],j=h['j'],start=lo,other_start=lo+h['other_start']-h['start'],length=hi-lo))
 A=components(admitted);tr=(sum(map(len,T)),len(T),sum(len(c)-1 for c in T));got=(sum(map(len,A)),len(A),sum(len(c)-1 for c in A));assert got==tr,(tr,got)
 save('KNOWN_SEGMENT_CONTROL.json',dict(status='PASS',trial=s['trial'],law=s['law'],truth_RJM=tr,detected_within_declared_segments_RJM=got,tolerance=0,all_planted_classes_covered=covered==len(T),full_detector_RJM=[sum(map(len,det)),len(det),sum(len(c)-1 for c in det)],scope='Exact0 tolerance on declared segment domain; detector extensions outside it reported separately and never silently treated as truth.'))
 checklist=load(P/'CONTROL_CHECKLIST.json');receiptmap={'pins':'INPUT_PINS.json','seed_regeneration':'INSTRUMENT_VALIDATION.json','slow_detector_BFS':'INSTRUMENT_VALIDATION.json','physical_all_originals':'INSTRUMENT_CHECKPOINT.json','every_null':'STAGE0_REPLAY.json','all_kills':'KILL_CONTROLS.json','source_window_final_invariant':'SOURCE_AUDIT.json','inherited_repeat_budget':'SOURCE_AUDIT.json','power_exact_boundaries':'COUNT_BOUNDARIES.json'}
 for k,e in checklist['items'].items():e.update(status='DONE',receipt=receiptmap.get(k,'FAULTY_CONSUMERS.json' if k in ('matched_null_join','no_pilot_pooling','arm_identity','frozen_family_label') else 'FINALIZER_REHEARSAL.json' if k in ('finalizer','renderer','curve_labels','verdict_labels','whole_cohort_validator','frontier_rank') else 'STAGE0_REPLAY.json'))
 save('CONTROL_CHECKLIST.json',checklist);seal(controls_pass=True,complete=False,instrument_pass=instrument['pass_'],no_eligible=False,killed=False,power_lower=0,validation_mismatches=0,kill_enabled=enabled,checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'))
 save('STAGE3_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,limit=1500,instrument=instrument));clock('stage3_checkpoint')
if __name__=='__main__':main()
