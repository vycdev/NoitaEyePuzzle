from hv1201_harness import *
from hv1201_model import *
def plants():
 clock('stage1_gate_control_pair');assert read(R/'CONTROLS_BASE1201.json')['status']=='PASS'
 jobs=[]
 for i in range(2):
  p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/rg1199/inputs')/f'packet_gate_{i}.json'
  expected=read(ROOT/'results/rgate_1199_20261108/GATE_INPUT_SEAL1199.json')['packets'][i]['packet']['sha256'];assert pin(p)['sha256']==expected
  # Packet ciphertext only; no historical answer/output is opened.
  ct=read(p)['ct'];jobs.append((dict(config=config(),ct=ct),1800,f'ind_gate_{i}'))
 oo=batch(jobs)
 for o,(spec,cap,tag)in zip(oo,jobs):
  assert o['status']in('SAT','CAPPED'),o;check(o,config(),spec['ct'])
 write(R/'INDEPENDENT_PLANTS1201.json',dict(rows=[{k:v for k,v in o.items()if k not in('key','sigma','tau','plaintext')}for o in oo],key_reencrypts=[o['status']=='SAT'for o in oo],scope='Two sealed1199 English gate ciphertext packets only; no1199 plaintext answer or output read. Caps are UNKNOWN, not failed controls.'))
 checkpoint('stage1 reduced checks and independent1199 plant controls')
def freeze():
 clock('FREEZE1201A');assert read(R/'CONTROLS_BASE1201.json')['status']=='PASS';assert (R/'INDEPENDENT_PLANTS1201.json').exists()
 f=dict(model=config(),cap_each=1800,code=[pin(ROOT/'scripts'/s)for s in('hv1201_independent.py','hv1201_model.py','hv1201_harness.py','hv1201_limit.py','hv1201_null.py','hv1201_common.py','hv1201_stage1.py')],packet_source=read(ROOT/'results/rgate_1199_20261108/FREEZE1199.json')['Eye_route']['packet_source'],expected_sha256=SHA,parents=[1201300000+i for i in range(5)],null_builder='Owned copy of1196/1199 structural parent builder with pure definitions and owned native library.',readability_sha256=RULE,unexamined='Independent finite-domain M1-3 Eye legality; agrees iff UNSAT, disagrees iff legal SAT, otherwise CAPPED. Tail original-engine first-death comparison against four parents.',prior='All9 public opening/copy/mask facts and published1199 UNSAT are known. No held-out claim.',Eye_bytes_read=False,synthetic_controls=pin(R/'CONTROLS_BASE1201.json'),plant_controls=pin(R/'INDEPENDENT_PLANTS1201.json'))
 f['tail_rule']='Original pinned1199/cd1186 engine only, body-major prefix legality; begin with49-cell probe and use a common cap at least300seconds. If a probe caps, double the cap only if probe plus one full5packet wave fits before last20minutes. Bisection SAT/UNSAT bounds only; cap leaves interval unchanged, no repeated same predicate at same cap. No exact rank under censoring.'
 f['null_pins']=[pin(p)for p in ['scripts/hv1201_null.py','scripts/rt1065_controls.py','scripts/rt1065_screen.py','scripts/cm1164_inputs.py','scripts/rg1199_null.py',G/'independent.dylib']]
 f['selector_tables']=read(R/'PINS1201.json')['S1199_tables'];f['selector_code']=pin('scripts/hv1201_selector.py');f['readability_code']=pin('scripts/hv1201_readability.py')
 write(R/'FREEZE1201A.json',f);checkpoint('FREEZE1201A independent Eye legality and parent before Eye bytes')
 write(G/'pinned/FREEZE1201A_COMMIT.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),freeze=pin(R/'FREEZE1201A.json')))
def eye():
 clock('stage1_eye');f=read(R/'FREEZE1201A.json');cp=read(G/'pinned/FREEZE1201A_COMMIT.json');
 if (R/'FREEZE1201A_IO1.json').exists():
  am=read(R/'FREEZE1201A_IO1.json');assert am['parent_freeze']==pin(R/'FREEZE1201A.json');f['code']=am['code'];cp=read(G/'pinned/FREEZE1201A_IO_COMMIT.json')
 subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',cp['commit'],'origin/main']).returncode==0
 for p in f['code']+f['null_pins']+f['selector_tables']+[f['selector_code'],f['readability_code']]:assert pin(p['path'])==p
 raw=Path(f['packet_source']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;(G/'inputs/Eye.json').write_bytes(raw);packet=read(G/'inputs/Eye.json');ct=packet.get('ct',packet.get('ciphertext'));assert list(map(len,ct))==L
 write(R/'EYE_ACCESS1201.json',dict(first_read_utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=cp['commit'],packet=pin(G/'inputs/Eye.json'),freeze_pushed_before_access=True))
 ip=G/'inputs/parent0.json';op=G/'outputs/parent0.json';write(ip,dict(parent=ct,seed=1201300000));m=child(['scripts/hv1201_null.py',ip,op],90,'parent0_build');assert m['reason']=='EXIT';q=read(op);assert q['status']=='PASS';write(R/'PARENT_CERT_01201.json',{k:v for k,v in q.items()if k!='ciphertext'})
 oo=batch([(dict(config=config(),ct=data),1800,'ind_eye_'+name)for name,data in [('Eye',ct),('null0',q['ciphertext'])]])
 rows=[]
 for label,o,data in zip(('Eye','null0'),oo,(ct,q['ciphertext'])):
  check(o,config(),data);r={k:v for k,v in o.items()if k not in('key','sigma','tau','plaintext')};r['label']=label
  if o['status']=='SAT':
   from hv1201_selector import select
   from hv1201_readability import score
   q,selection=select(o,config(),data);r['selection']=selection;r['readability']=score(config(),q['plaintext']);r['readable']=r['readability']['accepted_v3'];r['text']={n:''.join(ABC[a]for a in row)for n,row in zip(NAMES,q['plaintext'])}
  rows.append(r)
 verdict='AGREES'if oo[0]['status']=='UNSAT'else'DISAGREES'if oo[0]['status']=='SAT'else'CAPPED'
 write(R/'INDEPENDENT_EYE1201.json',dict(verdict=verdict,rows=rows,full_reencryption_of_every_SAT=True));clock('stage1_complete',verdict=verdict);checkpoint('stage1 independent Eye verdict and equal-cap parent')
if __name__=='__main__':{'plants':plants,'freeze':freeze,'eye':eye}[sys.argv[1]]()
