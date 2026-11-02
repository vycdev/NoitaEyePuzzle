"""Commit/push guarded Stage5; every production Eye call has an intent guard."""
from m62d948_common import *
from m62d948_models import *
from m62d948_search import solve,compare
from m62d948_nulls import null904
from jlp948_stage_g import run
import subprocess
EXPECTED='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
RAW='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'

def freeze():
 checkpoint('stage5_before_freeze_no_eye_access')
 passed=[r['model'] for r in read(R/'GATE_RESULTS.json')['rows'] if r['label']=='GATE_PASSES'];rows=[dict(model=m,null_seeds=list(range(948900000+4*j,948900004+4*j))) for j,m in enumerate(passed)]
 doc='''# Marathon62 one-shot Eye contract\n\nFrozen after fresh owner gates, before any Eye access. Only listed passing machines run, each with its unchanged gate model,60,507 whole keys,A27v3,120s native cap,10000 legal-candidate buffer,one worker,T-only ranking and numeric-key ties. Every call receives independent full-domain recount; all admitted keys physically re-encrypt exactly. All four nonidentity904/759 detector-protected Eye-parent nulls per model are certified before any search. Null seeds are948900000+4j+i. Exactly four null calls and one parent call per passing machine. Any null admission is NULL_ACCEPTS; any cap is INCOMPLETE. Quote every admitted parent key and all nine texts, inspect language, and stop all remaining work immediately for readable Eye text. A v3 admission can be salad.\n\nUse the cached authenticated933 framed array read-only,expected SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. If its ignored cache is absent in this clone, restore the EXACT933 array with a NEW owned adapter from local authenticated data/derived/messages.json,raw SHAb91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08: fixed east1,west1,east2,west2,east3,west3,east4,west4,east5 order,drop c0,unchanged lengths98,102,117,101,136,123,118,119,113. Require byte-identical framed SHA before any search. Never rerun/write933's historical adapter,read another clone or refetch target data. Intent guard precedes access; no second restore or source read after interruption.\n\nThe synthetic null wrapper adds the known18 planted copy pairs to its mask. Eye nulls use the original938/943 detector-only904/759 law,with no synthetic coordinates. This distinction is explicit and frozen. Decoder input is only model plus ciphertext. No map pruning, opening crib,free naming,extra body phase or threshold tuning. The budget remains15 summed machine minutes for Stage 1, within the step 3.5-hour cap.\n\n'''
 for row in rows:doc+=f'- {row["model"]}: GATE_M62_{row["model"]}.md; null seeds {row["null_seeds"]}.\n'
 (R/'EYE_RUN948_D.md').write_text(doc)
 pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m62d948_*'))}
 for name in ['EYE_RUN948_D.md','GATE_FREEZE.json','GATE_RESULTS.json','GATE_RECOUNTS.json','GATE_EQUIVALENCE_CERTIFICATES.json','GATE_INPUT_COMMITMENT.json']+[f'GATE_M62_{m}.md' for m in passed]:pins[str((R/name).relative_to(ROOT))]=sha(R/name)
 pins['results/small_key_longjob_20261102/READABILITY_V3.md']=sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')
 write(R/'EYE_FREEZE.json',dict(rows=rows,pins=pins,binaries={p.name:sha(p) for p in G.glob('*.dylib')},lm_sha256=sha(G/'lm27.npy'),before_eye_access=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 checkpoint('stage5_freeze_written_no_eye_access',models=passed)

def committed():
 fr=read(R/'EYE_FREEZE.json')
 for p,h in fr['pins'].items():
  assert sha(ROOT/p)==h,('changed pin',p)
  assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p])).hexdigest()==h,('not committed',p)
 for name,h in fr['binaries'].items():assert sha(G/name)==h
 assert sha(G/'lm27.npy')==fr['lm_sha256']
 p='results/joint_labelprop_20261102/M62D/EYE_FREEZE.json';assert subprocess.check_output(['git','show','HEAD:'+p])==(ROOT/p).read_bytes()
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 return fr,commit

