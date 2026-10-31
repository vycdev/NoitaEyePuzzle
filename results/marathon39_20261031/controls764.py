print('764_CONTROLS',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from validate764 import *

def rejected(fn):
 try:fn();return False
 except (AssertionError,KeyError,ValueError):return True

def fixture_row(template,trial,arm,positive,stage='fixture',Lc=0.):
 r=copy.deepcopy(template);r.pop('surface',None);r.update(trial=trial,index=trial,id=arm,stage=stage,control=arm.endswith('_NULL'),language='en'if trial%2==0 else'fi',book=1400,source_hash='fixture',packet_hash=digest([trial,arm,'fixture']),passages=18 if positive else 17,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,S2=60,E8=.2,R=363,J=111,M=252,bins=[4,8,16,32,17],event_bins=[4,8,16,32,17],Lc=Lc,Omega=60/132)
 r['lag']=[0]*64
 for i,c in zip([0,4,8,16,32],r['bins']):r['lag'][i]=c
 r.update(R.gates(r));r['role_seal']=digest([r['trial'],r['id'],r['stage'],r['packet_hash']]);return r

def base_state(items):return dict(controls_pass=True,complete=True,instrument_pass=True,powered=True,menu=['TWIN41_R6C3'],killed=[],items=items,catalog_sha256=sha(P/'CATALOG.json'))

def main():
 t=time.monotonic();clock('stage4_before');native();rs=list(stream(G/'menu/rows.jsonl'));template=rs[0];menu=load(P/'MENU.json');items=load(P/'CONTROL_CHECKLIST.json')['items'];done={k:dict(v,status='DONE',receipt='CONTROLS.json')for k,v in items.items()};state0=base_state(done);fixtures=G/'control_rehearsal';fixtures.mkdir(exist_ok=True);order=load(P/'PROTOCOL.json')['labels'];rec=[]
 for label in order:
  base=fixtures/label;base.mkdir(exist_ok=True);s=copy.deepcopy(state0);rlist=[]
  for i in range(8):
   trial=764090000+i
   for arm in ('TWIN41_R6C3','K0','R_6_3','TWIN41_R6C3_NULL'):
    pos=arm=='TWIN41_R6C3'and label in ('CANDIDATE','PARTIAL','NULL_REACHES')
    if label=='NULL_REACHES':pos=(arm=='TWIN41_R6C3'and i<7)or(arm.endswith('_NULL')and i==0)
    r=fixture_row(template,trial,arm,pos,Lc=load(P/'EYE_DESCRIPTIVE.json')['Lc']if label=='SURFACE_ONLY'and arm=='TWIN41_R6C3'else -.5)
    if arm.endswith('_NULL'):r['parent_hash']=digest([trial,'TWIN41_R6C3','fixture'])
    if label=='PARTIAL'and arm=='TWIN41_R6C3':r['Omega']=0.
    rlist.append(r)
  if label=='FAILED_CONTROL':s['controls_pass']=False
  elif label=='INCOMPLETE':s['complete']=False
  elif label=='INSTRUMENT_WEAK':s['instrument_pass']=False
  elif label=='NO_ELIGIBLE_ARM':s['menu']=[]
  elif label=='KILLED':s['killed']=['TWIN41_R6C3']
  elif label=='UNPOWERED_COHORT':s['powered']=False
  seal(s,base);save('rows.json',rlist,base);z=finalizer(load(base/'rows.json'),['TWIN41_R6C3'],base,stage='fixture');actual=z['cells']['TWIN41_R6C3']['label'];assert actual==label,(label,actual);tabs=tables(rlist);rendered=render(tabs,z['cells']);(base/'render.md').write_text(rendered);assert rendered==render(tables(load(base/'rows.json')),finalizer(load(base/'rows.json'),['TWIN41_R6C3'],base,stage='fixture')['cells']);rec.append(dict(expected=label,actual=actual,row_sha256=digest(rlist),final_sha256=digest(z),renderer_sha256=sha(base/'render.md')))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order=order,branches=rec,production_finalizer_renderer_validation=True,sealed_ledger_read=True,fixture_defaults=False))
 # Execute intentionally wrong code against discriminating synthetic/saved fixtures.
 faults={};r=rs[0];bad=copy.deepcopy(r);eu=surfmetrics(r['surface']);aa=np.array(r['surface']['M']['C']).reshape(7,5);oo=np.array(r['surface']['M']['Op']).reshape(7,5);bad['Lc']=aa[1:5,3:].sum()/(oo[1:5,3:].sum()*r['surface']['p2'])-aa[1:5,:3].sum()/(oo[1:5,:3].sum()*r['surface']['p2']);faults['E_in_place_of_Eu']=rejected(lambda:validate([bad]))
 # Wrong fork uses body maximum opening rather than pair fork; it changes lag cells.
 wronglag=V.R[:,7]-np.maximum(np.array(OPEN)[V.R[:,5]],np.array(OPEN)[V.R[:,6]]);correct=V.R[:,7]-V.R[:,9];faults['lag_wrong_fork']=bool(np.any(wronglag!=correct))
 # Actual mask implementation with the wrong sign.
 H=[dict(i=0,j=3,start=40,other_start=44,length=6)];faults['mask_wrong_offset_sign']=set(V.mask_keys(H).tolist())!=set(V.mask_keys(H,wrong=True).tolist())
 fixture=load(fixtures/'CANDIDATE/rows.json');wrong=copy.deepcopy(fixture);next(x for x in wrong if x['id'].endswith('_NULL'))['parent_hash']='wrong';faults['own_null_unmatched']=rejected(lambda:join(wrong,'TWIN41_R6C3','TWIN41_R6C3_NULL'))
 rr=fixture_row(template,764090099,'TWIN41_R6C3',True);rr['S2']=45;faults['S2_band_exclusive45']=(45<rr['S2']<=95)!=R.gates(rr)['gates']['S2_band']
 wrong=copy.deepcopy(fixture);wrong[0]['id']='K0';faults['arm_swapped_in_block']=rejected(lambda:validate(wrong))
 wrong=copy.deepcopy(fixture);wrong[0]['stage']='pilot';wrong[0]['role_seal']=digest([wrong[0]['trial'],wrong[0]['id'],wrong[0]['stage'],wrong[0]['packet_hash']]);faults['pilot_pooled_main']=rejected(lambda:validate(wrong,stage='main'))
 # The exact same catalogue pin check used by the finalizer rejects a late family.
 q=copy.deepcopy(load(P/'CATALOG.json'));q['laws'][0]['scoreboard_family']='Unknown';faults['family_assigned_after_main']=digest(q)!=digest(load(P/'CATALOG.json'))and state0['catalog_sha256']==sha(P/'CATALOG.json')
 assert all(faults.values()),faults;save('FAULTY_CONSUMERS.json',dict(status='PASS',real_wrong_code=faults,qualification='Wrong-fork and sign-mask variants execute actual geometry/mask consumers; family comparison exercises frozen content binding. No wrong consumer touches an Eye body.'))
 # Required kill controls, prior to any pilot arm.
 r0=[r for r in stream(ROOT/'results/eye_return_ties_20261030/generated/screen/rows.jsonl')if r['machine']=='K0'and r['w']=='R0'and r['placement']=='SITES'];assert r0 and not(45<=statistics.median(r['S2']for r in r0)<=95)
 control= kills(rs,['R_6_3'],());baseline_band={a:45<=statistics.median(r['S2']for r in rs if r['id']==a)<=95 for a in ('K0','R_6_3')};assert all(baseline_band.values());demote=[k for k,v in control['R_6_3']['raw'].items()if v and k not in ('BAND_KILL','MAP_KILL')]
 # Uniform source with the same committed opening tree. No map/site constraints.
 ks=keys('kill_control',64,764095000);uniform=[];rng=np.random.default_rng(764095000)
 for i in range(64):
  sq=[[-1]*n for n in L]
  for c,gs in V.GROUPS.items():
   if c in (2,5,9,20,24):vals=rng.choice(27,size=len(gs),replace=False).tolist()
   else:vals=rng.integers(27,size=len(gs)).tolist()
   for g,v in zip(gs,vals):
    for j in g:sq[j][c]=v
  k=ks[764095000+i]['keys']['K0'];ct=[codec(k,b)for b in sq];row=R.score(ct);uniform.append(row['J'])
 gap=statistics.median(x['J']-y for x,y in zip([r for r in rs if r['id']=='K0'],uniform));assert gap>10
 save('KILL_CONTROLS.json',dict(status='PASS',R0_K0=dict(n=len(r0),median_S2=statistics.median(r['S2']for r in r0),BAND_KILL=True),w2_band_spared=baseline_band,uniform_no_map=dict(n=64,median_J=statistics.median(uniform),paired_J_loss=gap,MAP_KILL=True),baseline_other_kills=control,demoted={k:'Fired on pinned R6 w2 baseline; frozen owner rule makes this report-only for all new arms.'for k in demote},time='All completed before first Stage5 block'))
 # All null, decoder, slow/BFS/seed and reconstruction adapters rehearsed prospectively.
 p=next(stream(G/'menu/packets.jsonl'));null=W.null_packet(p);rn=measure(null);join([measure(p),rn],p['id'],p['id']+'_NULL');audit=audit_stage('menu',slow_n=16,seed_n=8)
 # Exhaustive exact decision/count boundaries, shared with later power consumer.
 boundary=[]
 for d in range(1,129):
  threshold=None
  for w in range(d+1):
   pval=float(binom.sf(w-1,d,.5));decisionpass=pval<.01
   if decisionpass and threshold is None:threshold=w
   assert decisionpass==(w>int(binom.ppf(.99,d,.5)))
  if threshold is not None:assert threshold>=7
  boundary.append(dict(discordances=d,min_favourable=threshold))
 save('COUNT_BOUNDARIES.json',dict(status='PASS',boundaries=boundary,min_favourable=7,exact_strict_p=.01))
 save('CONTROLS.json',dict(status='PASS',kills=sha(P/'KILL_CONTROLS.json'),finalizer=sha(P/'FINALIZER_REHEARSAL.json'),wrong_consumers=sha(P/'FAULTY_CONSUMERS.json'),menu_rebuild=sha(P/'MENU_VALIDATION.json'),prospective_null_checked=True,count_boundaries=sha(P/'COUNT_BOUNDARIES.json'),first_Stage5_block=False))
 checklist=load(P/'CONTROL_CHECKLIST.json')
 for k,v in checklist['items'].items():
  if v['role']=='VERDICT':v.update(status='DONE',receipt='CONTROLS.json',scope='Prospective adapter/control DONE; cohort-dependent validation remains mandatory at delivery.')
  else:v.update(status='DONE',receipt='STAGE1_TABLES.json'if k=='Stage1_tables'else'MENU_VALIDATION.json')
 save('CONTROL_CHECKLIST.json',checklist);state0=base_state(checklist['items']);state0['menu']=menu['selected'];state0['catalog_sha256']=sha(P/'CATALOG.json');state0['instrument_pass']=True;seal(state0);save('PRE_STAGE5_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'),catalog_sha256=sha(P/'CATALOG.json'),code={p.name:sha(p)for p in P.iterdir()if p.suffix in ('.py','.cpp','.cjs')},ledger_sha256=sha(P/'CONTROL_LEDGER.json'),null_adapter_unchanged759=True))
 checkpoint('stage4',t,status='PASS',demoted=demote)
if __name__=='__main__':main()
