"""Frozen synthetic-only A30 tightness/gates and earned one-shot Eye dispatcher."""
from m62a30954_common import *
from m62a30954_models import *
from m62a30954_search import solve,compare
from m62a30954_source import fetch
from m62a30954_frame import map_packet
from m62a30954_nulls import null904,pattern
import argparse,subprocess
PILOT_BOOKS=[13140,10492];GATE_BOOKS=[10480,13164,11295,13173]
EYE_PATH='results/joint_labelprop_20261102/M62D/generated/EYE_INPUT.json'
EYE_SHA='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def files():return {str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('m62a30954_*'))}
def verify(fr):
 for p,h in fr['files'].items():assert sha(ROOT/p)==h,('FROZEN_PORT',p)
 for p,h in fr.get('runtime_files',{}).items():assert sha(ROOT/p)==h,('RUNTIME',p)
def ports():
 clock('stage2_ports_before')
 z=dict(models={m:dict(label='A30_PORT_DEFINED',faithful=True,keyword_and_label_remainder_alphabet=30,reader_bank='floor(83*a/30), a=0..29; same936/939port',delta='Original increments evaluated modulo83; necessary for K2 ranks28,29',deck='Same M62 sorting and route, with a%30 and a//30 in place of27',actions='Same named actions on the expanded reader bank and its complement; D4 uses the corresponding expanded reader site')for m in IDS},domain=74700,key_bits=math.log2(74700),alphabet=ABC,files=files(),books=dict(pilot=PILOT_BOOKS,gate=GATE_BOOKS),prohibited_books=[10927,13850,13919,11296],pilot=dict(plants=2,nulls=2,source_seed=954100000,key_seed=954110000,null_seed=954120000,offset='100*model_index+i',success='Every plant<=4 legal keys, exactly1 distinct text, includes planted key/text; every null0 legal keys; all outputs sealed before grading; any cap fails'),gate=dict(plants=4,nulls=4,source_seed=954200000,key_seed=954210000,null_seed=954220000,offset='100*model_index+i',success='>=3/4plants at>=1007/1027 for EVERY legal text; all residuals certified by exact independent reencryption; unique text class requires exact; all4nulls0legal; any cap fails'),null='Unchanged M62 final904/759; synthetic detector plus18planted spans and borders; Eye detector-only938/943',budget='One numerical worker;120seconds/call;10000legal keys; full independent reconstructed-domain recount every call; shared140machine-minute and3.5hstep caps',no_tests_yet=True)
 write(R/'PORTS.json',z);commit_push('Freeze step954 seven A30 Marathon62 ports',['scripts/m62a30954_common.py','scripts/m62a30954_models.py','scripts/m62a30954_native.cpp','scripts/m62a30954_source.py','scripts/m62a30954_frame.py','scripts/m62a30954_nulls.py','scripts/m62a30954_search.py','scripts/m62a30954_run.py',str(R.relative_to(ROOT)),'results/a30_queue_954_20261103'])
