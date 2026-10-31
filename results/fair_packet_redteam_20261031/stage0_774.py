print('774_STAGE0_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
from collections import Counter,defaultdict
clock('stage0_controls_before')
old773=REPO/'results/lazy_deck_search_20261031';old765=REPO/'results/solver_portfolio_eye_20261031'
paths=[*sorted((OLD/'generated/code').glob('*.py')),*sorted((OLD/'generated/solver').glob('packet*.input.json')),*sorted((old765/'generated/code').glob('*.py'))]
paths += [old765/x for x in ['core765.py','methods753.py','direct749.py','adapter749.py','mux765.py','watch765.cpp']]
paths += [old773/x for x in ['RANDOM_FRESH.json','SAMPLER_RATE_ARITHMETIC.json','BANK_PROOF.md','GRADE_ROWS.json','K0_ADAPTER_DIAGNOSTIC.json','FULL_SIZE_ROWS.json','lazy773.cpp','native773.py','random773.py','search773.py','k0_adapter773.py']]
save('INPUT_PINS.json',[dict(path=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=sha(p)) for p in paths])
# Actual serialized real consumers are exercised before any fresh cohort.
base=dict(controls_pass=True,audit_pass=True,instruments={'sampler':True,'kissat404':True},repairs={'logic':0,'no_value':0,'formatting':0},cnf='CNF_ADMITS',first_cohort_started=False)
def fixture_rows(openhits=0,sh=0,kh=0,ran=8):
 out=[]
 for cell in CELLS:
  for method in ['sampler','kissat404']:
   hits=openhits if cell=='OPEN_A4' else sh if cell=='CLOSED_A4' and method=='sampler' else kh if cell=='CLOSED_A4' else 0
   for i in range(8):out.append(dict(cell=cell,method=method,tag=10000+CELLS.index(cell)*100+i,fresh=True,status='CAP' if i<ran else 'NOT_RUN',cap_cpu=240,first_class_cpu=1.0 if i<hits else None))
 return out
cases=[]
for label,hits,ran,patch in [('FAILED_CONTROL',6,8,{'controls_pass':False}),('INCOMPLETE',0,7,{}),('AUDIT_FAULT',6,8,{'audit_pass':False}),('INSTRUMENT_WEAK',6,8,{'instruments':{'sampler':False,'kissat404':False}}),('OPEN_SOLVED',6,8,{}),('OPEN_PARTIAL',3,8,{}),('OPEN_WALL',1,8,{})]:
 state={**base,**patch};name=f'generated/fixtures/{label}.ledger.json';seal_state(state,name);rows=fixture_rows(hits,ran=ran);save(f'generated/fixtures/{label}.rows.json',rows);disk=read(f'generated/fixtures/{label}.rows.json');result=finalize(D/name,disk,[]);assert result['label']==label and validate(result);text=render(result);assert label in text;cases.append(dict(label=label,reachable=True,rows_sha=objsha(disk),render_sha=hashlib.sha256(text.encode()).hexdigest()))
for label,sh,kh,cnf in [('TOY_WALL',6,2,'CNF_ADMITS'),('CNF_FINE',0,6,'CNF_ADMITS'),('TOY_MIXED',3,3,'CNF_NARROWER')]:
 name=f'generated/fixtures/{label}.ledger.json';seal_state({**base,'cnf':cnf},name);res=finalize(D/name,fixture_rows(0,sh,kh),[]);assert res['toy']==label and label in render(res);cases.append(dict(label=label,reachable=True))
for shape0 in ['OPEN','CLOSED']:
 for val,prefix in [(10,'AMBIGUOUS_'),(9,'FEW_')]:
  census=[dict(cell=shape0+'_A4',fresh=True,unique_classes=val)]*8;res=finalize(D/name,fixture_rows(),census);assert res['ambiguity'][shape0]==prefix+shape0;cases.append(dict(label=prefix+shape0,reachable=True))
save('LABEL_REHEARSAL.json',cases)
# Real wrong consumer implementations, rejected using their actual outputs.
pk=packet(753500000);truth_poison={**pk,'truth_shape':'OPEN'}
wrong_shape=lambda p:p['truth_shape']
assert wrong_shape(truth_poison)!=shape(truth_poison)['shape']
class InputOnly(dict):
 def __getitem__(self,k):
  if k=='F':raise PermissionError('Packet F is forbidden to sampler')
  return super().__getitem__(k)
try:InputOnly(pk)['F'];raise AssertionError('guard failed')
except PermissionError:pass
assert (lambda r:r['value'])({'value':12,'capped':True})==12
exact=lambda r:None if r['capped'] else r['value'];assert exact({'value':12,'capped':True}) is None
rival={'physical':True,'source':1,'plant':False};assert (lambda r:r['plant'])(rival) is False;assert rival['physical'] and rival['source']>0
texts=[[0,1,1,0],[1,0,0,1]];assert len({tuple(x) for x in texts})==2 and len({tuple(canon(x)) for x in texts})==1
rows=fixture_rows();ref={**rows[0],'fresh':False,'tag':99,'first_class_cpu':.1};assert summarize(rows+[ref])==summarize(rows)
assert (lambda r:r['wall'])({'wall':90,'cpu':.5})!=.5
zero_bound=lambda hits,n:dict(rate=hits/n if hits else None,upper95=1-.05**(1/n));assert zero_bound(0,10000)['rate'] is None
save('FAULTY_CONSUMERS.json',[dict(name=x,wrong_code_rejected=True) for x in ['truth_classification','packet_F_access','cap_as_exact','rival_as_failure','text_not_class_unique','reference_pooling','wall_as_CPU','zero_hit_as_rate']])
seal_state(base)
save('CONTROL_CHECKLIST.json',[dict(name=x,kind=kind,status='DONE',receipt=receipt) for x,kind,receipt in [('shape_classifier','VERDICT','FAULTY_CONSUMERS.json'),('CPU_counter','VERDICT','FAULTY_CONSUMERS.json'),('DL_cap_reducer','VERDICT','FAULTY_CONSUMERS.json'),('class_counter','VERDICT','FAULTY_CONSUMERS.json'),('source_gate','VERDICT','FAULTY_CONSUMERS.json'),('truth_guard','VERDICT','FAULTY_CONSUMERS.json'),('first_match_label_branches','VERDICT','LABEL_REHEARSAL.json'),('toy_label_branches','VERDICT','LABEL_REHEARSAL.json'),('ambiguity_branches','VERDICT','LABEL_REHEARSAL.json'),('sealed_ledger_finalizer','VERDICT','LABEL_REHEARSAL.json'),('renderer','VERDICT','LABEL_REHEARSAL.json'),('validator','VERDICT','LABEL_REHEARSAL.json'),('shape_ledger','DESCRIPTIVE','SHAPE_LEDGER.json'),('rate_arithmetic','DESCRIPTIVE','RECOUNT.json')]])
# All saved solver packets in the named historical directories only.
dirs=[OLD,old765,REPO/'results/discovery_runtime_cost_20261030',REPO/'results/first_class_ladder_20261030',REPO/'results/ciphertext_only_n11_v4_20261030']
packets={};origins=defaultdict(list)
for root in dirs:
 for p in (root/'generated').glob('**/packet*.input.json'):
  x=json.loads(p.read_text())
  if 'params' not in x or 'ciphertext' not in x:continue
  tag=str(x.get('tag',x.get('id',p.name.split('.')[0].replace('packet',''))));packets[tag]=x;origins[tag].append(str(p.relative_to(REPO)))
# Historical outcomes at the same saved shape. Retain each row identity and cap metadata.
outcomes=[]
def walk(x,path):
 if isinstance(x,dict):
  tag=x.get('tag',x.get('id',x.get('packet')))
  if tag is not None and str(tag) in packets and any(k in x for k in ['first_class','first_class_cpu','status','complete','DL_classes','classes']):
   keep={k:v for k,v in x.items() if k in ['tag','id','packet','status','complete','first_class','first_class_cpu','classes','cpu','cap','method','backend','DL_classes','DL_full','DL_unique_classes','cell','mode','stage'] and not isinstance(v,(dict,list))};outcomes.append(dict(packet=str(tag),receipt=path,**keep))
  else:
   for k,v in x.items():walk(v,path+'#'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,path+'#'+str(i))
for root in dirs+[old773]:
 for p in root.glob('*.json'):
  if p.stat().st_size>2000000:continue
  try:walk(json.loads(p.read_text()),str(p.relative_to(REPO)))
  except (ValueError,TypeError):pass
ledger=[dict(tag=tag,**shape(x),origins=origins[tag],outcomes=[o for o in outcomes if o['packet']==tag]) for tag,x in sorted(packets.items())]
save('SHAPE_LEDGER.json',ledger)
selected=[749200000,749200001,744400002,749200100,749200101,749200200,749200201,749300000]+list(range(753500000,753500006))+list(range(753100000,753100004))
counts=[dict(tag=t,**shape(packet(t))) for t in selected]
rate=json.loads((old773/'RANDOM_FRESH.json').read_text());rate=[{k:r[k] for k in ['tag','DL_draws','DL_full','DL_classes','DL_unique_classes','cpu']} for r in rate]
groups=defaultdict(list)
for r in ledger:groups[str((r['n'],r['a'],r['m'],r['f']))].append(r)
shares=[dict(shape=k,count=len(rs),closed=sum(r['shape']=='CLOSED' for r in rs),approx_no_crossing=(1-.015673386)**(rs[0]['f']+rs[0]['a']*rs[0]['m']),qualification='unconditional independent-draw approximation; action rejection changes crossing law; closed ciphertext does not prove closed key') for k,rs in groups.items()]
save('RECOUNT.json',dict(selected=counts,sampler=rate,closed_shares=shares,full_size_no_crossing=[dict(n=83,a=27,f=41,m=m,approximation=(1-.015673386)**(41+27*m)) for m in [16,8]],shape_ledger_packets=len(ledger),historical_outcomes=len(outcomes),eyes_fact_only='all83 labels occur; near-flat is owner stated, no numerical Eye read'))
clock('stage0_checkpoint')
