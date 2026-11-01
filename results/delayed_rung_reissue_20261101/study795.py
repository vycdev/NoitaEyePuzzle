print('795_STUDY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from controller795 import run
from generate795 import *
from verdict795 import seal,controls as verdict_controls,finalize,render,independent_validate,fixture_row
from evaluate795 import evaluate
import copy,ast
def run_packet(pk,role,mode,cap):
 tag=pk['tag'];stem=str(tag)+'_'+mode;r=run(stem,'worker795.py',[tag,cap,stem,mode],wall=max(150,cap*3+90),expected=None)
 receipt=r['receipts'][-1];output=f'generated/solver/{stem}.output.json';progress=f'generated/solver/{stem}.progress.json';exists=(D/output).exists();o=read(output if exists else progress) if exists or (D/progress).exists() else {}
 cpu=receipt['cpu_seconds'];hit=bool(o.get('classes'));status='FOUND' if hit else 'UNSAT' if exists and o['active']=='EXHAUSTED' else 'CAP' if r['returncode']==155 else 'ERROR'
 assert not hit or r['returncode']==0
 row=dict(tag=tag,family=pk['params']['law'],role=role,status=status,mode=mode,cap_cpu=cap,consumed_cpu=cpu,event_cpu=o['classes'][0]['found_cpu'] if hit else None,wall=receipt['wall_seconds'],collected=receipt['collected'],cpu_kind='inclusive_process',d=pk['params']['d'],source_support='753_exact',answer_access=False,supplied_in_unknown=False,recovery_credit=0,physical_verified=hit,legal=hit,source_positive=hit,exhaustive=status=='UNSAT',capped=status=='CAP',output_path=output if exists else progress,boundaries=o.get('boundaries',{}),stages=o.get('stages',[]),startup_stalls=len(r['receipts'])-1)
 if row['status']=='ERROR':raise RuntimeError('FAILED_CONTROL worker '+json.dumps(r))
 return row
def output_seal(rows,name):
 seal(name,dict(all_outputs_sealed=True,outputs=[dict(path=r['output_path'],sha256=sha(D/r['output_path'])) for r in rows],row_sha=objsha(rows),utc=clock('outputs_sealed_'+name)['utc']))
def independent_encode(key,text):
 # Literal card movement: locate each old card then push by inverse action.
 result=[]
 for word in text:
  cards=dict(enumerate(key['deck']));queue=[None]*key['d'];row=[]
  for letter in word:
   bank=key['B'];shift=sum(x+1 for x in queue if x is not None);row.append(cards[bank[(letter+shift)%len(bank)]])
   delayed=queue.pop(0) if queue else letter;action=key['S'] if delayed is None else key['actions'][delayed]
   pushed={}
   for oldsite,card in cards.items():pushed[action.index(oldsite)]=card
   cards=pushed
   if key['d']:queue.append(letter)
  result.append(row)
 return result
def stage1():
 clock('stage1_science_before');assert read('RUNTIME_CONTROLS.json')['pass_'];verdict_controls()
 source_bad=[];rig=[];physical=[]
 for idx,law in enumerate(['I','R']):
  p=params(law);tag=795012000+idx;pk,ans=plant(p,tag);write_packet(pk,ans);save(f'generated/oracle/{tag}.json',dict(key=ans['key']))
  assert independent_encode(ans['key'],ans['plaintext'])==pk['ciphertext'];physical.append(dict(law=law,physical=True,exact_likelihood=str(probability(p,ans['plaintext']))))
  # The actual constructor/encoder, source, verifier and serializer are exercised.
  rig.append(run_packet(pk,'rig','full_key',60));assert rig[-1]['status']=='FOUND'
  wrong=copy.deepcopy(ans['key']);wrong['d']=0;assert not legal(wrong,p);assert independent_encode(wrong,ans['plaintext'])!=pk['ciphertext']
  wrong=copy.deepcopy(ans['key']);wrong['actions']=[[wrong['S'].index(u) for u in row] for row in wrong['actions']];assert not legal(wrong,p)
  impossible=copy.deepcopy(pk);impossible['tag']=795013000+idx;impossible['ciphertext'][0][1]=impossible['ciphertext'][0][0];write_packet(impossible);badrow=run_packet(impossible,'rig','impossible',60);assert badrow['status']=='UNSAT';rig.append(badrow)
  # Force a positive-CNF source check against an actual unsupported text.
  from cnf_model795 import Encoding,compiler
  bad=copy.deepcopy(ans['plaintext']);nr=rng(795014000+idx,'negative_source')
  for word in bad:
   for t in range(7,len(word)):word[t]=nr.randrange(p['a'])
  assert tree(bad)==p['prefix'] and probability(p,bad)==0
  E=Encoding(dict(params=p,ciphertext=encode(ans['key'],bad)),fixed_key=ans['key'],fixed_text=bad);C=compiler('g4')(E.model);C.sync();assert C.solver.solve() is False;C.solver.delete();source_bad.append(dict(law=law,zero_exact_likelihood=True,source_cnf_rejects=True))
  # Null generation is bounded and frozen before pilot; no feature-based rejection.
  for j in range(8):
   nk=null(p,795020000+idx*100+j);assert tree(nk['ciphertext'])==p['prefix'];assert features(nk)['doubles']==0
 output_seal(rig,'RIG_OUTPUT_SEAL.json');graded=evaluate(rig,'RIG_OUTPUT_SEAL.json');save('RIG_ROWS.json',graded)
 state=dict(controls_pass=True,control_order=True,instrument=dict(I=True,R=True),null_qualification='BUILT');seal('generated/controls/actual.state.json',state);save('generated/controls/actual.rows.json',graded);out=finalize('generated/controls/actual.state.json','generated/controls/actual.rows.json');independent_validate(out,'generated/controls/actual.state.json','generated/controls/actual.rows.json',render(out))
 # Genuine search I/O guard checks were run inside every actual rig child.
 assert all(r['boundaries'].get('answers') for r in rig)
 save('PRE_PILOT_PIPELINE.json',dict(pass_=True,rig_rows=len(rig),impossible_unsat=2,wrong_delay_composition_rejected=True,source_tests=source_bad,physical=physical,null_controls=16,finalizer_renderer_parser_validator=True,clock=clock('stage1_checkpoint')))
def catalogue():
 from cnf_model795 import Encoding,compiler
 rows=[];rivals=0
 for law in ['R','I']:
  n=5 if law=='R' else 4
  for d in [0,3]:
   for seed in range(4):
    p=dict(n=n,a=2,k=2,d=d,law=law,lengths=[3,3]);r=rng(795030000+seed,law+str(d));true=draw(p,r,True);text=[[r.randrange(2) for _ in range(3)] for _ in range(2)];ct=independent_encode(true,text);pk=dict(params=p,ciphertext=ct);texts=set();keys=0
    Bs=[list(range(0,n-1,2))] if law=='R' else [list(b) for b in banks(n,2)]
    for B in Bs:
     Y=[x for x in range(n) if x not in B];opts=list(itertools.product(itertools.combinations(B,2),itertools.combinations(Y,2)))
     for acts in itertools.product(opts,repeat=2):
      K={**true,'B':B,'read':[0,2] if law=='R' else B,'pairs':[[list(x),list(y)] for x,y in acts]};K['actions']=[]
      for ps in K['pairs']:
       T=list(range(n))
       for x,y in ps:T[x],T[y]=T[y],T[x]
       K['actions'].append([(x+1)%n for x in T])
      for deck in itertools.permutations(range(n)):
       K['deck']=list(deck);assert legal(K,p);keys+=1
       # Independent exhaustive text enumeration, rather than decode-assisted search.
       for seq in itertools.product(range(2),repeat=6):
        tt=split(seq,[3,3])
        if independent_encode(K,tt)==ct:texts.add(tuple(seq))
    E=Encoding(pk,source=False);C=compiler('g4')(E.model);C.sync();found=set()
    while C.solver.solve():
     truth=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(truth,x);seq=tuple(v(x) for x in E.flat);K=E.witness(v);assert legal(K,p) and independent_encode(K,split(seq,[3,3]))==ct;found.add(seq);C.add([-C.lit(x.index,y) for x,y in zip(E.flat,seq)])
    C.solver.delete();assert found==texts and tuple(flatten(text)) in found
    nr=sum(canon(seq)!=canon(flatten(text)) for seq in texts);rivals+=nr;rows.append(dict(law=law,n=n,a=2,d=d,seed=seed,keys=keys,all_texts_per_key=64,numeric_texts=len(texts),legal_rival_texts=nr,exact_catalogue=True,source='mechanical full text domain, source disabled in both enumerators'))
 assert rivals>0;save('CATALOGUE_IDENTITY.json',dict(rows=rows,legal_rivals=rivals,predeclared_domain='R N5 / I N4; A2,k2,d0/3; 2 bodies of length3; seeds0..3; all legal banks/actions/decks and all64 numeric texts'))
def stage2():
 clock('stage2_before');assert read('PRE_PILOT_PIPELINE.json')['pass_'];assert read('NODE_CONSTRUCTORS.json')['exact_legal'];catalogue()
 # A second bounded catalogue includes the complete exact753 source law.
 # Four predeclared legal keys per family (no key rejection); all text choices
 # under each key are reconstructed independently, then support is checked.
 from cnf_model795 import Encoding,compiler
 source_catalogues=[]
 model=load('small_source795',D/'source_model795.py')
 for fi,f in enumerate(['I','R']):
  p=model.params(6 if f=='I' else 7,3);p.update(law=f,k=2,d=3,cell=f+'3_control');pk,ans=plant(p,795040000+fi);keys=[ans['key']]+[draw(p,rng(795041000+fi*10+j,'bounded_key'),True) for j in range(3)]
  texts=set();admission=[]
  for K in keys:
   # Independent exhaustive deterministic decryption: every reader is distinct,
   # so each key admits at most one complete numeric text, without a text prior.
   result=[];ok=True
   for body in pk['ciphertext']:
    deck=K['deck'].copy();hist=[];word=[]
    for card in body:
     q=hist[-3:];shift=sum(x+1 for x in q);choices=[deck[K['B'][(a+shift)%len(K['B'])]] for a in range(3)]
     if card not in choices:ok=False;break
     a=choices.index(card);word.append(a);U=K['S'] if len(hist)<3 else K['actions'][hist[-3]];new=[None]*p['n']
     for site,value in enumerate(deck):new[U.index(site)]=value
     deck=new;hist.append(a)
    if not ok:break
    result.append(word)
   positive=ok and probability(p,result)>0
   if positive:texts.add(tuple(flatten(result)))
   admission.append(dict(full_read=ok,source_positive=positive))
  E=Encoding(pk);variables=E.deck+(E.B if f=='I' else [])+flatten(E.U);domain=[K['deck']+(K['B'] if f=='I' else [])+flatten(K['actions']) for K in keys];E.model.add_allowed_assignments(variables,domain);C=compiler('g4')(E.model);C.sync();found=set()
  while C.solver.solve():
   truth=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(truth,x);seq=tuple(v(x) for x in E.flat);K=E.witness(v);pt=split(seq,p['lengths']);assert legal(K,p) and independent_encode(K,pt)==pk['ciphertext'] and probability(p,pt)>0;found.add(seq);C.add([-C.lit(x.index,y) for x,y in zip(E.flat,seq)])
  C.solver.delete();assert found==texts and found;source_catalogues.append(dict(family=f,n=p['n'],a=3,keys=4,source_catalogue_equal=True,texts=len(texts),admission=admission))
 save('SOURCE_CATALOGUE_IDENTITY.json',source_catalogues)
 # Verify scientific relocation and exact parameters without historical answers.
 reloc=read('RELOCATION.json')
 for row in reloc:assert sha(REPO/row['source'])==row['source_sha256'] and sha(D/row['destination'])==row['copy_sha256']
 p=params('I');q=params('R');assert {k:v for k,v in p.items() if k not in ['law','cell']}=={k:v for k,v in q.items() if k not in ['law','cell']};assert (p['n'],p['a'],p['k'],p['d'],p['f'])==(11,4,2,3,5)
 protocol=dict(n=11,a=4,k=2,d=3,params=dict(I=p,R=q),primary='I4',comparison='R4',bank='uniform independent bank plus cyclic origin for I; fixed rail for R',source='unchanged753 exact rational source and existing source rejection only',main_n=8,null_n=4,main_cap_inclusive_cpu=180,null_cap_inclusive_cpu=30,pilot_supplied_cap=60,pilot_unknown_cap=180,main_namespace=795100000,null_namespace=795200000,pilot_namespace=795050000,no_retries=True,first_class='legal key, full re-encryption and positive exact source likelihood, plant or rival',null_channel='uniform labels at trie edges, distinct sibling labels, parent label excluded; no generation rejection',preserves=['body lengths','complete shared-opening tree','zero adjacent doubles'],does_not_preserve=['label histogram','label coverage','within-body repeats','same-clock post-opening matches','long repeats','cipher dynamics'],labels=__import__('verdict795').LABELS,automatic_family_movement=0,recovery_credit=0,full_budget_wall_seconds=3600)
 seal('PROTOCOL.json',protocol)
 scientific=['common795.py','laws795.py','cnf_model795.py','direct795.py','source_model795.py','source_bounds.py','source_probability.py','encoder_template795.py','sat_template795.py','methods_template795.py','worker795.py','study795.py','generate795.py','evaluate795.py','verdict795.py','controller795.py','watch795.cpp']
 seal('SCIENTIFIC_CODE_SEAL.json',[dict(path=x,sha256=sha(D/x)) for x in scientific]);save('MODEL_FREEZE.json',dict(protocol_sha=objsha(protocol),relocation_sha=objsha(reloc),catalogue_sha=sha(D/'CATALOGUE_IDENTITY.json'),source_catalogue_sha=sha(D/'SOURCE_CATALOGUE_IDENTITY.json'),scientific_seal_sha=sha(D/'SCIENTIFIC_CODE_SEAL.json'),clock=clock('stage2_checkpoint')))
def power():
 from fractions import Fraction as F
 out={}
 for p in [F(9,10),F(1,2),F(1,10)]:
  counts={lab:F(0) for lab in ['ROUTE','WALL','MIDDLE']}
  for j in range(9):
   label='ROUTE' if j>=6 else 'WALL' if j<=1 else 'MIDDLE';counts[label]+=math.comb(8,j)*p**j*(1-p)**(8-j)
   # Actual serialized finalizer for every possible count, with all prior gates true.
   state=dict(controls_pass=True,control_order=True,instrument=dict(I=True,R=True),null_qualification='BUILT');seal('generated/power/state.json',state);rs=[fixture_row(795980000+fi*100+z,f,'FOUND' if z<j else 'CAP') for fi,f in enumerate(['I','R']) for z in range(8)];save('generated/power/rows.json',rs);res=finalize('generated/power/state.json','generated/power/rows.json');assert all(v['label']==label for v in res['families'].values());independent_validate(res,'generated/power/state.json','generated/power/rows.json',render(res))
  out[str(p)]={k:dict(exact=str(v),decimal=float(v)) for k,v in counts.items()}
 assert out['9/10']['ROUTE']['decimal']>=.8 and out['1/10']['WALL']['decimal']>=.8;save('POWER.json',out);return out
def pilot():
 clock('stage3_pilot_before');assert (D/'MODEL_FREEZE.json').exists();power();rows=[]
 for fi,f in enumerate(['I','R']):
  for j,mode in enumerate(['two_actions','unknown']):
   p=params(f);tag=795050000+fi*100+j;pk,ans=plant(p,tag);write_packet(pk,ans)
   if mode=='two_actions':save(f'generated/oracle/{tag}.json',dict(key={k:v for k,v in ans['key'].items() if k not in ['deck']},only_actions_0_1=True))
   rows.append(run_packet(pk,'pilot',mode,60 if mode=='two_actions' else 180));save('PILOT_ROWS_UNGRADED.json',rows)
 output_seal(rows,'PILOT_OUTPUT_SEAL.json');graded=evaluate(rows,'PILOT_OUTPUT_SEAL.json');save('PILOT_ROWS.json',graded)
 # Pilot acceptance is actual finalizer row selection, not in-memory success flags.
 pseudo=[]
 for fi,f in enumerate(['I','R']):
  supplied=next(r for r in rows if r['family']==f and r['mode']=='two_actions')
  for z in range(8):pseudo.append({**supplied,'tag':795970000+fi*100+z,'role':'main'})
 state=dict(controls_pass=True,control_order=True,instrument=dict(I=True,R=True),null_qualification='BUILT');seal('generated/pilot/state.json',state);save('generated/pilot/rows.json',pseudo);res=finalize('generated/pilot/state.json','generated/pilot/rows.json');independent_validate(res,'generated/pilot/state.json','generated/pilot/rows.json',render(res));passed=all(next(r for r in rows if r['family']==f and r['mode']=='two_actions')['status']=='FOUND' for f in ['I','R'])
 negative=[]
 for fi,f in enumerate(['I','R']):
  bad=next(r for r in read('RIG_ROWS.json') if r['family']==f and r['status']=='UNSAT')
  negative.extend({**bad,'tag':795960000+fi*100+z,'role':'main'} for z in range(8))
 save('generated/pilot/negative.rows.json',negative);negative_result=finalize('generated/pilot/state.json','generated/pilot/negative.rows.json');independent_validate(negative_result,'generated/pilot/state.json','generated/pilot/negative.rows.json',render(negative_result));assert all(v['label']=='WALL' for v in negative_result['families'].values())
 # Immutable worst-case inclusive CPU forecast plus observed wrapper overhead.
 forecast=16*180+8*30;actual=sum(r['wall'] for r in rows);feasible=forecast+24*max(0,max(r['wall']-r['consumed_cpu'] for r in rows))<3600
 result=dict(pass_=passed and feasible,status='PASS' if passed and feasible else 'INSTRUMENT_WEAK' if not passed else 'PILOT_TOO_SLOW',supplied_accepted=sum(r['status']=='FOUND' for r in rows if r['mode']=='two_actions'),unknown_accepted=sum(r['status']=='FOUND' for r in rows if r['mode']=='unknown'),forecast_cpu_seconds=forecast,budget_feasible=feasible,retired_tags=[r['tag'] for r in rows],finalizer_effect=res['families'],negative_finalizer_effect=negative_result['families'],finalizer_effect_is_control_fixture_not_main_observations=True,clock=clock('stage3_pilot_checkpoint'))
 save('PILOT_GATE.json',result)
def main():
 clock('stage4_main_before');gate=read('PILOT_GATE.json');assert gate['pass_'];assert read('RUNTIME_CONTROLS.json')['pass_'];assert (D/'PRE_PILOT_PIPELINE.json').exists()
 start=time.monotonic();cohort=[]
 for fi,f in enumerate(['I','R']):
  p=params(f)
  for j in range(8):
   tag=795100000+fi*100+j;pk,ans=plant(p,tag,795100000+j);write_packet(pk,ans);cohort.append(dict(tag=tag,family=f,role='main',packet_sha=objsha(pk),features=features(pk),source_tag=795100000+j,source_failures=ans['source_failures']))
  for j in range(4):
   tag=795200000+fi*100+j;pk=null(p,tag);write_packet(pk);cohort.append(dict(tag=tag,family=f,role='null',packet_sha=objsha(pk),features=features(pk)))
 assert len(cohort)==24 and all(r['features']['labels']>5 for r in cohort if r['role']=='main');seal('COHORT.json',cohort)
 save('CONTROL_ORDER.json',dict(controls_before_pilot=True,all_controls_complete=True,protocol_sha=sha(D/'PROTOCOL.json'),model_freeze_sha=sha(D/'MODEL_FREEZE.json'),pilot_gate_sha=sha(D/'PILOT_GATE.json'),first_main_utc=clock('stage4_generation_checkpoint')['utc']))
 rows=[]
 for item in cohort:
  if time.monotonic()-start>3600-200:break
  for pin in read('RELOCATION.json'):assert sha(D/pin['destination'])==pin['copy_sha256']
  for pin in read('SCIENTIFIC_CODE_SEAL.json'):assert sha(D/pin['path'])==pin['sha256']
  pk=packet(item['tag']);assert objsha(pk)==item['packet_sha'];row=run_packet(pk,item['role'],'unknown',180 if item['role']=='main' else 30);rows.append(row);save('MAIN_ROWS_UNGRADED.json',rows)
 output_seal(rows,'MAIN_OUTPUT_SEAL.json');save('MAIN_CHECKPOINT.json',dict(rows=len(rows),stage_wall=time.monotonic()-start,clock=clock('stage4_main_checkpoint')))
if __name__=='__main__':
 {'stage1':stage1,'stage2':stage2,'pilot':pilot,'main':main}[sys.argv[1]]()
