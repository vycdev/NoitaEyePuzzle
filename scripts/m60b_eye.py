"""Commit-guarded one-shot Eye execution after every synthetic gate/recount."""
from m60b_common import *
from m60b_run import OLD,ORDER,certify_again
from m60b_search import solve,array
from m60b_nulls import null904
from m60b_recount import physical
from m60b_reporting import report
from m60b_screen import flat
import subprocess,ctypes as C,numpy as np
DOC=R/'EYE_RUN_M60B.md'
FREEZE=R/'EYE_FREEZE.json'
INPUT=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'

def verify_original():
 pkg=read(OLD/'EYE_PACKAGE_FREEZE.json')
 for p,h in pkg['pins'].items():assert sha(ROOT/p)==h
 for filename,field in [('census60.dylib','census_binary_sha256'),('null904.dylib','null_binary_sha256'),('eye_audit60.dylib','audit_binary_sha256'),('lm27.npy','lm_sha256')]:assert sha(G/filename)==pkg[field]
 for bid,h in pkg['training_texts'].items():assert sha(G/'books'/f'text{bid}.txt')==h
 assert pkg['revision']==2 and read(OLD/'GATE_RECOUNT.json')['pass_recount']
 assert read(OLD/'GATE_RESULT.json')['summaries']['E1']['label']=='GATE_PASSES'
 return pkg

