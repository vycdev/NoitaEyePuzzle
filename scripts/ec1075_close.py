"""Literal independent recount, small receipts, and owned-path final report."""
from ec1075_campaign import *
def recount():
 clock('independent_recount_start');calls=[json.loads(s)for s in (G/'CALLS1075.jsonl').read_text().splitlines()];rows=[];pairs=chars=faultpairs=0;eye_parents=[];caps=[]
 for call in calls:
  out=ROOT/call['output']['path'];assert sha(out)==call['output']['sha256'];obj=read(out);assert obj['nominal_keys_covered']==call['hi']-call['lo'];assert len(obj['witnesses'])==obj['legal_keys'];assert len({w['key']for w in obj['witnesses']})==obj['legal_keys']
  if '_eye_parent'in call['label']:eye_parents.append(call['machine'])
  if '_eye_'not in call['label']or obj['witnesses']:
   inp=ROOT/call['input']['path'];assert sha(inp)==call['input']['sha256'];it=iter(map(int,inp.read_text().split()));cipher=[[next(it)for _ in range(next(it))]for _ in range(next(it))]
   if call['fault']==3:cipher=[r[:-1]for r in cipher]
   for w in obj['witnesses']:
    assert call['lo']<=w['key']<call['hi'];assert physical(call['machine'],w['key'],w['text'],fault=call['fault']if call['fault']in [1,2]else 0)==cipher
    if call['enforce_admissibility']and call['machine']in NA:assert namespaces()[0]['no_double_key'](call['machine'],tuple_key(w['key']))
    pairs+=1;chars+=sum(map(len,w['text']));faultpairs+=call['fault']!=0
  rows.append(dict(machine=call['machine'],label=call['label'],domain=[call['lo'],call['hi']],nominal_covered=obj['nominal_keys_covered'],witnesses=obj['legal_keys'],seconds=call['seconds'],output=call['output']))
 assert len(eye_parents)==len(set(eye_parents)),'No repeat Eye census'
 eye_attempts=[p.name.split('_EYE_ACCESS')[0]for p in R.glob('*_EYE_ACCESS1075.json')if read(p).get('runs')==1]
 assert set(eye_parents)<=set(eye_attempts)
 cohorts=[]
 for sf in sorted(R.glob('*_OUTPUT_SEAL1075.json')):
  seal=read(sf);m=seal['machine'];stage=seal['cohort'];inp=read(R/f'{m}_{stage.upper()}_INPUT_SEAL1075.json');result=read(R/f'{m}_{stage.upper()}1075.json');assert len(inp['cases'])==4 and len(seal['calls'])==8
  for cr in seal['calls']:
   op=cr['call']['output'];assert sha(ROOT/op['path'])==op['sha256']
   for what in ['selection']:
    p=cr[what];assert sha(ROOT/p['path'])==p['sha256']
   if cr['call'].get('status')=='UNKNOWN_TIME_CAP':caps.append(dict(machine=m,stage=stage,kind=cr['kind'],i=cr['i'],call=cr['call'],requested_domain=[0,DOMAINS[m]],input=pin(G/'inputs'/f"{cr['call']['label']}.txt"),coverage_credit=0))
  for case,grade in zip(inp['cases'],result['rows']):
   ans=read(ROOT/case['answer']['path']);assert sha(ROOT/case['answer']['path'])==case['answer']['sha256'];ct=read(ROOT/case['plant']['path'])['ciphertext'];cr=next(c for c in seal['calls']if c['kind']=='plant'and c['i']==case['i']);obj=read(ROOT/cr['call']['output']['path']);w=read(ROOT/cr['selection']['path'])['selected'];c=certify(m,obj,w,ans,ct);assert all(c[k]==grade[k]for k in c),f'{m}{stage}grade mismatch'
   if m in STAGE2 and w:assert selected(m,obj)==w
  cohorts.append(dict(machine=m,cohort=stage,successes=result['successes'],passed=result['passed'],plant_correct=[r['correct']for r in result['rows']],legal_witnesses=[r['legal_keys']for r in result['rows']],null_emissions=result['null_emitting_or_unknown_cases'],input_seal=pin(R/f'{m}_{stage.upper()}_INPUT_SEAL1075.json'),output_seal=pin(sf)))
 result=dict(calls=len(calls),nominal_keys_covered=sum(c['nominal_covered']for c in rows),emitted_pairs=pairs,characters=chars,fault_pairs=faultpairs,unique_eye_parents=eye_parents,all_eye_attempts_including_caps=eye_attempts,caps=caps,cohorts=cohorts,all_witnesses_independently_reencrypt=True,all_seals_and_grades_verified=True,eye_zero_witness_inputs_not_reopened=True,rows=rows)
 write(R/'RECOUNT1075.json',result);clock('independent_recount_complete',calls=len(calls),pairs=pairs,characters=chars);return result

def finish():
 clock('closeout_start');recounted=recount();status=read(R/'STATUS1075.json')['machines'];used=[]
 for p in sorted(R.glob('*_SOURCE_FREEZE1075.json')):
  for b in read(p)['books']:used.append(dict(machine=p.name.split('_PILOT_')[0].split('_GATE_')[0],cohort='pilot'if'_PILOT_'in p.name else'gate',**b))
 write(R/'SOURCE_USAGE1075.json',dict(used_ids=sorted({b['book']for b in used}),books=used,training_only_ids=[11,84],reservation=pin(R/'RESERVATIONS1075.json')))
 requests=[s for s in status if s['verdict']=='REQUEST_DRAFT_READY']
 if requests:write(R/'REQUEST_DRAFT_1075_READY.json',dict(status='UNSUBMITTED',machines=requests,freeze=pin(R/'FREEZE1075.json'),workers=1,reason='Nominal synthetic pricing was incomplete or reached its frozen price threshold; see exact cap/lower bound per machine. No Eye run authorized.'))
 eye_pins={}
 for s in (G/'CALLS1075.jsonl').read_text().splitlines():
  c=json.loads(s)
  if '_eye_'in c['label']:
   for k in ['input','output']:eye_pins[c[k]['path']]=c[k]
 generated=[eye_pins.get(str(p.relative_to(ROOT)))or pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.suffix not in ['.log']]
 write(R/'GENERATED_MANIFEST1075.json',dict(files=generated,file_count=len(generated),bytes=sum(p['bytes']for p in generated),logs_excluded_as_mutable=True,eye_pins_reused_without_reopen=True,reproduction='Python3.12,numpy,clang++C++17. Use new owned namespace/start; never replay consumed Eye stages. ec1075_stage0.py; ec1075_qualify.py; ec1075_pin_card.py; ec1075_campaign.py1,2,3; ec1075_condition.py on the unchanged W13C5 failure; ec1075_delivery.py; ec1075_close.py. Public URLs and seeds retained in sources/inputseals; no package installs.',compiler='clang++ -O3 -std=c++17 scripts/ec1075_engine.cpp -o generated/ec1075/ec1075_engine; equivalent draw command',workers=1))
 from ec1075_report import render
 render()
 for p in (ROOT/'scripts').glob('ec1075*.py'):ast.parse(p.read_text())
 subprocess.run(['clang++','-std=c++17','-fsyntax-only',str(ROOT/'scripts/ec1075_engine.cpp')],check=True)
 clock('closeout_ready',eye_censuses=len(recounted['unique_eye_parents']),request_draft=bool(requests));checkpoint('independent recount, generated manifest, final report and pending Tier1rows')
 print(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
if __name__=='__main__':finish()
