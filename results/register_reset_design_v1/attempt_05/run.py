"""Frozen 25-cell natural-text, known-key encoder feasibility gate; no Eye input."""
from __future__ import annotations
import hashlib, importlib.util, json, sys, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve()
OUT=HERE.parent
AKI_REL='scripts/aki_25cell_source_screen.py'
HELPER_REL='scripts/aki_substitution_calibration_v3.py'
AKI_SHA='cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'
HELPER_SHA='532ac85c06582cfdf6dc63fe549da4de7517170736c504abbf865ee98ce7ef62'
MANIFEST_REL='data/reference_texts/kalevala_manifest.json'
MANIFEST_SHA='6b76f4f0c4193b28683bb2e35b9de187d2a81c87df04589acc4fbfaa1b51f9ee'
SOURCES={
 'English':{'path':'data/reference_texts/kalevala_english_pg5186.txt','sha256':'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017','alphabet':'ABCDEFGHIKLMNOPQRSTUVWXYZ'},
 'Finnish':{'path':'data/reference_texts/kalevala_finnish_pg7000.txt','sha256':'23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631','alphabet':'ABCDEFGHIJKLMNOPQRSTUV'+chr(0xc5)+chr(0xc4)+chr(0xd6)}}
LENGTHS=(98,102,117,101,136,123,118,119)
PHASES=(0,1,2,0,1,2,0,1)
DOMAIN=tuple(range(83)); TOTAL_CAP=60.0
KEY_RULE='same fixed reversed-alphabet bijection per independently reset body'