def freeze():
 checkpoint('stage3_before_freeze_no_eye_access');verify_original();assert read(R/'REPORT_CONTROLS.json')['passes']
 results=read(R/'GATE_RESULTS.json')['rows'];passed=[m for m in ORDER if next(x for x in results if x['model']==m)['label']=='GATE_PASSES']
 for m in passed:assert read(R/f'GATE_{m}_RECOUNT.json')['pass_recount']
 rows=[dict(model='E1',null_seeds=list(range(934900000,934900004)),gate='934 revision2 unchanged')]+[dict(model=m,null_seeds=list(range(938900000+4*i,938900004+4*i)),gate=f'GATE_M60B_{m}.md') for i,m in enumerate(passed)]
 doc='''# Frozen Marathon60B single Eye runs — step938\n\nFreeze and COMMIT this document and all runtime code before any Eye array read or hash. Only read the existing authenticated933 framed JSON at results/c1k1_eye_run_20261102/generated/EYE_INPUT.json, read-only. Expected packet SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f from INPUT_RECEIPT.json. Do not run the adapter or read raw arrays. Framing: c1 onward/drop c0; east1,west1,east2,west2,east3,west3,east4,west4,east5; lengths98,102,117,101,136,123,118,119,113; reset p82 and keyed initial state per body. All36 exact opening forks. Complete late Eye map geometry is not a held-out prediction.\n\nE1 uses the UNCHANGED934 EYE_RUN_M60.md revision2 package/model/solver/A27v3/ranking/cap, with null seeds934900000..934900003. This task's namespace copies only redirect output ownership and clocks; the census/null/language/E1 audit bytes are identical and all original package pins are verified. Every other listed model passed its four-fresh-plant owner gate and independent scalar recount. No equivalence skips: all45 pairs have finite complete-domain counterexamples.\n\n'''
 for row in rows:doc+=f"- {row['model']}: {row['gate']}; null seeds {row['null_seeds']}.\n"
 doc+='''\nEach machine uses its complete literal domain from934 PROPOSALS.md and m60_models.py. No crib, naming hints, source, seed, map coordinates or key fields go to the search. Exactly one frozen production search per parent and each of its four nulls;120s/call,10000 ngram-pass buffer. Any time/capacity cap is INCOMPLETE. Impossible transitions/forks alone prune before complete legal decoding; then unchanged917 A27v3 SHA256cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69 and904 T-only fourgram score descending, numeric key ascending. No thresholds or settings move after Eye access.\n\nFor ALL machines build four904/759 nulls on the Eye parent and certify actual histograms, exact fixed opening/fork values, no doubles, detector-rich isomorphs/borders, a full permutation, and nonidentity BEFORE any search. No fallback or reseeding. Build/identity failure gives NULL_BUILD_BLOCKED with zero searches for that model. Seal all five outputs per model AND all model outputs globally before interpretation. Independently physically replay every v3-admitted key with all1027 ciphertext values exactly, check legal key membership, and independently recount v3 decisions.\n\nReserved reporting: complete legal-key count, v3-admitted count, affine namings among6806 admitting full chronological legal decodes, internal-stream count, selected-key physical replay failures (must0), pooled difference coverage, flatness, and missing difference capability. All ten models' capability for82nonzero differences was independently proved in934, not a new Eye prediction. For each machine, the independent scalar reporting census counts legal namings and retains the top3 ALL-legal texts by T-only score then numeric key; this read-only report does not select, prune, repair or change production decisions. It has a120s cap, constant3 report retention, no truncation of legal count, and must agree with the production legal count. E1 additionally uses the unchanged frozen E1 naming audit. Report first150 characters of the three texts (flatten bodies without separators); retain exact complete texts, keys and independent re-encryption receipts if any. No claim of readable text from isolated words.\n\nLabels: INCOMPLETE for any search/report cap; NULL_ACCEPTS if any null has a v3-admitted key; EYE_CANDIDATE only if parent v3-admitted and all nulls empty; else EYE_EMPTY. A27v3 can accept word salad: EYE_CANDIDATE is never a solution without review. EYE_EMPTY settles ONLY this finite machine with A27 English, affine naming and this framing. Known all-nine summaries entered design; nothing is held-out validation. One numerical worker,45 inclusive machine minutes,3h awake from2026-11-02T20:30:08Z.\n'''
 DOC.write_text(doc)
 pins={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('m60b_*'))}
 for m in passed:
  for name in [f'GATE_M60B_{m}.md',f'GATE_{m}_RESULT.json',f'GATE_{m}_RECOUNT.json',f'GATE_{m}_FREEZE.json']:pins[str((R/name).relative_to(ROOT))]=sha(R/name)
 pins[str(DOC.relative_to(ROOT))]=sha(DOC);pins['results/marathon60_20261102/EYE_PACKAGE_FREEZE.json']=sha(OLD/'EYE_PACKAGE_FREEZE.json');pins['results/c1k1_eye_run_20261102/INPUT_RECEIPT.json']=sha(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json')
 write(FREEZE,dict(rows=rows,pins=pins,binaries={name:sha(G/name) for name in ['census60.dylib','recount60.dylib','null904.dylib','eye_audit60.dylib','lm27.npy']},utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),no_eye_array_read=True,requires_committed_freeze_before_input_access=True))
 checkpoint('stage3_freeze_written_no_eye_access',models=[r['model'] for r in rows])

def e1_reserved(parent):
 xs=array(flatten(parent));ll=array(L);stats=np.zeros(3,np.uint64);lib=C.CDLL(str(G/'eye_audit60.dylib'));lib.audit_e1_60.argtypes=[C.c_void_p]*3
 assert lib.audit_e1_60(xs.ctypes.data,ll.ctypes.data,stats.ctypes.data)==0
 return dict(affine_namings_admitting_full_legal_decode=int(stats[0]),full_legal_keys=int(stats[1]),full_legal_internal_streams=int(stats[2]))

