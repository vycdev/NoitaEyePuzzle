"""Frozen Eye legality comparison and mandatory supplied-action scaling."""
from pp1191_common import *
from pp1191_controls import tiny,brute,spec_for,grade
from pp1191_stage2 import admit
from pp1191_stage3 import null_grade
from mf1188_bounds import merge

def fd_bounds(r):
 if r['status']=='SAT':return [1028,None]
 v=r.get('first_death_cell');return [v,v] if v is not None else r.get('first_death_bracket',[1,None])
def compare(eye,controls):
 e=fd_bounds(eye);cc=[fd_bounds(r['result']) for r in controls]
 rank=dict(less=sum(c[1] is not None and c[1]<e[0] for c in cc),equal=sum(c[0]==c[1]==e[0]==e[1] for c in cc),greater=sum(e[1] is not None and c[0]>e[1] for c in cc),total=12);rank['unresolved']=12-rank['less']-rank['equal']-rank['greater']
 label='SURVIVAL_EXCESS' if all(c[1] is not None for c in cc) and e[0]>=max(c[1] for c in cc)+20 else 'NO_EXCESS' if e[1] is not None and any(e[1]<c[0]+20 for c in cc) else 'INDETERMINATE'
 return dict(rank=rank,label=label,eye_first_death_interval=e,control_intervals=cc,point_rank=rank['unresolved']==0)

def score_sat(r,tag,ct):
 if r['status']!='SAT':return None
 o=read(ROOT/r['output']['path']);assert replay(host('LP'),o['plaintext'],o['sigma'],o['h'])==ct
 op=G/f'outputs/readability_{tag}.json';assert child('scripts/pp1191_readability.py',[ROOT/r['output']['path'],op],60,'readability_'+tag)['reason']=='EXIT';sc=read(op);texts=[''.join(ABC[a] for a in row) for row in o['plaintext']]
 alert=None
 if sc['accepted_v3']:
  alert=dict(exact_text=texts,rule='Binary LP P13 rank0 u1 power5 offsets0, reusable h steps1+h, shared83glyph naming; public cell49 overwrite to(49-ALIGN[b])mod13 and body charts.',sigma=o['sigma'],h=o['h'],readability=sc,commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),exact_reencryption=True,gate=read(R/'OWNER_GATE1191.json')['status']);write(R/'ALERT1191.json',alert);print('ALERT_READABLE_EYE',json.dumps(alert),flush=True)
 return dict(A27v3_report_only=sc,readable=sc['accepted_v3'],fulltext=texts,exact_reencryption=True,alert=alert)

def make_null(parent,seed,tag):
 ip=G/f'inputs/nullbuild_{tag}.json';op=G/f'outputs/nullbuild_{tag}.json';write(ip,dict(parent=parent,seed=seed));assert child('scripts/pp1191_null.py',[ip,op],90,'null_'+tag)['reason']=='EXIT';assert read(op)['status']=='PASS';return pin(op)

def do_scaling(engine):
 clock('stage4_scaling_start');rows=[];pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets']
 assert admit(4,600,'H2_plus_ternary_R2_block',60,195)
 for p in pp:
  a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,'H',engine),600,f'H_{p["case"]}');r['grade']=grade(r,a);rows.append(dict(case=p['case'],rung='H',engine=engine,result=r));write(R/'SCALING1191.json',dict(rows=rows))
 # Wider step support must pass new complete tiny controls before use.
 tr=[]
 for i in range(4):
  m=tiny(1191000800+i,3);rng=random.Random(1191000800+i);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(3) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h);expected=brute(m,ct)
  r=call(dict(model=m,ct=ct,enumerate=True,engine='A'),30,f'ternary_control_{i}');assert set(read(ROOT/r['output']['path'])['keysets'])==expected;tr.append(dict(case=i,keys=len(expected),result=r))
 tp=read(ROOT/'results/lpfront_1188_20261108/TERNARY_INPUT_SEAL1188.json')['packets'];a=read(ROOT/tp[0]['answer']['path']);full=call(spec_for(a,'R','A')|dict(sigma=a['sigma'],h=a['h']),60,'ternary_fullkey');assert full['status']=='SAT' and read(ROOT/full['output']['path'])['plaintext']==a['plaintext'];write(R/'TERNARY_CONTROLS1191.json',dict(status='PASS',rows=tr,supplied_key_correct=1027,fullkey=full))
 for i,p in enumerate(tp):
  a=read(ROOT/p['answer']['path']);r=call(spec_for(a,'R','A'),600,f'ternary_R_{i}');r['grade']=grade(r,a);rows.append(dict(case=i,rung='TERNARY_R',engine='A',result=r,LPFRONT1188=next(v for v in read(ROOT/'results/lpfront_1188_20261108/TERNARY_LADDER1188.json')['rows'] if v['case']==i and v['rung']=='R')['result']));write(R/'SCALING1191.json',dict(rows=rows))
 return rows

