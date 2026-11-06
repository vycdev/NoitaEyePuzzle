"""Frozen synthetic pilots, output sealing, grading and gate eligibility."""
from fd1145_sources import *
FAMILIES=['DIGIT_TRANS_NAMED','DIGIT_ADD','OTP83']

def null_prepare():
 import shutil
 shutil.copyfile(G/'metrics.dylib',G/'independent.dylib')
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
 defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())

def null(ct,seed):return make_null(None,ct,seed,truth=None)

def freeze():
 clock('stage3_freeze_before')
 write(R/'POWER_PROTOCOL1145.json',dict(status='FROZEN_BEFORE_PLANTS',families=FAMILIES,ranking=[dict(family='DIGIT_TRANS_NAMED',cheapness=1,subjective_plausibility=.2,product=.2,reason='Exact count/sort theorem, no search, covers all83!names and all(3N)!digit orders; the most discriminating survivor.'),dict(family='DIGIT_ADD',cheapness=1,subjective_plausibility=.05,product=.05,reason='Direct digit equations address the83of125range loophole; independent tape makes recovery implausible.'),dict(family='OTP83',cheapness=1,subjective_plausibility=.01,product=.01,reason='Negative identifiability control for a fully supported non-deck family; no expected decipherment.')],countgate=pin(R/'COUNTGATE1145.json'),countgate_status='All3fail. Pilot is diagnostic to establish the WALL; never a route around COUNT. Only the task explicit otherwise-exact-legality permission can be used in Stage5.',models=dict(DIGIT_TRANS_NAMED='fd1145_models.py: named_encrypt/named_solve; arbitrary global digit permutation then arbitrary83glyphbijection, identity extension83..124.',DIGIT_ADD='Independent mod5pad at all3*1027digit positions, retrigram, range83observed.',OTP83='Independent F83pad at all1027positions. Every key field used; body offsets index disjoint master-key slices.'),framing=dict(lengths=L,opening_tree=pin(R/'OPENINGTREE1145.json'),c0='Dropped and never used'),seeds=dict(plants=list(range(1145100000,1145100004)),nulls=list(range(1145150000,1145150004)),gates=list(range(1145400000,1145400004)),gate_nulls=list(range(1145450000,1145450004))),books=read(R/'SOURCES1145.json')['books'],source='One public prose book per case, first50000normalizedcharacters, same pinned1141verbatim-window constructor adapted to identity emissions; all36forks,49mask and18sourcecopies, no adjacent repeated source glyphs. Key/source construction is explicitly conditioned on this geometry, not claimed uniform over keys or natural continuous prose.',plant_factory=dict(DIGIT_TRANS_NAMED='Single source draw, protected opening digits, one shuffle, exact zero-leading/no-double repairs as transposition_plant; uniform random83bijection seed+3000. This source law is not promised to pass83/flat1054facts; all failures retained.',pads='Ciphertext-only synthetic target(seed+2000,False), optimized to the published invariant envelope; derive the unique pad for the one chosen prose source. This is conditioning on ciphertext facts; it is not a uniform independent pad/source prior. OTP83andDIGIT_ADDshare each target, so are not independent source cohorts.'),nulls='Pinned1084strict block null: identical histograms,36forks,49mask, no doubles, detected spans/borders fixed, >=30changedcells and changed global equality. At Hstar1027every null differs within the horizon. truth=None explicitly: these broad families may admit the planted plaintext under another key; null rejection power is precisely what is being tested.',solver='Separate process receives ciphertext and model only; no books, answers, scoring or source constraints. Exact closed-form legality,10second hard percall cap. Selected output is a legality witness, no language search.',selection='Zero source ranks for pads; frequency-sorted83naming plus stable residual digit pairing for transposition. Fixed tie breaks, no recovery conditioning or tuning.',pilot_rule='FULL_POWEREDiff>=3/4plants at>=98%correct and legal ciphertext-equivalent residuals, exact if plaintext unique, all selected keys reencrypteverymessage, and all4strictnullsEMPTY. EXCLUSION_POWEREDiffall4plantsSAT and all4nullsEMPTY atHstar. OtherwiseWALL. Any capWALL/UNKNOWN.',owner_gate='Only FULL_POWEREDandCOUNT-admittedfamilies may draw fresh4gatebooks and run1145400000-3/1145450000-3 under unchanged98%plusprovenequivalence rule. No outcome-based family refill.',Hstar=1027,Eye_reads=0,runtime=[pin(ROOT/'scripts'/x) for x in ['fd1145_common.py','fd1145_models.py','fd1145_solve.py','fd1145_sources.py','fd1145_campaign.py','fd1145_count.py']]))
 checkpoint('stage3 freeze three non-deck diagnostic pilots and exact solver rules')

