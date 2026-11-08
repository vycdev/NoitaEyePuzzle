"""Frozen SK owner gate and single Eye branch; all admission is fail-closed."""
from sk1205_research import *
from sk1205_readability import score

def decide(grades,nulls):
 successes=sum(bool(g.get('success'))for g in grades)
 return dict(status='PASS'if len(grades)==4 and len(nulls)==4 and successes>=3 and not any(n['readable']for n in nulls)else'FAIL',successes=successes,marginal=successes==3,null_readable=sum(n['readable']for n in nulls),null_UNSAT=sum(n['status']=='UNSAT'for n in nulls),plant_correct=[g.get('correct')for g in grades])

def freeze(host,level):
 clock('stage4_freeze_start',host=host,level=level);pp=R/f'POWERED_{host}1205.json';powered=pp.exists()and read(pp)['POWERED1205'];source=read(R/'GATE_SOURCES1205.json');assert source['status']=='PASS'
 from sk1205_sources import audit
 paths,used=audit();assert not {x['book']for x in source['books']}&used
 sk=read(R/'SKELETON1205.json');c=config(host);files=['common.py','model.py','driver.py','harness.py','limit.py','selector.py','readability.py','gate.py','research.py','stage1.py'];src='m16'if host=='M1-6'else'host';pins=[pin(ROOT/f'scripts/sk1205_{v}')for v in files]+[pin(ROOT/f'scripts/sk1205_{src}.cpp'),pin(ROOT/f'scripts/sk1205_{src}_afhost.cpp'),pin(G/f'solver_{src}')]
 f=dict(name='DECODER_FREEZE1205',host=host,level=level,rung='SK',model=c,skeleton=pin(R/'SKELETON1205.json'),pins=pins,selector=pin(R/'SELECTOR1205.json'),selector_tables=[pin(G/f'selector_{l}.npy')for l in('EN','FI')],readability=pin(R/'READABILITY1205.json'),readability_rule_sha256=RULE,sources=pin(R/'GATE_SOURCES1205.json'),reservations=pin(R/'RESERVATIONS1205.json'),source_audit=[pin(p)for p in paths],powered=powered,power_receipt=pin(pp)if pp.exists()else None,gate=dict(languages=['EN','EN','FI','FI'],books=[x['book']for lang in('EN','FI')for x in source['books']if x['language']==lang],plant_seeds=list(range(1205400000,1205400004)),null_seeds=list(range(1205450000,1205450004)),cap_seconds=1800,null_law=sk['null'],order=[f'gate_{i}'+('_null'if n else'')for i in range(4)for n in(False,True)],success='At least 3 of 4 selected plants >=1007/1027; planted and returned legal keys must reencrypt every body exactly, certifying every difference as same-ciphertext equivalence. Unique plaintext implies exact recovery. No selected null passes frozen A27v3 readability. All 8 raw outputs sealed before any answer is opened. Capped plants unsuccessful; capped null with no output has no readable text and is not UNSAT.',separation='Procedural separate files, one executor; no OS isolation.'),Eye=dict(packet_source=read(ROOT/'results/m16eye_1202_20261108/PINS1202.json')['packet_source_metadata'],expected_sha256=read(ROOT/'results/m16eye_1202_20261108/PINS1202.json')['packet_sha256'],order=NAMES,lengths=L,one_Eye_call=True,cap_seconds=3600,parent_nulls=4,null_seeds=list(range(1205500000,1205500004)),null_law=sk['null'],admission='Only after gatePASS and pushedFREEZE1205; one actual input call only; legalSAT is Tier2ALERT and stops.',UNSAT_scope='This exact host with this exact skeleton and frozen framing only.'),Eye_bytes_read=False,gate_plants_generated=False)
 write(R/'DECODER_FREEZE1205.json',f);write(R/'GATE_FREEZE1205.json',f|dict(name='GATE_FREEZE1205'));clock('stage4_frozen',admitted=powered);checkpoint('freeze SK decoder and owner gate before any gate plant')
 return f