def prepare():
 checkpoint('stage5_before_verified_input_access');fr,commit=committed();assert not (R/'EYE_ACCESS_RECEIPT.json').exists(),'ONE_SHOT_INPUT'
 write(R/'EYE_ACCESS_RECEIPT.json',dict(committed_and_pushed_freeze=commit,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),expected_framed_sha256=EXPECTED,first_access_intent=True))
 cached=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 if cached.exists():
  data=cached.read_bytes();assert hashlib.sha256(data).hexdigest()==EXPECTED;parent=json.loads(data)['ciphertext'];restored=False;raw_reads=0
 else:
  raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==RAW
  records=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];parent=[records[n]['values'][1:] for n in names];restored=True;raw_reads=1
 write(G/'EYE_INPUT.json',dict(ciphertext=parent));assert sha(G/'EYE_INPUT.json')==EXPECTED,'933_RESTORE_HASH_MISMATCH'
 validate_framing(parent);assert all(type(x) is int and 0<=x<83 for body in parent for x in body);assert len(set(flatten(parent)))==83;assert all(a!=b for body in parent for a,b in zip(body,body[1:]))
 write(R/'EYE_INPUT_RECEIPT.json',dict(restored_in_own_paths=restored,raw_reads=raw_reads,original_framed_sha256=EXPECTED,exact_adapter_and_framing_replay=True,packet_bytes=(G/'EYE_INPUT.json').stat().st_size))
 plans=[]
 for row in fr['rows']:
  m=row['model'];certs=[];children=[]
  for seed in row['null_seeds']:
   child,cert=null904(parent,seed);certs.append(cert)
   if child is None:break
   children.append(child)
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all_before_any_search=True,detector_only_original_938_943_mask=True))
  if len(children)!=4:plans.append(dict(model=m,blocked=True));continue
  for label,cipher in [('PARENT',parent)]+[(f'NULL{i}',x) for i,x in enumerate(children)]:write(G/'inputs'/f'EYE_{m}_{label}.json',dict(model=m,ciphertext=cipher))
  plans.append(dict(model=m,blocked=False))
 write(R/'EYE_PLANS.json',dict(rows=plans,commit=commit));checkpoint('stage5_all_actual_nulls_certified_before_any_search')

def one(m):
 checkpoint('stage5_before_single_model',model=m);committed();plans=read(R/'EYE_PLANS.json');plan=next(r for r in plans['rows'] if r['model']==m)
 assert not plan['blocked'];guard=R/f'EYE_{m}_STARTED.json';assert not guard.exists(),'ONE_SHOT_MODEL';write(guard,dict(model=m,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 outputs={};seals=[]
 for label in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
  name=f'EYE_{m}_{label}';target=G/'outputs'/f'{name}.json';assert not target.exists();o=solve(read(G/'inputs'/f'{name}.json'));write(target,o);outputs[label]=o;seals.append(dict(input_label=label,sha256=sha(target)))
 write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals,before_interpretation=True))
 audits=[]
 for label,o in outputs.items():audits.append(dict(input_label=label,**compare(read(G/'inputs'/f'EYE_{m}_{label}.json'),o)))
 parent=outputs['PARENT'];nulls=[outputs[f'NULL{i}'] for i in range(4)];caps=sum(o['status']!='EXHAUSTIVE' for o in outputs.values());admitted=len(parent['accepted_indices'])
 label='INCOMPLETE' if caps else 'NULL_ACCEPTS' if any(n['accepted_indices'] for n in nulls) else 'EYE_CANDIDATE' if admitted else 'EYE_EMPTY'
 lines=[f'# {m} admitted Eye keys\n']
 for idx in parent['accepted_indices']:
  c=parent['candidates'][idx];lines += [f'Key: {c["key"]}; exact physical re-encryption independently passed.\n','```text\n'+'\n'.join(text_packet(c['plaintext']))+'\n```\n']
 if not admitted:lines+=['No admitted key or candidate text exists.\n']
 (R/f'EYE_{m}_CANDIDATES.md').write_text('\n'.join(lines))
 result=dict(model=m,label=label,legal=parent['legal'],admitted=admitted,null_legal=[n['legal'] for n in nulls],null_admitted=[len(n['accepted_indices']) for n in nulls],caps=caps,production_calls=5,parent_searches=1,independent_recounts=audits)
 write(R/f'EYE_{m}_RESULT.json',result);checkpoint('stage5_model_complete',model=m,label=label,legal=parent['legal'],admitted=admitted)
 print(canon(result),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='one':one(sys.argv[2])
 else:globals()[sys.argv[1]]()