def generate():
 clock('stage3_inputs_before');frozen(R/'POWER_PROTOCOL1145.json');prepare_metrics();null_prepare();books=read(R/'SOURCES1145.json')['books'];records=[]
 for i in range(4):
  seed=1145100000+i;pt,prov=prose(seed,books[i]);assert pt is not None,prov
  tc,tkey,tprov=transposition_plant(pt,seed);S=list(range(83));random.Random(seed+3000).shuffle(S);tct=[[S[g] for g in row] for row in tc];tkey=dict(sigma=S,permutation=tkey)
  pct,pprov=target(seed+2000,False);assert all(checks(metrics(pct)).values()),checks(metrics(pct))
  for model in FAMILIES:
   ct=tct if model=='DIGIT_TRANS_NAMED' else pct;key=tkey if model=='DIGIT_TRANS_NAMED' else key_for(model,pt,ct)
   assert dispatch_encrypt(model,key,pt)==ct and dispatch_literal(model,key,pt)==ct
   ip=G/f'inputs/power_{model}_{i}.json';ap=G/f'answers/power_{model}_{i}.json';write(ip,dict(ciphertext=ct));write(ap,dict(seed=seed,book=books[i]['book'],plaintext=pt,key=key,source=prov,ciphertext_factory=tprov if model=='DIGIT_TRANS_NAMED' else pprov))
   child,cert=null(ct,1145150000+i);assert any(a!=b for a,b in zip(flatten(ct),flatten(child)))
   np_=G/f'inputs/null_{model}_{i}.json';cp=G/f'outputs/null_certificate_{model}_{i}.json';write(np_,dict(ciphertext=child));write(cp,cert)
   records.append(dict(model=model,case=i,seed=seed,input=pin(ip),answer=pin(ap),null_seed=1145150000+i,null_input=pin(np_),null_certificate=pin(cp),plant_metrics=metrics(ct),null_changes_inside_Hstar=cert['changes']))
 write(R/'POWER_INPUT_SEAL1145.json',dict(status='SEALED_BEFORE_SOLVING',records=records,protocol=pin(R/'POWER_PROTOCOL1145.json'),source_law_failures_retained=True,procedural_blinding='One executor; distinct solver process has ciphertext/model-only arguments. Files are not OS-secret from executor; no independent-human blindness claim.'))
 clock('stage3_inputs_complete',plants=12,nulls=12);checkpoint('stage3 seal12synthetic plants and12strict nulls before solving')

def call(model,ip,op):
 start=time.monotonic()
 try:
  subprocess.run([sys.executable,str(ROOT/'scripts/fd1145_solve.py'),model,str(ip),str(op)],check=True,timeout=10)
  status=read(op)['status']
 except subprocess.TimeoutExpired:
  write(op,dict(status='UNKNOWN',reason='Frozen10secondcap'));status='UNKNOWN'
 return dict(model=model,input=pin(ip),output=pin(op),status=status,seconds=time.monotonic()-start)

def solve_all():
 clock('stage3_solving_before');frozen(R/'POWER_INPUT_SEAL1145.json');calls=[]
 for r in read(R/'POWER_INPUT_SEAL1145.json')['records']:
  for kind,k in [('plant','input'),('null','null_input')]:
   op=G/f'outputs/power_{r["model"]}_{r["case"]}_{kind}.json';c=call(r['model'],ROOT/r[k]['path'],op);calls.append(dict(**c,case=r['case'],kind=kind))
 write(R/'POWER_OUTPUT_SEAL1145.json',dict(status='SEALED_BEFORE_GRADING',calls=calls,all_outputs_before_answer_grading=True));clock('stage3_outputs_complete',calls=len(calls));checkpoint('stage3 seal all24unknown-key outputs before answer grading')

