"""M1GATE: sealed synthetic puzzle ladder and frozen ciphertext-only gate.

Single executor; answers are procedural separate files, not OS-isolated.
No stage in this module opens the public Eye packet.
"""
from mg1189_harness import *
from mg1189_model import *
from mg1189_sources import source_packet, fetch

OLD=ROOT/'results/coldecay_1186_20261108'

def plant(seed,r,tag,lang='EN'):
 cfg=config(r);key,sig=draw(seed,cfg);pt,prov=source_packet(lang,seed)
 ct=encode(cfg,key,sig,pt);assert replay(cfg,key,sig,pt)==ct
 ap=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json'
 write(ap,dict(config=cfg,key=key,sigma=sig,plaintext=pt,ciphertext=ct,provenance=prov,seed=seed,language=lang))
 write(ip,dict(ct=ct))
 return dict(answer=pin(ap),packet=pin(ip),seed=seed,r=r,language=lang)

def null(ct,seed):
 rng=random.Random(seed);out=[]
 for row in ct:
  tail=row[49:].copy();rng.shuffle(tail);out.append(row[:49]+tail)
 assert out!=ct
 return out

def grade(o,a):
 assert o['status']!='UNSAT','A planted legal puzzle witness was rejected'
 check(o,a['config'],a['ciphertext'])
 n=sum(x==y for row,rr in zip(o['plaintext'],a['plaintext'])for x,y in zip(row,rr)) if o['status']=='SAT' else None
 return dict(status=o['status'],correct=n,exact=n==1027,equivalent=o['status']=='SAT',exact_reencryption=o['status']=='SAT',gate_success=n is not None and n>=1007,seconds=o.get('seconds'))

def null_grade(o,cfg,ct,strict=False):
 check(o,cfg,ct)
 if o['status']=='UNSAT':return dict(status='UNSAT',success=True,readable=False,seconds=o.get('seconds'))
 if o['status']!='SAT':return dict(status=o['status'],success=False,readable=None,seconds=o.get('seconds'))
 from mg1189_readability import score
 s=score(o['plaintext'])
 return dict(status='SAT',success=(not strict and not s['accepted_v3']),readable=s['accepted_v3'],score=s,seconds=o.get('seconds'))