def main():
 clock('stage4_start');dev=read(R/'DEVELOPMENT1191.json');gate=read(R/'OWNER_GATE1191.json');engine=dev['strongest_engine'];route='ONE_GATED_R_DECODE' if gate['status']=='PASS' and gate['rung']=='R' else 'CRIB_MENU_DRAFT_PLUS_LEGALITY' if gate['status']=='PASS' else 'UNGATED_LEGALITY_ONLY'
 if not (R/'READABILITY1191.json').exists():
  op=G/'outputs/readability_prepare.json';assert child('scripts/pp1191_readability.py',['prepare',op],90,'readability_prepare')['reason']=='EXIT';write(R/'READABILITY1191.json',read(op))
 op=G/'outputs/prefilter_control.json';assert child('scripts/pp1191_prefilter.py',[op],30,'prefilter_control')['reason']=='EXIT';write(R/'PREFILTER1191.json',read(op))
 old=read(ROOT/'results/binact_1184_20261107/FREEZE1184.json');ordered=[dict(kind=kind,case=i,seed=seed) for kind in ('iid','opening_conditioned','parent') for i,seed in enumerate(old['controls'][kind])]
 freeze=dict(before_Eye_bytes=True,route=route,engine=engine,binary=pin(active_binary()),null_detector=pin(G/'independent.dylib'),code=[pin(p) for p in sorted((ROOT/'scripts').glob('pp1191_*'))]+[pin(p) for p in ['scripts/m101_1175_source.py','scripts/sd1151_common.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/rt1065_screen.py','scripts/rt1065_controls.py','scripts/cm1164_inputs.py','scripts/rt1065_native.cpp','scripts/m101_1175_limit.py','scripts/mf1188_bounds.py']],gate=pin(R/'OWNER_GATE1191.json'),packet_sha256_metadata_only=SHA,controls=ordered,first_control_cap=300,if_resolved='Eye then remaining frozen controls at300s in order while full caps fit.',if_unresolved='Eye and first frozen control of each kind (indices0,4,8) at600s; intersect first control300s certificate with its600s retry. Remaining9 controls stay unattempted by the prescribed branch.',gated_R_cap=900,scaling='H on both unchanged binary dev plants600s each; ternary R on both unchanged1188 ternary plants600s each, after complete tiny/fullkey controls.',readability=read(R/'READABILITY1191.json'),prefilter=pin(R/'PREFILTER1191.json'),label_rule='SURVIVAL_EXCESS needs certified20cell gap above every resolved control and all12 bounded; NO_EXCESS only a bound ruling it out; otherwiseINDETERMINATE. Caps stay intervals, no rank imputation.',reserved_scaling_seconds=2580,public_prior='Allnine bodies and known opening/copy geometry are exposed; no ninthbody holdout. No guessed crib is run.')
 write(R/'FREEZE1191.json',freeze);checkpoint('FREEZE1191 before Eye bytes exact comparison order and scaling caps')
 firstct=random_packet(ordered[0]['seed'],False);assert admit(1,300,'first_frozen_control',3180,195)
 first=call(dict(model=host('LP'),ct=firstct,engine=engine,first_death=True),300,'first_control300');write(R/'FIRST_CONTROL1191.json',dict(control=ordered[0],result=first));resolved=first.get('first_death_cell') is not None or first['status']=='SAT'
 raw=(ROOT/'generated/m101_1175/inputs/eye_once.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L;ip=G/'inputs/eye1191.json';write(ip,dict(ct=ct));controls=[]
 for p in ordered:
  if p['kind']=='parent':q=make_null(ct,p['seed'],f'eye_parent_{p["case"]}');cc=read(ROOT/q['path'])['ciphertext']
  else:cc=random_packet(p['seed'],p['kind']=='opening_conditioned')
  path=G/f'inputs/eye_control_{p["kind"]}_{p["case"]}.json'
  if p['kind']=='parent':write(path,read(ROOT/q['path']))
  else:write(path,dict(ct=cc))
  packet=pin(path);controls.append(p|dict(ct=cc,packet=packet,result=dict(status='NOT_RUN_FROZEN_BRANCH',reason='Initial control unresolved: prescribed branch runs only one control per frozen kind at600s.')))
 oldseal=read(ROOT/'results/binact_1184_20261107/EYE_CONTROL_INPUT_SEAL1184.json')
 for p in controls:
  prior=next(v for v in oldseal['controls'] if v['kind']==p['kind'] and v['case']==p['case']);assert (p['packet']['sha256'],p['packet']['bytes'])==(prior['packet']['sha256'],prior['packet']['bytes'])
 write(R/'EYE_CONTROL_INPUT_SEAL1191.json',dict(eye=pin(ip),controls=[{k:v for k,v in p.items() if k not in ('ct','result')} for p in controls],all12_identical_to1184=True))
 gated=None
 if route=='ONE_GATED_R_DECODE':
  assert admit(1,900,'gated_Eye_R',3180,195);gated=call(dict(model=host('LP'),ct=ct,engine=engine),900,'gated_Eye_R');gated['readability']=score_sat(gated,'gated_Eye_R',ct)
 if route=='CRIB_MENU_DRAFT_PLUS_LEGALITY':
  write(R/'CRIB_MENU_REQUEST_DRAFT1191.json',dict(status='Written draft only, no guessed crib or sent request.',rung='C12',draft='Freeze a finite provenance-backed menu of nine normalized 12letter openings. Before any future guessed-crib Eye run, require public_reset_prefilter pass at every explicitly supplied cell0/49; only cell0 is present in a12letter opening. Those cells have text-blind phase; all others depend on hidden h/text. Then validate the frozen menu with fresh planted and matched-null packets.',prefilter=pin(ROOT/'scripts/pp1191_prefilter.py'),controls=pin(R/'PREFILTER1191.json')))
 cap=300 if resolved else 600;assert admit(1,cap,'Eye_first_death',2580,195)
 eye=call(dict(model=host('LP'),ct=ct,engine=engine,first_death=True),cap,'Eye_first_death');result=dict(eye=eye,controls=[],route=route,first_control_resolved=resolved,gated_decode=gated,eye_readability=score_sat(eye,'Eye_first_death',ct));controls[0]['result']=first
 indices=range(1,12) if resolved else [0,4,8]
 for i in indices:
  p=controls[i]
  if not admit(1,cap,f'control_{i}_first_death',2580,195):
   p['result']=dict(status='NOT_RUN_TIME_LIMIT',reason='No complete frozen control cap fits before195min while reserving mandatory H and ternary scaling.');continue
  r=call(dict(model=host('LP'),ct=p['ct'],engine=engine,first_death=True),cap,f'control_{i}_first_death');p['result']=merge(r,first) if i==0 else r
  result['controls']=[{k:v for k,v in p.items() if k!='ct'} for p in controls];write(R/'EYE1191.json',result|compare(eye,result['controls']))
 result['controls']=[{k:v for k,v in p.items() if k!='ct'} for p in controls];result.update(compare(eye,result['controls']));write(R/'EYE1191.json',result)
 do_scaling(engine);clock('stage4_complete',label=result['label'],rank=result['rank']);checkpoint('stage4 frozen Eye legality first-death controls and H ternary scaling')
if __name__=='__main__':main()