def grade():
 clock('stage3_grading_before');frozen(R/'POWER_OUTPUT_SEAL1145.json');records=read(R/'POWER_INPUT_SEAL1145.json')['records'];calls=read(R/'POWER_OUTPUT_SEAL1145.json')['calls'];rows=[]
 for model in FAMILIES:
  cases=[]
  for r in records:
   if r['model']!=model:continue
   a=read(ROOT/r['answer']['path']);ct=read(ROOT/r['input']['path'])['ciphertext'];selected=next(c for c in calls if c['model']==model and c['case']==r['case'] and c['kind']=='plant');o=read(ROOT/selected['output']['path']);correct=None;equiv=False
   if o['status']=='SAT':
    assert dispatch_literal(model,a['key'],a['plaintext'])==ct and dispatch_literal(model,o['key'],o['plaintext'])==ct
    correct=sum(x==y for x,y in zip(flatten(a['plaintext']),flatten(o['plaintext'])));equiv=True
   null_call=next(c for c in calls if c['model']==model and c['case']==r['case'] and c['kind']=='null');no=read(ROOT/null_call['output']['path'])
   if no['status']=='SAT':assert dispatch_literal(model,no['key'],no['plaintext'])==read(ROOT/r['null_input']['path'])['ciphertext']
   cases.append(dict(case=r['case'],plant_status=o['status'],correct_characters=correct,total=1027,passes_accuracy=correct is not None and correct>=1007,all_residuals_literal_equivalent=equiv,unique_plaintext=False,null_status=no['status'],source_fact_checks=checks(r['plant_metrics'])))
  accuracy=sum(r['passes_accuracy'] for r in cases);empty=sum(r['null_status']=='UNSAT' for r in cases);full=accuracy>=3 and empty==4;excl=all(r['plant_status']=='SAT' for r in cases) and empty==4
  verdict='FULL_POWERED' if full else 'EXCLUSION_POWERED' if excl else 'WALL'
  rows.append(dict(model=model,parent_class='DIGIT_TRANS' if model=='DIGIT_TRANS_NAMED' else model,cases=cases,accuracy_passes=accuracy,nulls_EMPTY=empty,nulls_SAT=sum(c['null_status']=='SAT' for c in cases),verdict=verdict,Hstar=1027,exclusion_powered=excl,reason='Exact unknown-key legality succeeds, but selection does not recover the source and every matched null remains legal. Histogram preservation forces transposition null legality to equal its parent; independent pads admit every A27source for every ciphertext. This is a proved identifiability/null-power wall, not a solver cap. COUNT also fails.'))
 assert all(r['verdict']=='WALL' for r in rows)
 write(R/'POWER1145.json',dict(status='COMPLETE',rows=rows,returned_plant_keys=12,returned_null_keys=12,all_returned_keys_literal_reencrypt=True,gate_eligible=[],scope='Fresh diagnostic recovery failure; no class exclusion from failure, no readable-decoding authorization, no change to98%plusproven-equivalence. Source fact failures remain explicit and uncredited.'))
 clock('stage3_complete',families=3,WALL=3);checkpoint('stage3 graded diagnostic pilots all three WALL and no gate eligibility')

def gates():
 clock('stage4_before');p=read(R/'POWER1145.json');assert not p['gate_eligible']
 write(R/'OWNER_GATE1145.json',dict(status='NOT_AUTHORIZED_NO_FULL_POWERED_FAMILY',families=[dict(model=r['model'],pilot=r['verdict'],gate='NOT_RUN',reason='Fails frozen pilot/null requirement and COUNTGATE.') for r in p['rows']],plants_generated=0,nulls_generated=0,reserved_seeds=dict(plants=list(range(1145400000,1145400004)),nulls=list(range(1145450000,1145450004))),owner_rule_sha256=read(R/'PINS1145.json')['owner_rule_sha256'],Eye_decodes_authorized=0,remaining_route='Only exact legality under the owner explicit otherwise clause; no inferred plaintext interpretation.'))
 clock('stage4_complete',gates_run=0);checkpoint('stage4 owner gates correctly withheld after three failed power pilots')
if __name__=='__main__':globals()[sys.argv[1]]()
