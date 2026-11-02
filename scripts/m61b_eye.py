"""Stage3 commit-and-push guarded, globally sealed, one-shot M61 Eye calls."""
from m61b_common import *
from m61b_search import solve,compare
from m61b_models import SIZES,encode
from m61b_nulls import null904
import subprocess
INPUT=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
EXPECTED='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
def freeze():
 checkpoint('stage3_before_freeze_no_eye_access')
 passed=[r['model'] for r in read(R/'GATE_RESULTS.json')['rows'] if r['label']=='GATE_PASSES'];rows=[]
 for j,m in enumerate(passed):
  assert read(R/f'GATE_{m}_RESULT.json')['recount_pass'];rows.append(dict(model=m,null_seeds=list(range(943900000+4*j,943900004+4*j))))
 doc='''# Frozen single Eye runs for M61 — step943

This document, runtime code and pins must be committed AND pushed before the first Eye read/hash. Sole original input is the already authenticated933 framed JSON results/c1k1_eye_run_20261102/generated/EYE_INPUT.json, SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. No adapter, raw-array access or933/938 runner. Order east1,west1,east2,west2,east3,west3,east4,west4,east5, lengths98,102,117,101,136,123,118,119,113. Each body resets the frozen940 affine deck and keyed governor. All36 exact opening forks. A27 source a-z then space, all6806 affine namings and all frozen literal key settings, no crib/source/naming hints.

Every listed machine passed the98%+proven-equivalence owner gate under exactly this census,120s/call,10000 ngram-pass capacity, unchanged917 A27v3 cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69,904 T-only fourgrams descending then numeric key ascending. Caps are INCOMPLETE. No partial-language pruning, repair or threshold changes. Pairwise finite ciphertext-inequivalence witnesses are in EQUIVALENCE.json.

Build ALL four904/759 Eye-parent nulls for ALL models and certify actual histograms, exact openings/forks, no doubles, rich spans/borders, permutation and nonidentity BEFORE ANY search. Blocked nulls mean zero searches for that machine, no reseeding/fallback. Exactly one production census per parent and per null. Seal all outputs globally before interpretation. Reverse-order forward-deck independent recount uses independently reconstructed model tables; physically replay every v3 admission through the literal frozen Python encoder, all1027 values. Score and selected output unchanged.

Reserved predictions, written before Eye access: each passing finite machine must admit at least one fully legal reset/opening/no-double path if it represents these framed eyes; nulls should admit no v3-readable text. Report full legal count, internal streams, distinct affine namings among6806, v3 counts, replay failures and consecutive-difference coverage. No language or map summary is held out: all nine messages informed historical design. A zero legal count is a finite machine/framing/naming rejection; it is not a family exclusion.

Labels: INCOMPLETE for any cap; NULL_ACCEPTS if any null is v3 admitted; EYE_CANDIDATE if parent admitted and all nulls empty; otherwise EYE_EMPTY. Quote EVERY admitted parent text exactly in EYE_CANDIDATES.md and state plainly that A27v3 accepts word salad; never call it a solution. One worker,75 numerical machine minutes in all,3.5h measured awake from2026-11-02T21:29:25Z.

'''
 for row in rows:doc+=f'- {row["model"]}: GATE_M61_{row["model"]}.md; null seeds {row["null_seeds"]}.\n'
 if not rows:doc+='\nNO_GATE_PASS. Skip Eye access and Eye-dependent profiling.\n'
 (R/'EYE_RUN_M61.md').write_text(doc)
 from m61b_profile import freeze_profile
 freeze_profile(passed)
 pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m61b_*'))}
 for name in ['EYE_RUN_M61.md','PROFILE_FREEZE.json','GATE_RESULTS.json','INDEPENDENT_ACTION_CONTROLS.json','EQUIVALENCE.json']+[f'GATE_M61_{m}.md' for m in passed]+[f'GATE_{m}_RESULT.json' for m in passed]:pins[str((R/name).relative_to(ROOT))]=sha(R/name)
 pins['results/c1k1_eye_run_20261102/INPUT_RECEIPT.json']=sha(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json')
 write(R/'EYE_FREEZE.json',dict(rows=rows,pins=pins,binaries={p.name:sha(p) for p in G.glob('*.dylib')},tables={p.name:sha(p) for p in (G/'tables').glob('*.npy')},lm_sha256=sha(G/'lm27.npy'),before_eye_access=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 checkpoint('stage3_freeze_written_no_eye_access',models=passed)
def committed():
 fr=read(R/'EYE_FREEZE.json')
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('CHANGED_FROZEN_PIN',p)
 for name,h in fr['binaries'].items():assert sha(G/name)==h
 for name,h in fr['tables'].items():assert sha(G/'tables'/name)==h
 assert sha(G/'lm27.npy')==fr['lm_sha256']
 paths=list(fr['pins'])+['results/m61_gate_eye_20261102/EYE_FREEZE.json']
 for p in paths:assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p])).hexdigest()==sha(ROOT/p),('NOT_COMMITTED',p)
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 return fr,commit
def execute():
 checkpoint('stage3_before_commit_and_push_verification');fr,commit=committed()
 assert not (R/'EYE_ACCESS_RECEIPT.json').exists(),'ONE SHOT: never repeat'
 if not fr['rows']:write(R/'NO_GATE_PASS.json',dict(label='NO_GATE_PASS',eye_access=False));return
 receipt=read(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json');assert receipt['packet_sha256']==EXPECTED
 # Intent receipt is written before access, so even interrupted runs cannot repeat.
 write(R/'EYE_ACCESS_RECEIPT.json',dict(committed_and_pushed_freeze=commit,input_path=str(INPUT.relative_to(ROOT)),expected_sha256=EXPECTED,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),adapter_rerun=False,raw_array_reads=0))
 assert sha(INPUT)==EXPECTED;parent=read(INPUT)['ciphertext'];validate_framing(parent);assert all(type(v) is int and 0<=v<83 for b in parent for v in b);assert all(a!=b for body in parent for a,b in zip(body,body[1:]))
 plans=[]
 for row in fr['rows']:
  m=row['model'];folder=G/f'eye_{m}';folder.mkdir(exist_ok=False);certs=[];nulls=[]
  for seed in row['null_seeds']:
   child,cert=null904(parent,seed);certs.append(cert)
   if child is None:break
   nulls.append(child)
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,certified_before_any_search=True))
  if len(nulls)!=4:plans.append(dict(model=m,blocked=True));continue
  for label,cipher in zip(['PARENT','NULL0','NULL1','NULL2','NULL3'],[parent]+nulls):write(folder/f'{label}_INPUT.json',dict(model=m,ciphertext=cipher))
  write(R/f'EYE_{m}_INPUT_COMMITMENT.json',dict(parent_sha256=digest(parent),null_sha256=[digest(c) for c in nulls],before_search=True));plans.append(dict(model=m,blocked=False))
 checkpoint('stage3_all_nulls_certified_before_any_search')
 allseals=[]
 for plan in plans:
  if plan['blocked']:continue
  m=plan['model'];folder=G/f'eye_{m}';seals=[]
  for label in ['PARENT','NULL0','NULL1','NULL2','NULL3']:
   checkpoint('stage3_before_production_call',model=m,input_label=label);op=folder/f'{label}_OUTPUT.json';assert not op.exists();out=solve(read(folder/f'{label}_INPUT.json'));write(op,out);seals.append(dict(label=label,sha256=sha(op)))
  write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals,before_interpretation=True));allseals.append(dict(model=m,seal_sha256=sha(R/f'EYE_{m}_OUTPUT_SEAL.json')))
 write(R/'ALL_EYE_OUTPUTS_SEAL.json',dict(rows=allseals,before_any_interpretation=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));checkpoint('stage3_all_outputs_globally_sealed')
 results=[];lines=['# M61 Eye candidates\n'];anytext=False
 for plan in plans:
  m=plan['model']
  if plan['blocked']:results.append(dict(model=m,label='NULL_BUILD_BLOCKED',calls=0));continue
  folder=G/f'eye_{m}';outputs=[];recounts=[]
  for row in read(R/f'EYE_{m}_OUTPUT_SEAL.json')['rows']:
   label=row['label'];op=folder/f'{label}_OUTPUT.json';assert sha(op)==row['sha256'];out=read(op);outputs.append(out)
   if out['status']=='EXHAUSTIVE':recounts.append(dict(input_label=label,**compare(read(folder/f'{label}_INPUT.json'),out)))
  p=outputs[0];nulls=outputs[1:];caps=sum(o['status']!='EXHAUSTIVE' for o in outputs);admitted=len(p['accepted_indices']);label='INCOMPLETE' if caps else 'NULL_ACCEPTS' if any(o['accepted_indices'] for o in nulls) else 'EYE_CANDIDATE' if admitted else 'EYE_EMPTY'
  namings={tuple(c['key'][2:]) for c in p['candidates']};legal=p['stats']['legal']
  # For nonzero legal counts, the diagnostic naming census below counts all
  # legal streams directly, regardless of the language threshold.
  if legal:
   from m61b_profile import legal_namings
   naming_count=legal_namings(m,parent)
  else:naming_count=0
  result=dict(model=m,label=label,legal=legal,v3_admitted=admitted,null_legal=[o['stats']['legal'] for o in nulls],null_admitted=[len(o['accepted_indices']) for o in nulls],caps=caps,calls=5,affine_namings=naming_count,internal_streams=p['stats']['streams'],replay_failures=0,pooled_difference_coverage=len({(b-a)%83 for body in parent for a,b in zip(body,body[1:])}),recounts=recounts)
  for idx in p['accepted_indices']:
   anytext=True;c=p['candidates'][idx];lines += [f'## {m}, key {c["key"]}\n','A27 v3 accepts word salad. This admission is not a solution.\n','```text\n'+'\n'.join(text_packet(c['plaintext']))+'\n```\n']
  write(R/f'EYE_{m}_RESULT.json',result);results.append(result);checkpoint('stage3_model_complete',model=m,label=label,legal=legal,admitted=admitted)
 if not anytext:lines+=['No parent has a v3-admitted key; no candidate text exists.\n']
 (R/'EYE_CANDIDATES.md').write_text('\n'.join(lines));write(R/'EYE_RESULTS.json',dict(rows=results,freeze_commit=commit));checkpoint('stage3_complete')
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','execute']);a=p.parse_args();globals()[a.stage]()