def verify():
 f=read(R/'DECODER_FREEZE1205.json')
 for x in f['pins']+f['selector_tables']+[f[k]for k in('skeleton','selector','readability','sources','reservations')]:assert pin(ROOT/x['path'])['sha256']==x['sha256'],x
 assert f['powered']and read(ROOT/f['power_receipt']['path'])['POWERED1205'],'UNPOWERED_HOST_NOT_ADMITTED'
 return f

def gate_source_packet(lang,seed,mode,book):
 ns=globals().copy();source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'GATE_SOURCES1205.json'").replace("x.get('role')!='plant'","x.get('role')!='gate'");nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in{'Corpus','source_packet'}];exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen_gate1183_law','exec'),ns);return ns['source_packet'](lang,seed,mode=mode,book=book)

def generate():
 f=verify();assert not(R/'GATE_INPUT_SEAL1205.json').exists();clock('stage4_generate_after_freeze');sk=read(ROOT/f['skeleton']['path'])['levels'][f['level']];c=f['model'];packets=[]
 for i,(lang,bid,seed,ns)in enumerate(zip(f['gate']['languages'],f['gate']['books'],f['gate']['plant_seeds'],f['gate']['null_seeds'])):
  pt,pr=gate_source_packet(lang,seed,'A30'if f['host']=='A30'else'A27',bid);assert ties_hold(pt,sk);k,s=draw(c,seed^0x12050000);ct=encode(c,k,s,pt);nu,cert=structural_null(ct,ns);ip=G/f'inputs/gate_packet_{i}.json';ap=G/f'answers/gate_answer_{i}.json';np=G/f'inputs/gate_null_packet_{i}.json';write(ip,dict(ct=ct));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr));write(np,dict(ct=nu,certificate=cert));packets.append(dict(plant=pin(ip),answer=pin(ap),null=pin(np),null_certificate=cert,language=lang,book=bid))
 write(R/'GATE_INPUT_SEAL1205.json',dict(packets=packets,all_before_decode=True,freeze=pin(R/'DECODER_FREEZE1205.json'),answers_unopened=True));checkpoint('seal four fresh SK gate plants and four structural nulls')

def null_grade(o,c,ct,sk,tag):
 check(o,c,ct,sk)
 if o['status']!='SAT':return dict(status=o['status'],readable=False,seconds=o['seconds'],reason='No complete plaintext output; caps remainUNKNOWN.')
 q,sel=select(o,c,ct,sk);feat=score(q['plaintext'],c['alphabet']);write(G/f'outputs/selected_{tag}.json',q);return dict(status='SAT',readable=bool(feat['accepted_v3']),seconds=o['seconds'],selector=sel,features=feat,selected=pin(G/f'outputs/selected_{tag}.json'))

def gate():
 f=verify();clock('stage4_gate_start');sk=read(ROOT/f['skeleton']['path'])['levels'][f['level']];c=f['model'];packets=read(R/'GATE_INPUT_SEAL1205.json')['packets'];jobs=[]
 for i,p in enumerate(packets):
  for null in(False,True):jobs.append((dict(config=c,ct=read(ROOT/p['null'if null else'plant']['path'])['ct'],ties=sk),1800,f'gate_{i}'+('_null'if null else'')))
 oo=batch(jobs);write(R/'GATE_OUTPUT_SEAL1205.json',dict(outputs=[compact(o)for o in oo],all8_sealed_before_answers=True));grades=[];nulls=[]
 for i,p in enumerate(packets):
  grades.append(grade(oo[2*i],read(ROOT/p['answer']['path']),c,read(ROOT/p['plant']['path'])['ct'],sk,f'gate_{i}'));nulls.append(null_grade(oo[2*i+1],c,read(ROOT/p['null']['path'])['ct'],sk,f'gate_{i}_null'))
 result=decide(grades,nulls);write(R/'OWNER_GATE1205.json',result|dict(grades=grades,nulls=nulls,all8_outputs_sealed=True,freeze=pin(R/'GATE_FREEZE1205.json')));clock('stage4_gate_complete',**result);checkpoint('fresh sealed SK owner gate '+result['status']);return result

