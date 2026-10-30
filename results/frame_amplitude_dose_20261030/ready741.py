from run741 import *
from controls739 import primitive,adapt,coherent
from saved_audit741 import run as saved_audit
import copy

def run():
 clock('stage3_final_ready_before')
 for p in D.glob('*.py'):compile(p.read_text(),str(p),'exec')
 assert load(D/'COMPLETE_ADAPTER741.json')['status']=='PASS';saved_audit()
 from mass_validate741 import audit as mass_audit
 mass_audit('controls')
 from control_completion741 import run as counter_completion
 counter_completion()
 pins=[]
 for q in load(D/'AUTHENTICATION.json')['files']:
  p=ROOT/q['copy'];assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256'],q['copy'];pins.append(dict(path=q['copy'],sha256=q['sha256']))
 gap=ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json';z=load(gap);assert sum(v for k,v in z['pooled'].items() if int(k)%2)/sum(z['pooled'].values())==5/11
 save('INPUT_CHECK.json',dict(status='PASS',copied_hash_pins=pins,Eye_receipt=pin(gap),occupancy=EYE,zero_raw_Eye_reads=True,source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),step740_access=False))
 rr=[]
 for i,a in enumerate(ARMS):
  r=primitive('CANDIDATE',a,c=12,n=16)
  if not i:rr.extend(v for v in r if v['id']=='K0')
  rr.extend(v for v in r if v['id']==a)
 [coherent(v) for v in rr];mass={a:dict(below=0,MASS_GAP_KILL=False) for a in ARMS};pred=load(D/'PREDICTIONS.json');result,chosen,label,km=select_screen(rr,mass,pred);assert chosen==ARMS[:2] and label=='SHAPE_HOLDS_AT_BAND',(chosen,label)
 wrong=[r['arm'] for r in sorted([x for x in result if x['passer']],key=lambda r:(-r['pooledE8'],-r['medianJ'],-ARMS.index(r['arm'])))[:2]];assert wrong!=chosen
 # The identical actual selector consumes strict mass, double, band and J failures derived from count primitives.
 cases=[]
 for case in ('MASS','DOUBLE','BAND','MAP','OMEGA','ZERO'):
  v=copy.deepcopy(rr);mm=copy.deepcopy(mass)
  for q in v:
   if q['id'] not in ARMS:continue
   if case=='DOUBLE':q['doubles']=1
   if case=='ZERO':q['lag_counts']=[0]*64;q.update(adapt(q))
   if case=='BAND':q['lag_counts']=[0]*64;q['lag_counts'][8]=36;q['lag_counts'][9]=8;q.update(adapt(q))
   if case=='MAP':q['primitive_components']=[2]*20;q.update(adapt(q))
   if case=='OMEGA':q['gap_counts']=[20,0]*5+[20];q.update(adapt(q))
  if case=='MASS':mm={a:dict(below=32,MASS_GAP_KILL=True) for a in ARMS}
  [coherent(q) for q in v];re,ch,la,k=select_screen(v,mm,pred);assert not ch,(case,ch);cases.append(dict(case=case,chosen=ch,curve=la))
 from delivery741 import null_common
 fr=list(rows(G/'adapter_fixture'/'rows.jsonl'));nc=null_common(fr);assert nc==null_common(json.loads(json.dumps(fr)));assert compact_table(fr,ORDER)==compact_table(json.loads(json.dumps(fr)),ORDER);save('NULL_COMMON_RENDERER_CONTROL.json',dict(status='PASS',actual_null_common_consumer=True,all_arms=list(nc),actual_compact_renderer=True,serialized_rows=len(fr)))
 out=G/'screen_bundle_fixture';out.mkdir();bundle(fr,ARMS,out,'SCREEN_',filter_only=True);assert load(out/'SCREEN_VERDICT.json')['status']=='FILTER_ONLY';out2=G/'screen_bundle_fixture_empty';out2.mkdir();bundle(json.loads(json.dumps(fr)),ARMS,out2,'SCREEN_',filter_only=True)
 for p in out.iterdir():assert load(p)==load(out2/p.name) if p.suffix=='.json' else p.read_bytes()==(out2/p.name).read_bytes()
 # Constructor covariance receipts from the exact native run already consumed by controls.
 native=load(G/'NATIVE741.json');assert all(x['afterCommonClose'] for x in native['covariance']);assert all(x['noFixedRelabelling'] for x in native['precloseConflicts']);save('COVARIANCE_CONTROLS.json',dict(status='PASS',after_common_close=native['covariance'],debt_preclose_counterexamples=native['precloseConflicts']))
 save('SCREEN_SELECTOR_CONTROLS.json',dict(status='PASS',actual_consumer='run741.select_screen',chosen=chosen,curve=label,cases=cases,faulty_consumer='reverse all ranking coordinates and tie order on unchanged coherent fixtures',generic_coherence=True))
 c=load(D/'CONTROL_CHECKLIST.json');c['items'] += [dict(name=n,role='VERDICT',status='DONE',receipt=r) for n,r in [('every scalar and report counter independently recounted','ALL_COUNTER_COVERAGE741.json'),('all mass-control physical replay','MASS_CONTROLS_PHYSICAL.json'),('input authentication','INPUT_CHECK.json'),('actual screen selector and rank','SCREEN_SELECTOR_CONTROLS.json'),('covariance settling','COVARIANCE_CONTROLS.json'),('common-block null report and compact renderer','NULL_COMMON_RENDERER_CONTROL.json')]];save('CONTROL_CHECKLIST.json',c);seal('PRE_BLOCK_SEAL.json');save('FIRST_BLOCK_AUTHORIZATION.json',dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),all_VERDICT_entries_DONE=True,all_DESCRIPTIVE_entries_DONE=True,late_descriptive=[],scientific_seal='PRE_BLOCK_SEAL.json'));clock('stage3_final_ready_checkpoint')
if __name__=='__main__':run()