def setup():
 clock('stage2_setup_before');fr=read(R/'PORTS.json');verify(fr);t=time.monotonic()
 for name,sources in [('census954.dylib',['m62a30954_native.cpp']),('null904.dylib',['m62_null_kernel.cpp','m62_null_detect.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib']+[str(ROOT/'scripts'/s)for s in sources]+['-o',str(G/name)],check=True)
 assert not set(PILOT_BOOKS+GATE_BOOKS)&set(fr['prohibited_books'])
 sources=[fetch(bid)for bid in PILOT_BOOKS+GATE_BOOKS];write(R/'SOURCES.json',dict(rows=sources,book_disjoint_pilot_and_gate=True,not_H_books=True))
 charge('m62a30_compile_fetch_normalize',time.monotonic()-t)
 # Purely physical, random-symbol full-key controls, not Finnish source tuning.
 t=time.monotonic();controls=[]
 for j,m in enumerate(IDS):
  rng=random.Random(954500000+j);pt=[[rng.randrange(30)for _ in range(n)]for n in L];key=[rng.randrange(30),rng.randrange(30),rng.randrange(83)];ct=encode(m,key,pt)
  assert decode(m,key,ct)==pt
  packet=dict(model=m,ciphertext=ct);out=solve(packet);assert any(x['key']==key and x['plaintext']==pt for x in out['candidates']);audit=compare(packet,out)
  write(G/'outputs'/f'CONTROL_{m}.json',out);controls.append(dict(model=m,key=key,audit=audit))
 write(R/'CONTROLS.json',dict(label='PASS',rows=controls))
 # solve/recount already charged; charge source/control Python overhead conservatively.
 charge('m62a30_control_overhead',2)
 clock('stage2_setup_checkpoint')
def freeze(kind,models):
 cfg=read(R/'PORTS.json');verify(cfg);rule=cfg['pilot'if kind=='PILOT'else'gate'];fr=dict(kind=kind,models=models,books=PILOT_BOOKS if kind=='PILOT'else GATE_BOOKS,files=files(),runtime_files={str(p.relative_to(ROOT)):sha(p)for p in [G/'census954.dylib',G/'null904.dylib']+[G/'books'/f'text{bid}.txt'for bid in(PILOT_BOOKS if kind=='PILOT'else GATE_BOOKS)]},configuration=rule,ports_sha256=sha(R/'PORTS.json'),sources_sha256=sha(R/'SOURCES.json'),legality_only=True,all_outputs_seal_before_grading=True,no_cases_generated=True)
 write(R/f'{kind}_FREEZE.json',fr)
 if kind=='GATE':
  for m in models:(R/f'GATE_M62A30_{m}.md').write_text('# Frozen A30 '+m+' owner gate,step954\n\n'+json.dumps(fr,indent=2)+'\n')
 commit_push('Freeze step954 M62 A30 '+kind.lower(),[str(R.relative_to(ROOT)),'results/a30_queue_954_20261103'])
 return fr
def build(kind,fr):
 verify(fr);t=time.monotonic();plans=[];certs=[];commits=[];cfg=fr['configuration']
 for m in fr['models']:
  j=IDS.index(m)
  for i,bid in enumerate(fr['books']):
   label=f'{kind}_{m}_{i}';source=map_packet(bid,cfg['source_seed']+100*j+i);rng=random.Random(cfg['key_seed']+100*j+i);key=[rng.randrange(30),rng.randrange(30),rng.randrange(83)];ct=encode(m,key,source['plaintext'])
   assert all(x!=y for b in ct for x,y in zip(b,b[1:])),('PLANT_DOUBLES',label)
   assert all(pattern(ct[b][s:s+n])==pattern(ct[c][t:t+n])for b,s,c,t,n in source['pairs'])
   null,cert=null904(ct,cfg['null_seed']+100*j+i,source['pairs']);assert null is not None,('FAILED_NULL_CONTROL',label,cert)
   write(G/'answers'/f'{label}.json',dict(key=key,source=source));certs.append(dict(label=label,certificate=cert))
   for suffix,packet in [('',ct),('_NULL',null)]:
    name=label+suffix;write(G/'inputs'/f'{name}.json',dict(model=m,ciphertext=packet));plans.append(name)
   commits.append(dict(label=label,answer_sha256=sha(G/'answers'/f'{label}.json'),plant_sha256=digest(ct),null_sha256=digest(null),book=bid))
 write(R/f'{kind}_INPUTS.json',dict(rows=commits,plans=plans));write(R/f'{kind}_NULL_CERTIFICATES.json',dict(rows=certs,all_before_search=True));charge('m62a30_'+kind+'_generation',time.monotonic()-t);return plans
def output_all(kind,plans):
 seals=[]
 for label in plans:
  target=G/'outputs'/f'{label}.json';assert not target.exists(),'NO_PRODUCTION_RERUN'
  out=solve(read(G/'inputs'/f'{label}.json'));write(target,out);seals.append(dict(label=label,sha256=sha(target)))
 write(R/f'{kind}_OUTPUT_SEAL.json',dict(rows=seals,all_before_answers=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade(kind,fr):
 for s in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{s["label"]}.json')==s['sha256']
 rows=[];audits=[];equiv=[]
 for m in fr['models']:
  cases=[]
  for i in range(len(fr['books'])):
   label=f'{kind}_{m}_{i}';packet=read(G/'inputs'/f'{label}.json');out=read(G/'outputs'/f'{label}.json');null=read(G/'outputs'/f'{label}_NULL.json')
   for suffix,o in [('',out),('_NULL',null)]:audits.append(dict(input_label=label+suffix,**compare(read(G/'inputs'/f'{label+suffix}.json'),o)))
   ans=read(G/'answers'/f'{label}.json');pt=ans['source']['plaintext'];assert any(c['key']==ans['key']and c['plaintext']==pt for c in out['candidates']),'PLANTED_KEY_DROPPED'
   texts={digest(c['plaintext']):c['plaintext']for c in out['candidates']};correct=[sum(a==b for a,b in zip(flatten(pt),flatten(x)))for x in texts.values()]
   for c in out['candidates']:
    assert encode(m,ans['key'],pt)==encode(m,c['key'],c['plaintext'])==packet['ciphertext']
    residual=[[b,t,a,z]for b,(body,got)in enumerate(zip(pt,c['plaintext']))for t,(a,z)in enumerate(zip(body,got))if a!=z]
    if residual:equiv.append(dict(label=label,key=c['key'],planted_key=ans['key'],residual=residual,independent_exact_reencryption=True))
   qualifies=(out['legal']<=4 and len(texts)==1)if kind=='PILOT'else(min(correct)>=1007 and(len(texts)>1 or min(correct)==1027))
   cases.append(dict(case=i,legal=out['legal'],texts=len(texts),minimum_correct=min(correct),qualifies=qualifies,null_legal=null['legal'],equivalence_certified=True))
  ok=sum(x['qualifies']for x in cases)>=(2 if kind=='PILOT'else 3)and all(x['null_legal']==0 for x in cases)
  rows.append(dict(model=m,label=('A30_TIGHT'if ok else'A30_LOOSE')if kind=='PILOT'else('GATE_PASSES'if ok else'GATE_FAILS'),plant_passes=sum(x['qualifies']for x in cases),cases=cases))
 write(R/f'{kind}_RESULTS.json',dict(rows=rows));write(R/f'{kind}_RECOUNTS.json',dict(rows=audits));write(R/f'{kind}_EQUIVALENCE.json',dict(rows=equiv));return rows
def campaign(kind):
 clock('stage2_'+kind+'_before');models=IDS if kind=='PILOT'else[x['model']for x in read(R/'PILOT_RESULTS.json')['rows']if x['label']=='A30_TIGHT'];fr=freeze(kind,models);plans=build(kind,fr);output_all(kind,plans);rows=grade(kind,fr);clock('stage2_'+kind+'_checkpoint',labels={x['model']:x['label']for x in rows})
def freeze_eye():
 clock('stage2_eye_freeze_before');models=[x['model']for x in read(R/'GATE_RESULTS.json')['rows']if x['label']=='GATE_PASSES'];assert models
 fr=dict(models=models,input_path=EYE_PATH,input_sha256=EYE_SHA,files=files(),gate_results_sha256=sha(R/'GATE_RESULTS.json'),gate_seal_sha256=sha(R/'GATE_OUTPUT_SEAL.json'),ports_sha256=sha(R/'PORTS.json'),single_run_per_machine=True,domain=74700,cap_seconds_per_call=120,parent_null_seeds={m:[954900000+4*IDS.index(m)+i for i in range(4)]for m in models},null_law='Unchanged938/943detector-only904/759; four certificates and exhaustive empty nulls before parent',depths='All74700keys independently decoded on each of9bodies; prefix histograms and maxima; full-domain reverse reconstruction recount every call',no_language_score=True)
 write(R/'EYE_FREEZE.json',fr);(R/'EYE_RUN954_M62A30.md').write_text('# Frozen single A30 M62 Eye runs, step954\n\n'+json.dumps(fr,indent=2)+'\n\nAll exposed map/opening facts are calibration. No held-out prediction or general family exclusion. Each full-domain parent call occurs once after its own four empty certified nulls; retain every legal key and full text, physically re-encrypt, quote all admitted texts and promote to Tier2.\n')
 commit_push('Freeze earned step954 M62 A30 single Eye runs',[str(R.relative_to(ROOT)),'results/a30_queue_954_20261103'])
def eye():
 clock('stage2_eye_before');fr=read(R/'EYE_FREEZE.json');verify(fr);assert sha(R/'GATE_RESULTS.json')==fr['gate_results_sha256'];assert not(R/'EYE_ACCESS_STARTED.json').exists(),'ONE_SHOT_ALREADY_STARTED'
 write(R/'EYE_ACCESS_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),input_path=EYE_PATH,input_sha256=EYE_SHA))
 raw=(ROOT/EYE_PATH).read_bytes();assert hashlib.sha256(raw).hexdigest()==EYE_SHA;parent=json.loads(raw)['ciphertext'];validate_framing(parent)
 rows=[]
 for m in fr['models']:
  t=time.monotonic();nulls=[];certs=[]
  for seed in fr['parent_null_seeds'][m]:
   packet,cert=null904(parent,seed);assert packet is not None,('NULL_BUILD_BLOCKED',m,cert);nulls.append(packet);certs.append(cert)
  write(R/f'EYE_NULL_CERTIFICATES_{m}.json',dict(rows=certs,all_before_search=True));charge('m62a30_eye_null_generation_'+m,time.monotonic()-t)
  outputs=[];audits=[];seals=[]
  for i,ct in enumerate(nulls):
   name=f'EYE_{m}_NULL{i}';packet=dict(model=m,ciphertext=ct);write(G/'inputs'/f'{name}.json',packet);out=solve(packet);write(G/'outputs'/f'{name}.json',out);outputs.append(out);audits.append(compare(packet,out));seals.append(dict(label=name,sha256=sha(G/'outputs'/f'{name}.json')))
  write(R/f'EYE_NULL_SEAL_{m}.json',dict(rows=seals,null_counts=[x['legal']for x in outputs],before_parent=True))
  if any(x['legal']for x in outputs):rows.append(dict(model=m,label='NULL_ACCEPTS',null_counts=[x['legal']for x in outputs],parent_run=False));continue
  packet=dict(model=m,ciphertext=parent);name=f'EYE_{m}';out=solve(packet);write(G/'outputs'/f'{name}.json',out);audit=compare(packet,out)
  lines=['# '+m+' A30 Eye candidates\n']
  for c in out['candidates']:lines+=['Key '+json.dumps(c['key'])+'; exact independent reencryption passed.\n','```text\n'+'\n'.join(''.join(ABC[a]for a in b)for b in c['plaintext'])+'\n```\n']
  if not out['legal']:lines+=['No legal key or admitted text.\n']
  (R/f'{m}_EYE_CANDIDATES.md').write_text('\n'.join(lines))
  rows.append(dict(model=m,label='EYE_CANDIDATE'if out['legal']else'EYE_EMPTY',legal=out['legal'],distinct_texts=len({digest(c['plaintext'])for c in out['candidates']}),parent_run=True,null_counts=[x['legal']for x in outputs],parent_recount=audit,null_recounts=audits,body_max_depths=audit['body_max_depths'],null_body_max_depths=[x['body_max_depths']for x in audits],output_sha256=sha(G/'outputs'/f'{name}.json')))
  write(R/'EYE_RESULTS.json',dict(rows=rows));clock('stage2_eye_'+m+'_checkpoint',label=rows[-1]['label'])
 clock('stage2_eye_checkpoint')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['ports','setup','pilot','gate','freeze_eye','eye']);a=p.parse_args()
 if a.mode in ['pilot','gate']:campaign(a.mode.upper())
 else:globals()[a.mode]()