def pre_eye():
 f=verify();assert read(R/'OWNER_GATE1205.json')['status']=='PASS';assert not(R/'EYE_ACCESS1205.json').exists();write(R/'FREEZE1205.json',dict(decoder=pin(R/'DECODER_FREEZE1205.json'),gate_freeze=pin(R/'GATE_FREEZE1205.json'),owner_gate=pin(R/'OWNER_GATE1205.json'),Eye=f['Eye'],Eye_bytes_read=False));checkpoint('PASS push FREEZE1205 before single Eye decode')
 q=subprocess.run(['git','cat-file','-e','origin/main:results/skelr_1205_20261108/FREEZE1205.json']);assert q.returncode==0
 expected=subprocess.check_output(['git','rev-parse','HEAD:results/skelr_1205_20261108/FREEZE1205.json'],text=True).strip();actual=subprocess.check_output(['git','rev-parse','origin/main:results/skelr_1205_20261108/FREEZE1205.json'],text=True).strip();assert actual==expected
 write(R/'FREEZE_PUSHED1205.json',dict(commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),blob=actual,verified_on_origin=True))

def eye():
 f=verify();assert read(R/'OWNER_GATE1205.json')['status']=='PASS'and read(R/'FREEZE_PUSHED1205.json')['verified_on_origin'];assert not(R/'EYE_ACCESS1205.json').exists();clock('stage4_Eye_before_first_access');p=Path(f['Eye']['packet_source']);assert p.exists();assert pin(p)['sha256']==f['Eye']['expected_sha256'];raw=read(p);ct=raw.get('ct',raw.get('ciphertext'));assert list(map(len,ct))==L;write(R/'EYE_ACCESS1205.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),packet=pin(p),freeze=pin(R/'FREEZE_PUSHED1205.json'),one_call_marker=True));sk=read(ROOT/f['skeleton']['path'])['levels'][f['level']];c=f['model'];jobs=[(dict(config=c,ct=ct,ties=sk),3600,'Eye')];nullcts=[]
 for i,seed in enumerate(f['Eye']['null_seeds']):
  nu,cert=structural_null(ct,seed);np=G/f'inputs/Eye_parent_{i}.json';write(np,dict(ct=nu,certificate=cert));nullcts.append(nu);jobs.append((dict(config=c,ct=nu,ties=sk),3600,f'Eye_null_{i}'))
 # Parent is sequential first: any legal Eye key is replayed immediately,
 # saved as ALERT and stops before spending time on comparison nulls.
 o=call(*jobs[0]);check(o,c,ct,sk)
 if o['status']=='SAT':
  q,sel=select(o,c,ct,sk);feat=score(q['plaintext'],c['alphabet']);write(G/'outputs/ALERT_Eye1205.json',q);write(R/'ALERT1205.json',dict(Tier=2,status='LEGAL_EYE_KEY',legal=True,all1027_reencrypted=True,readable=bool(feat['accepted_v3']),features=feat,selector=sel,output=pin(G/'outputs/ALERT_Eye1205.json')));checkpoint('ALERT legal Eye key independently replayed stop');return
 oo=[o]+batch(jobs[1:]);write(R/'EYE_OUTPUT_SEAL1205.json',dict(outputs=[compact(v)for v in oo]));nulls=[null_grade(v,c,nu,sk,f'Eye_null_{i}')for i,(v,nu)in enumerate(zip(oo[1:],nullcts))];write(R/'EYE1205.json',dict(status=o['status'],Eye=compact(o),nulls=nulls,readable_Eye=False,exclusion=f['Eye']['UNSAT_scope']if o['status']=='UNSAT'else None));clock('stage4_Eye_complete',status=o['status']);checkpoint('one frozen SK Eye decode and four matched parents complete')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='freeze':freeze(sys.argv[2],sys.argv[3])
 else:{'generate':generate,'gate':gate,'pre_eye':pre_eye,'eye':eye}[cmd]()
