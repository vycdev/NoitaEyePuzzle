"""One frozen Eye comparison, with hidden letter steps and hidden naming."""
from mf1188_common import *
from mf1188_bounds import merge
from mf1188_stage1 import make_null,admit
END=START+dt.timedelta(seconds=11400)
def fd_bounds(r):
 if r['status']=='SAT':return [1028,None]
 v=r.get('first_death_cell');return [v,v] if v is not None else r.get('first_death_bracket',[1,None])
def compare(eye,controls):
 e=fd_bounds(eye);cc=[fd_bounds(r['result']) for r in controls];rank=dict(less=sum(c[1] is not None and c[1]<e[0] for c in cc),equal=sum(c[0]==c[1]==e[0]==e[1] for c in cc),greater=sum(e[1] is not None and c[0]>e[1] for c in cc),total=12);rank['unresolved']=12-rank['less']-rank['equal']-rank['greater']
 label='SURVIVAL_EXCESS' if all(c[1] is not None for c in cc) and e[0]>=max(c[1] for c in cc)+20 else 'NO_EXCESS' if e[1] is not None and any(e[1]<c[0]+20 for c in cc) else 'INDETERMINATE'
 return dict(rank=rank,label=label,eye_first_death_interval=e,control_intervals=cc,point_rank=rank['unresolved']==0)
def score_sat(r,tag,ct):
 if r['status']!='SAT':return None
 o=read(ROOT/r['output']['path']);assert replay(host('LP'),o['plaintext'],o['sigma'],o['h'])==ct
 op=G/f'outputs/readability_{tag}.json';mon=child('scripts/mf1188_readability.py',[ROOT/r['output']['path'],op],60,'readability_'+tag);assert mon['reason']=='EXIT';sc=read(op);text=[''.join(ABC[a] for a in row) for row in o['plaintext']]
 if sc['accepted_v3']:
  alert=dict(exact_text=text,model=host('LP'),sigma=o['sigma'],h=o['h'],readability=sc,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True,scope='Report-only legality witness; owner recovery status separately recorded.');write(R/'ALERT1188.json',alert);print('ALERT_READABLE_EYE',json.dumps(alert),flush=True)
 return dict(A27v3_report_only=sc,readable=sc['accepted_v3'],fulltext=text,exact_reencryption=True)