def stage0():
 clock('stage0_before',restart='Same original window; setup python PATH fixed with absolute venv interpreter.')
 metadata=[ROOT/'results/colbeam_1183_20261107/SOURCES1183.json',OLD/'SOURCES1186.json']
 used={x['book'] for p in metadata for x in json.loads(subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],text=True))['books']}
 books=[dict(book=98,language='EN'),dict(book=13580,language='FI')]
 assert all(x['book'] not in used for x in books)
 write(R/'RESERVATIONS1189.json',dict(books=books,disjoint_from_books=sorted(used),metadata_only=[pin(p)for p in metadata],fresh_plants=[1189200000,1189200001],fresh_nulls=[1189250000,1189250001],gate_plants=list(range(1189400000,1189400004)),gate_nulls=list(range(1189450000,1189450004)),random_controls_start=1189600000))
 fetch()
 refs=['MODEL1186.json','ALIAS1186.json','DECODER_FREEZE1186.json','LADDER1186.json','OWNER_GATE1186.json','GATE_FREEZE1186.json','FIRST_DEATH_INPUT_SEAL1186.json','REDUCED_CONTROLS1186.json','FULL_CONTROLS1186.json','READABILITY1186.json']
 engine=[ROOT/'scripts'/s for s in ('cd1186_solver.cpp','cd1186_solver_fullfirst.cpp','cd1186_afhost.cpp','cd1186_driver.py','cd1186_limit.py')]
 write(R/'PINS1189.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),packet_sha_metadata_only=SHA,Eye_bytes_read=False,readability_rule=RULE,prior_receipts=[pin(OLD/s)for s in refs],engine_source=[pin(p)for p in engine],cached_binary=pin(ROOT/'generated/cd1186/cd1186_solver'),copied_binary=pin(G/'mg1189_solver'),full_first='Unchanged fd=1 cached wrapper: full legality first, remaining same cap for boundary. Direct frontier fd=2 for always-run cells.',controls=read(OLD/'FIRST_DEATH_INPUT_SEAL1186.json')['controls'],longjob='Status command only: running; no files read or submissions.'))
 assert pin(G/'mg1189_solver')['sha256']==pin(ROOT/'generated/cd1186/cd1186_solver')['sha256']
 m=child(['clang++','-std=c++17','-O3',ROOT/'scripts/mg1189_selftest.cpp','-o',G/'mg1189_selftest'],120,'build_selftest',True);assert m['reason']=='EXIT'
 m=child([G/'mg1189_selftest',G/'outputs/selftest.json'],180,'selftest',True);assert m['reason']=='EXIT'
 tests=read(G/'outputs/selftest.json');assert tests['status']=='PASS';write(R/'REDUCED_CONTROLS1189.json',tests)
 p=plant(1189600000,3,'supplied_control');a=read(ROOT/p['answer']['path'])
 s=dict(config=config(3),ct=a['ciphertext'],supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau'])
 o=call(s,60,'supplied_control');g=grade(o,a);assert g['exact']
 fault=call(s|dict(tau=[0]*27,crib=a['plaintext']),60,'proved_tau_fault');assert fault['status']=='UNSAT'
 write(R/'CONTROLS1189.json',dict(status='PASS',reduced=pin(R/'REDUCED_CONTROLS1189.json'),supplied_key=g,proved_tau_fault=fault['status'],proof='Fixed AF key, naming and current/previous letters force one emitted glyph. Literal physical replay with wrong tau differs.',full_cells=1027))
 bits=read(OLD/'MODEL1186.json')['bits']['3']
 write(R/'DECODER_FREEZE1189.json',dict(config=config(3),paid_bits=bits,alias_quotient=pin(OLD/'ALIAS1186.json'),engine=pin(G/'mg1189_solver'),code=[pin(ROOT/'scripts'/s)for s in ('mg1189_run.py','mg1189_model.py','mg1189_driver.py','mg1189_harness.py','mg1189_common.py','mg1189_limit.py','mg1189_sources.py')],cap=600,ladder='2 plants + 2 matched nulls, all sealed before grading; both plants >=1007/1027, residuals legal-equivalent, both nulls UNSAT.',owner_gate='At least3/4>=1007/1027; legal residual equivalence and exact all-body reencryption; all4nulls complete and no A27v3 readable text. CAPPED/UNRUN fail.',selection='M1-3 is a second profile-compatible member selected for synthetic decodability. No selection on any new Eye outcome. M1-3 is a subset of M1-6; verdicts scoped accordingly.',source=pin(R/'SOURCES1189.json'),null_law='1186: retain each first49 glyphs; independently shuffle each body tail under reserved seed; exact per-body histogram.',separation='Separate answer/input/output files under one executor; procedural, not independent or OS-enforced blindness.'))
 clock('stage0_complete');checkpoint('stage0 pins r3 exhaustive controls and DECODER_FREEZE1189')

def sealed_batch(stage,plant_seeds,null_seeds):
 clock(stage+'_before')
 pp=[plant(seed,3,f'{stage}_{i}','EN'if i%2==0 else'FI')for i,seed in enumerate(plant_seeds)]
 write(R/f'{stage.upper()}_INPUT_SEAL1189.json',dict(packets=pp,null_seeds=null_seeds,all_before_decode=True))
 specs=[]
 # Do not open evaluator answers in this solve loop. Export ciphertext only.
 for isnull in (False,True):
  for i,p in enumerate(pp):
   ct=read(ROOT/p['packet']['path'])['ct']
   if isnull:ct=null(ct,null_seeds[i])
   specs.append((dict(config=config(3),ct=ct,first_death=True),isnull,i))
 outs=[]
 for s,isnull,i in specs:
  clock(stage+'_call_before',index=i,isnull=isnull)
  outs.append(call(s,600,f'{stage}_{i}'+('_null'if isnull else'')))
 write(R/f'{stage.upper()}_OUTPUT_SEAL1189.json',dict(outputs=outs,all_sealed_before_reveal=True))
 gs=[]
 for o,(s,isnull,i)in zip(outs,specs):
  gs.append(null_grade(o,config(3),s['ct'],strict=stage=='ladder')if isnull else grade(o,read(ROOT/pp[i]['answer']['path'])))
 passed=(all(g['gate_success']for g in gs[:2])and all(g['success']for g in gs[2:]))if stage=='ladder'else(sum(g['gate_success']for g in gs[:4])>=3 and all(g['success']for g in gs[4:]))
 result=dict(status='PASS'if passed else'FAIL',grades=gs,outputs=outs,cap_each=600,all_outputs_sealed_before_answer_reveal=True)
 write(R/('POWERED1189.json'if stage=='ladder'else'OWNER_GATE1189.json'),result)
 if stage=='ladder'and not passed:write(R/'WALL1189.json',dict(reason='Fresh R power criterion failed',grades=gs,next='Stage2F: always-run first-death then C12-gated M1-6 crib menu.'))
 clock(stage+'_complete',passed=passed);checkpoint(stage+' sealed synthetic results')
 return passed

def gate():
 clock('gate_freeze_before')
 assert read(R/'POWERED1189.json')['status']=='PASS'
 write(R/'GATE_FREEZE1189.json',dict(config=config(3),cap_each=600,engine=pin(G/'mg1189_solver'),decoder_freeze=pin(R/'DECODER_FREEZE1189.json'),plant_seeds=list(range(1189400000,1189400004)),null_seeds=list(range(1189450000,1189450004)),rule='At least3/4plants>=1007of1027correct, all differences certified by exact legal-key reencryption; all4nulls complete and not A27v3 readable. All8outputs sealed before answer reveal.',framing='9 independent body resets; c0 excluded as inherited; A27; no crib R; hidden naming and tau.'))
 checkpoint('GATE_FREEZE1189 before fresh gate generation')
 return sealed_batch('gate',list(range(1189400000,1189400004)),list(range(1189450000,1189450004)))

if __name__=='__main__':
 stage=sys.argv[1]
 if stage=='stage0':stage0()
 elif stage=='ladder':sealed_batch('ladder',[1189200000,1189200001],[1189250000,1189250001])
 elif stage=='gate':gate()
 else:raise ValueError(stage)