def sha(b): return hashlib.sha256(b).hexdigest()
def load(rel,digest,name):
 p=ROOT/rel
 if sha(p.read_bytes())!=digest: raise RuntimeError('pinned source changed: '+rel)
 sp=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def freeze():
 if (OUT/'STARTED.json').exists() or (OUT/'result.json').exists(): raise RuntimeError('frozen attempt already exists')
 marker={'schema':'register-reset-design-v1','status':'STARTED','driver_sha256':sha(HERE.read_bytes()),
  'aki_source_sha256':AKI_SHA,'helper_source_sha256':HELPER_SHA,'manifest_sha256':MANIFEST_SHA,
  'sources':SOURCES,'body_lengths':list(LENGTHS),'total_events':sum(LENGTHS),
  'target_rule':'normalize using pinned helper per source; split=floor(4*normalized_length/5); take exactly normalized[split:split+914], then partition consecutively by body_lengths',
  'normalization':'pinned helper normalize_public: UTF-8 BOM decode, pinned Gutenberg inner-text extraction, NFC-uppercase-NFC, retain exact existing 25-character language alphabet',
  'input_domain':list(DOMAIN),'phase_schedule':list(PHASES),'key_rule':KEY_RULE,
  'coverage_gate':'precompute distinct plaintext characters per body; under a bijection, body output identity coverage 25 is possible iff that body contains all 25 alphabet characters. Report actual encoded identity coverage separately.',
  'encoder':'deterministic beam width 64: at each character expand every retained register state with values ascending 0..82, retain transitions emitting the desired key identity at the phase tap, deduplicate states by first path, then retain first 64 ordered by (last value,state); reset to identity state at each body; no resampling or alternate windows',
  'beam_width':64,'total_encoder_deadline_seconds':TOTAL_CAP,'scope':'Known-key synthetic feasibility only. Public text targets are not Eye input. No unknown-key recovery or actual input access.'}
 (OUT/'STARTED.json').write_text(json.dumps(marker,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print('FROZEN '+marker['driver_sha256'])

def run():
 started=json.loads((OUT/'STARTED.json').read_text(encoding='utf-8'))
 if started.get('status')!='STARTED' or started.get('driver_sha256')!=sha(HERE.read_bytes()): raise RuntimeError('STARTED/source mismatch')
 for rel,d in ((AKI_REL,AKI_SHA),(HELPER_REL,HELPER_SHA),(MANIFEST_REL,MANIFEST_SHA)):
  if sha((ROOT/rel).read_bytes())!=d: raise RuntimeError('pinned identity mismatch '+rel)
 aki=load(AKI_REL,AKI_SHA,'aki_gate'); helper=load(HELPER_REL,HELPER_SHA,'helper_gate')
 deadline=time.monotonic()+TOTAL_CAP; results=[]
 for lang,spec in SOURCES.items():
  raw=(ROOT/spec['path']).read_bytes()
  if sha(raw)!=spec['sha256']: raise RuntimeError('source hash mismatch '+lang)
  norm=helper.normalize_public(raw,spec['alphabet'],aki)
  split=(len(norm)*4)//5; target=norm[split:split+sum(LENGTHS)]
  case={'language':lang,'source_sha256':sha(raw),'normalized_length':len(norm),'training_prefix_length':split,
        'target_start':split,'target_end':split+len(target),'target_length':len(target),
        'body_results':[],'target_has_exact_length':len(target)==sum(LENGTHS)}
  if len(target)!=sum(LENGTHS): case.update(status='INFEASIBLE_TARGET_TOO_SHORT'); results.append(case); continue
  bodies=[]; pos=0
  for n in LENGTHS: bodies.append(target[pos:pos+n]); pos+=n
  alpha=spec['alphabet']; key=tuple(reversed(alpha)); inv={c:i for i,c in enumerate(key)}
  union=set(); encvals=[]; encids=[]; timed_out=False; failed=None
  for bi,(plain,phase) in enumerate(zip(bodies,PHASES)):
   chars=sorted(set(plain)); possible=len(chars)==25
   beam={tuple(range(25)):()}; body_failed=None; timed_out=False
   for event,want_char in enumerate(plain):
    if time.monotonic()>=deadline: timed_out=True; break
    wanted=inv[want_char]; tap=18 if (event+phase)%3==1 else 2; nxt_states={}
    for state,path in beam.items():
     for value in DOMAIN:
      a,b,c=aki.digits_of_value(value)
      nxt=aki.apply_by_permutation(aki.apply_by_permutation(aki.apply_by_permutation(state,a),b),c)
      if nxt[tap]==wanted and nxt not in nxt_states: nxt_states[nxt]=path+(value,)
      if time.monotonic()>=deadline: timed_out=True; break
     if timed_out: break
    if timed_out: break
    if not nxt_states: body_failed={'event':event,'character':want_char,'reason':'no retained transition in fixed domain 0..82 and beam width 64'}; break
    beam=dict(sorted(nxt_states.items(),key=lambda item:(item[1][-1],item[0]))[:64])
   vals=[]; ids=[]
   if not timed_out and not body_failed:
    vals=list(next(iter(sorted(beam.items(),key=lambda item:(item[1][-1],item[0]))))[1])
    ids,taps=aki.label_tape(vals,phase)
    ids=list(ids)
   union.update(ids)
   case['body_results'].append({'body_index':bi,'length':len(plain),'phase':phase,'distinct_plaintext_characters':len(chars),
      'plaintext_characters':chars,'bijective_25_identity_coverage_possible':possible,
      'encoded_events':len(vals),'distinct_emitted_register_identities':len(set(ids)),
      'emitted_register_identities':sorted(set(ids)),'status':'UNKNOWN_TIME_CAP' if timed_out else ('INFEASIBLE_NO_TRANSITION' if body_failed else 'ENCODED'),
      'failure':body_failed})
   encvals.append(vals); encids.append(ids)
   if timed_out or body_failed:
    failed=body_failed; break
  case['combined_distinct_emitted_register_identities']=len(union)
  case['combined_emitted_register_identities']=sorted(union)
  case['combined_25_identity_coverage']=len(union)==25
  case['status']='UNKNOWN_TIME_CAP' if timed_out else ('INFEASIBLE_NO_TRANSITION' if failed else ('PASS_ENCODER_25_OF_25' if len(union)==25 else 'ENCODED_BUT_COVERAGE_BELOW_25'))
  case['key_characters']=list(key)
  if case['status']=='PASS_ENCODER_25_OF_25':
   # Save chosen values only after complete replay, for later independent audit.
   for plain,phase,values,ids in zip(bodies,PHASES,encvals,encids):
    replay,_=aki.simulate(tuple(range(25)),values,phase)
    assert list(replay)==ids and ''.join(key[x] for x in replay)==plain and len(values)==len(plain)
   case['literal_replay']='PASS'; case['values_by_body']=encvals
  results.append(case)
  if time.monotonic()>=deadline: break
 status='COMPLETE' if len(results)==2 and all(x['status']!='UNKNOWN_TIME_CAP' for x in results) else 'UNKNOWN_TIME_CAP'
 result={'schema':'register-reset-design-result-v1','status':status,'started_sha256':sha((OUT/'STARTED.json').read_bytes()),
  'driver_sha256':sha(HERE.read_bytes()),'domain':[0,82],'body_lengths':list(LENGTHS),'phase_schedule':list(PHASES),
  'total_cap_seconds':TOTAL_CAP,'elapsed_seconds':round(TOTAL_CAP-(deadline-time.monotonic()),6),
  'languages':results,'unknown_key_recovery_started':False,'actual_input_access':False}
 (OUT/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':status,'languages':[{k:v.get(k) for k in ('language','status','combined_distinct_emitted_register_identities','combined_25_identity_coverage')} for v in results]},ensure_ascii=False))

if __name__=='__main__':
 if sys.argv[1:]==['freeze']: freeze()
 elif sys.argv[1:]==['run']: run()
 else: raise SystemExit('use freeze or run')