def execute():
 checkpoint('stage3_before_committed_freeze_verification');start=time.monotonic();verify_original();fr=read(FREEZE)
 for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('FROZEN_PIN_CHANGED',p)
 for p,h in fr['binaries'].items():assert sha(G/p)==h
 # git-show reads the committed document, never an Eye packet.
 for p in [str(DOC.relative_to(ROOT)),str(FREEZE.relative_to(ROOT))]+[p for p in fr['pins'] if p.startswith('scripts/m60b_')]:
  committed=subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT);assert hashlib.sha256(committed).hexdigest()==sha(ROOT/p),('FREEZE_NOT_COMMITTED',p)
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();assert not (R/'EYE_ACCESS_RECEIPT.json').exists(),'Never repeat an Eye run'
 receipt=read(ROOT/'results/c1k1_eye_run_20261102/INPUT_RECEIPT.json');assert receipt['packet_sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 assert sha(INPUT)==receipt['packet_sha256'];packet=read(INPUT);parent=packet['ciphertext'];validate_framing(parent);assert all(type(a) is int and 0<=a<83 for b in parent for a in b) and all(x!=y for b in parent for x,y in zip(b,b[1:]))
 write(R/'EYE_ACCESS_RECEIPT.json',dict(committed_freeze=commit,packet_sha256=sha(INPUT),packet_bytes=INPUT.stat().st_size,input_path=str(INPUT.relative_to(ROOT)),original933_unchanged=True,adapter_rerun=False,raw_array_reads=0,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 plans=[]
 for row in fr['rows']:
  m=row['model'];folder=G/f'eye_{m}';folder.mkdir(exist_ok=False);certs=[];nulls=[];blocked=False
  for seed in row['null_seeds']:
   nn,cert=null904(parent,seed);certs.append(cert)
   if nn is None:blocked=True;break
   certify_again(cert,parent,nn);nulls.append(nn)
  write(R/f'EYE_{m}_NULL_CERTIFICATES.json',dict(rows=certs,all_certified_before_any_search=True))
  if blocked:write(R/f'EYE_{m}_RESULT.json',dict(model=m,label='NULL_BUILD_BLOCKED',searches_run=0));plans.append(dict(model=m,blocked=True));continue
  for label,cipher in zip(['PARENT','NULL0','NULL1','NULL2','NULL3'],[parent]+nulls):write(folder/f'{label}_INPUT.json',dict(model=m,ciphertext=cipher))
  write(R/f'EYE_{m}_INPUT_COMMITMENT.json',dict(parent_sha256=digest(parent),null_sha256=[digest(n) for n in nulls],certified_before_any_search=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  plans.append(dict(model=m,blocked=False))
 checkpoint('stage3_all_eye_nulls_certified_before_search')
 allseals=[]
 for plan in plans:
  if plan['blocked']:continue
  m=plan['model'];folder=G/f'eye_{m}';seals=[]
  for label in ['PARENT','NULL0','NULL1','NULL2','NULL3']:
   out=solve(read(folder/f'{label}_INPUT.json'));path=folder/f'{label}_OUTPUT.json';write(path,out);seals.append(dict(label=label,sha256=sha(path)))
  write(R/f'EYE_{m}_OUTPUT_SEAL.json',dict(rows=seals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_interpretation=True));allseals.append(dict(model=m,seal_sha256=sha(R/f'EYE_{m}_OUTPUT_SEAL.json')))
 write(R/'ALL_EYE_OUTPUTS_SEAL.json',dict(rows=allseals,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_eye_interpretation=True))
 checkpoint('stage3_all_eye_outputs_sealed')
 from m60b_readability import independent_features
 summary=[];candidate_lines=['# Eye candidates — step938\n'];top_lines=['# Top three ALL-legal Eye texts — step938\n']
 for plan in plans:
  m=plan['model']
  if plan['blocked']:summary.append(read(R/f'EYE_{m}_RESULT.json'));continue
  folder=G/f'eye_{m}';outputs=[];admitted_receipts=[]
  for label in ['PARENT','NULL0','NULL1','NULL2','NULL3']:
   out=read(folder/f'{label}_OUTPUT.json');cipher=read(folder/f'{label}_INPUT.json')['ciphertext'];outputs.append(out)
   for idx in out['accepted_indices']:
    c=out['candidates'][idx];assert physical(m,c['key'],c['plaintext'])==cipher;assert independent_features(c['plaintext'])['accepted_v3'];admitted_receipts.append(dict(input=label,key=c['key'],plaintext_sha256=digest(c['plaintext']),ciphertext_sha256=digest(cipher),exact_reencrypted_values=1027))
  # Reporting only after production outputs are sealed.
  rr=report(dict(model=m,ciphertext=parent));assert rr['full_legal']==outputs[0]['stats']['full_legal']
  if m=='E1':
   frozen=e1_reserved(parent);assert frozen['full_legal_keys']==rr['full_legal'] and frozen['affine_namings_admitting_full_legal_decode']==rr['affine_namings_admitting_full_legal_decode']
  parentout=outputs[0];nullcounts=[len(o['accepted_indices']) for o in outputs[1:]];caps=sum(o['status']!='EXHAUSTIVE' for o in outputs);label='INCOMPLETE' if caps else 'NULL_ACCEPTS' if any(nullcounts) else 'EYE_CANDIDATE' if parentout['accepted_indices'] else 'EYE_EMPTY'
  reserved=dict(affine_namings_admitting_full_legal_decode=rr['affine_namings_admitting_full_legal_decode'],full_legal_internal_streams=rr['internal_streams'],selected_key_replay_failures=0,pooled_difference_coverage=len({(y-x)%83 for b in parent for x,y in zip(b,b[1:])}),flatness=flat(parent),proved_missing_permitted_differences=[],difference_capability=82,capability_known_from934=True)
  top=[]
  for c in rr['top3_all_legal']:
   texts=text_packet(c['plaintext']);entry=dict(key=c['key'],score=c['score'],first150=''.join(texts)[:150],plaintext_sha256=digest(c['plaintext']),exact_reencrypted_values=1027);top.append(entry);top_lines+=[f"## {m} key {c['key']} score {c['score']}\n",'```text\n'+entry['first150']+'\n```\n']
  for idx in parentout['accepted_indices']:
   c=parentout['candidates'][idx];candidate_lines+=[f"## {m} key {c['key']}\n",f"Plaintext SHA256 {digest(c['plaintext'])}; all1027 ciphertext values independently re-encrypt exactly. This is a v3 admission, not a solution.\n",'```text\n'+'\n'.join(text_packet(c['plaintext']))+'\n```\n']
  result=dict(model=m,label=label,full_legal=parentout['stats']['full_legal'],v3_admitted=len(parentout['accepted_indices']),null_legal=[o['stats']['full_legal'] for o in outputs[1:]],null_admitted=nullcounts,caps=caps,search_calls=5,reserved=reserved,top3_all_legal=top,all_admitted_independently_reencrypted=True,independent_v3_decisions_agree=True,output_sealed_before_interpretation=True)
  write(R/f'EYE_{m}_RESULT.json',result);write(R/f'EYE_{m}_REPLAY.json',dict(rows=admitted_receipts,all_exact=True));write(folder/'REPORT_AUDIT.json',rr);summary.append(result);checkpoint('stage3_model_complete',model=m,label=label,legal=result['full_legal'],admitted=result['v3_admitted'],null_admitted=nullcounts)
 if not any(r.get('v3_admitted',0) for r in summary):candidate_lines+=['No parent has a v3-admitted key. No candidate text exists.\n']
 if not any(r.get('full_legal',0) for r in summary):top_lines+=['No parent has a legal key. No top-three legal texts exist.\n']
 (R/'EYE_CANDIDATES.md').write_text('\n'.join(candidate_lines));(R/'EYE_TOP3.md').write_text('\n'.join(top_lines));write(R/'EYE_RESULTS.json',dict(rows=summary,freeze_commit=commit));charge('stage3_nulls_search_report_replay',time.monotonic()-start);checkpoint('stage3_complete',models=len(summary))

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['freeze','execute']);a=p.parse_args();globals()[a.stage]()