def main():
 clock('stage4_start');gate=read(R/'OWNER_GATE1188.json');look=read(R/'LOOKAHEAD_FREEZE1188.json')['L'];route='ONE_GATED_R_DECODE' if gate['status']=='PASS' and gate['rung']=='R' else 'CRIB_MENU_DRAFT_PLUS_LEGALITY' if gate['status']=='PASS' else 'UNGATED_LEGALITY_ONLY'
 for name in ('DECODER_FREEZE1188','GATE_FREEZE1188'):
  if (R/(name+'.json')).exists():
   frozen=read(R/(name+'.json'))
   for ent in frozen.get('code',[]):assert pin(ent['path'])==ent
   assert pin(frozen['binary']['path'])==frozen['binary']
 if not (R/'READABILITY1188.json').exists():
  op=G/'outputs/readability_prepare.json';mon=child('scripts/mf1188_readability.py',['prepare',op],90,'readability_prepare');assert mon['reason']=='EXIT';write(R/'READABILITY1188.json',read(op))
 op=G/'outputs/prefilter_control.json';assert child('scripts/mf1188_prefilter.py',[op],30,'prefilter_control')['reason']=='EXIT';write(R/'PREFILTER1188.json',read(op))
 if gate['status']=='PASS' and gate['rung']!='R':
  write(R/'CRIB_MENU_REQUEST_DRAFT1188.json',dict(rung=gate['rung'],draft='For a later owner-directed run, freeze a finite list of nine-body plaintext openings at the qualified length, with provenance and exact A27 normalization. Run public_reset_prefilter on every menu entry first, using only cells whose phase is public independently of text/h; reject any inconsistent naming equality partition. Include cell49 only if explicitly supplied; never infer its letter from an opening crib. Then validate the entire frozen menu on fresh plants/parent nulls before a guessed-crib Eye run.',prefilter=pin(ROOT/'scripts/mf1188_prefilter.py'),controls=pin(R/'PREFILTER1188.json'),status='Written draft only; no menu guessed or message sent.',text_dependent_clock='Only eachbody cell0 and postreset cell49 have phase independent of text/h; static-clock prefilter is invalid elsewhere.'))
 old=read(ROOT/'results/binact_1184_20261107/FREEZE1184.json')
 write(R/'FREEZE1188.json',dict(before_Eye_bytes=True,probe=read(R/'PROBE_CONTROLS1188.json'),route=route,gate=pin(R/'OWNER_GATE1188.json'),engine=read(R/'DEV_LADDER1188.json')['strongest_engine'],binary=pin(active_binary()),code=[pin(p) for p in sorted((ROOT/'scripts').glob('mf1188_*'))],readability=read(R/'READABILITY1188.json'),L=look,packet_sha256=SHA,controls=old['controls'],initial_cap=60,retry_cap=300,gated_R_cap=900,legality='Allnine bodies, h and naming hidden, no crib, no language score. Row-major firstdeath with replayed SATprefix witnesses. All13initials then300s retries. A cap remains an interval.',labels='SURVIVAL_EXCESS requires certified20cell gap over every control; NO_EXCESS requires bound ruling itout; otherwiseINDETERMINATE. Partial ranks only for unresolved intervals.',budget='13*(60+300)=4680s if allcap, plus optional900s gateddecode. Stage4 ends190min; cannot promise all retries if earlier conditional gates consume this reserve. Every omission explicitly time-limited.',known='Allnine lengths, openings/copies/masks and83glyph observations are exposed public prior. No heldout ninthbody.'))
 checkpoint('FREEZE1188 prior to Eye bytes and unchanged twelve-control seeds')
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;ip=G/'inputs/eye1188.json';write(ip,dict(ct=ct));controls=[]
 for kind,key in [('iid','iid'),('opening_conditioned','opening_conditioned'),('parent','parent')]:
  for i,seed in enumerate(old['controls'][key]):
   if kind=='parent':p=make_null(ct,seed,f'eye_parent_{i}');cc=read(ROOT/p['path'])['ciphertext']
   else:cc=random_packet(seed,kind=='opening_conditioned');p=G/f'inputs/eye_control_{kind}_{i}.json';write(p,dict(ct=cc));p=pin(p)
   controls.append(dict(kind=kind,case=i,seed=seed,packet=p,ct=cc))
 write(R/'EYE_CONTROL_INPUT_SEAL1188.json',dict(eye=pin(ip),controls=[{k:v for k,v in p.items() if k!='ct'} for p in controls]))
 oldseal=read(ROOT/'results/binact_1184_20261107/EYE_CONTROL_INPUT_SEAL1184.json');matches=[]
 for p in controls:
  prior=next(v for v in oldseal['controls'] if v['kind']==p['kind'] and v['case']==p['case']);assert (p['packet']['sha256'],p['packet']['bytes'])==(prior['packet']['sha256'],prior['packet']['bytes']),(p,prior);matches.append(dict(kind=p['kind'],case=p['case'],seed=p['seed'],sha256=p['packet']['sha256'],bytes=p['packet']['bytes'],identical_to_frozen1184=True))
 write(R/'CONTROL_MATCH1188.json',dict(status='PASS',cases=12,rows=matches,prior_metadata=pin(ROOT/'results/binact_1184_20261107/EYE_CONTROL_INPUT_SEAL1184.json')))
 cap=900 if route=='ONE_GATED_R_DECODE' else 60
 assert admit(1,cap,'eye_initial',12*60,END);r=call(dict(model=host('LP'),ct=ct,lookahead=look,first_death=True),cap,'eye_initial');results=dict(eye=r,controls=[],route=route,eye_fulltext=score_sat(r,'eye_initial',ct));write(R/'EYE1188.json',results)
 for p in controls:
  assert admit(1,60,f'eye_control_{p["kind"]}_{p["case"]}',deadline=END)
  rr=call(dict(model=host('LP'),ct=p['ct'],lookahead=look,first_death=True),60,f'eye_{p["kind"]}_{p["case"]}_initial');results['controls'].append({k:v for k,v in p.items() if k!='ct'}|dict(result=rr));write(R/'EYE1188.json',results)
 tasks=[('eye',None,results['eye'],ct)]+[(p['kind'],p['case'],results['controls'][i]['result'],p['ct']) for i,p in enumerate(controls)]
 for kind,i,r,cc in tasks:
  if r['status']=='SAT' or r.get('first_death_cell') is not None:continue
  if not admit(1,300,f'eye_retry_{kind}_{i}',deadline=END):r['retry']=dict(status='NOT_RUN_TIME_LIMIT',reason='No full300s retry fits Stage4 190min boundary.');continue
  rr=call(dict(model=host('LP'),ct=cc,lookahead=look,first_death=True),300,f'eye_{kind}_{i}_retry');rr=merge(rr,r)
  if kind=='eye':results['eye']=rr;results['eye_fulltext']=score_sat(rr,'eye_retry',ct)
  else:
   k=next(k for k,p in enumerate(controls) if p['kind']==kind and p['case']==i);results['controls'][k]['result']=rr
  write(R/'EYE1188.json',results)
 results.update(compare(results['eye'],results['controls']));write(R/'EYE1188.json',results);clock('stage4_complete',label=results['label'],rank=results['rank']);checkpoint('stage4 Eye legality first-death and twelve unchanged controls')
if __name__=='__main__':main()
