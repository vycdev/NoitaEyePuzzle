"""Bounded deterministic body-start F83 mask/crib screen; standard library only.

No old modules, fitting, scores, source fetches, or header plaintext. See ASSUMPTIONS.
prepare does not open canonical ciphertext. run consumes the pinned preparation once.
"""
import argparse
import collections
import gzip
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import sys
import time
import unicodedata

MOD = 83
WORDS = ['LUMIKKI', 'KOLMISILMÄ', 'NOITA', 'SAMPO', 'KALEVALA',
         'VÄINÄMÖINEN', 'ILMARINEN', 'LOUHI']
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
LABELS = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
BODY_LENGTHS = [x - 16 for x in LENGTHS]
CANONICAL = 'data/derived/messages.json'
CANONICAL_PIN = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
FIXED = {
 'results/plaintext_alphabets_20261011/ALPHABETS.json': '1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json': 'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027',
 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json': 'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298',
 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json': '2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34',
 'results/sentence_case_opening_cribs_20261011/GUESSES.json': '1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10',
 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json': 'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820',
 'results/grimm_opening_cribs_20261011/RESULT.json': '47feabbdf0f2f3d0555901a69300423fa45bed4a92ea841efea7fa5263470ee1',
}
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json',
        'notes/CRIB_ATTACK_PLAN.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
        'notes/PLAINTEXT_ALPHABETS.md', 'notes/SOURCED_OPENING_CRIBS.md']
ASSUMPTIONS = {
 'family': 'Our exact fixed-book additive reversible F83 LFSR-mask model, no author or published-cipher equivalence claim.',
 'alphabet': 'All30 unchanged global ordered P83; canonical numeric ciphertext labels are P indices.',
 'book': 'C=stableunique(exact NFC uppercase lore word+P), same unchanged eight words; unsupported word or crib is ineligible.',
 'encoder': 'y_t=index_P(C[(index_P(p_t)+h_t) mod83]); h_t=sum(a_j*h_(t-j),j=1..d) mod83, d=1..5, a_d!=0.',
 'inverse': 'p_t=P[(index_C(P[y_t])-h_t) mod83]; h is autonomous, seed first d residues; all body lengths including0/1 are invertible.',
 'identification': 'Exact crib gives h_t=index_C(P[bodycipher_t])-index_P(crib_t). Earliest independent rows [h_(t-1)..h_(t-d)] identify all d taps. No unknown entries are filled.',
 'checks': 'All m-d recurrence equations and full mask forecast checked; require full rank and at least one nonbasis equation. Last-tap-zero is separate outside reversible degree. Minimal complete key requires degree0 and every smaller degree to contradict.',
 'framing': 'c0..c15 opaque literal metadata. c16 is body event0. Same complete book/taps/bodyseed resets unchanged for every one of9 bodies. No header text or carry inference.',
 'crib': 'Exact supplied literal text deduplicated across SOC38,GEN8,KOC288,CASE16,GRM186; every original packet/group/case/source origin retained. Each literal imposed separately on each anchor body. Capacity actual body length, no trim/repair/new prefix.',
 'key_equivalence': 'Exact P,C,degree,taps,seed,body framing identity only. Periodic state return<=10 labels a model alias after current checks, not old-result reuse. Same numeric taps/seed across different P,C not decoder aliases.',
 'minimality': 'Consistent rank gap or zero-last-tap lower degree blocks minimal-key claim. Static zero-mask degree0 is outside d1..5 and separately recorded. No finite-prefix period reduction.',
 'prior_scope': 'Earlier c1-opening negative results do not preclude c16 constraints.0 prior negative reuses. Shared9/5 body runs are reused evidence, not independent phrase confirmation. Rewound unrestricted seed/carried clock is the same family,0 extra attempt.',
 'interpretation': 'A CRIB_HIT is compatibility. Complete bodies require actual reading by root; computed flags remain unread. Ordinary from-text body reencryption and literal opaque-metadata full-record replay are separate.',
 'structural_limits': 'No universal no-adjacent-repeat, mod101, flatness, equal-plaintext or Noita-author claim. All9 previously exposed; no blindness.',
 'budget': 'Fixed actual-run wallclock cap2700 seconds measured from run start, checked between anchor residuals; remaining eligible d rows UNKNOWN_UNPROCESSED. No tuning/retry on actual data.',
}
FRESH = [
 ('P83-015','NOITA',[3],[8],'WELCOME TO THE WORLD. THIS BODY STARTS HERE.'),
 ('P83-016','VÄINÄMÖINEN',[5,1],[0,9],'HYVÄÄ PÄIVÄÄ, ETSIJÄ. VIESTI ALKAA TÄSTÄ.'),
 ('P83-025','KALEVALA',[2,0,81],[0,0,13],'WELCOME TO THE WORLD. Read 0123456789 carefully.'),
 ('P83-011','LOUHI',[0,4,0,2,1],[0,0,0,0,19],'HYVÄÄ PÄIVÄÄ, ETSIJÄ. HELLO, TRAVELLER! KEEP THIS BODY.'),
]

def digest(b):
 return hashlib.sha256(b).hexdigest()

def pin(path, relative=None):
 b=path.read_bytes()
 return {'path':relative or str(path),'bytes':len(b),'SHA256':digest(b)}

def put(path, value):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def load(path):
 return json.loads(path.read_text(encoding='utf-8'))

def unique(text):
 return ''.join(dict.fromkeys(text))

def mask(a, seed, n):
 d=len(a); h=list(seed[:n])
 for t in range(d,n):
  h.append(sum(a[j-1]*h[t-j] for j in range(1,d+1))%MOD)
 return h

def maps(P,C):
 forward=[P.index(ch) for ch in C]; backward=[0]*MOD
 for i,v in enumerate(forward): backward[v]=i
 return forward,backward

def encode(text,P,C,a,seed):
 f,_=maps(P,C); h=mask(a,seed,len(text)); pi={c:i for i,c in enumerate(P)}
 return [f[(pi[ch]+h[t])%MOD] for t,ch in enumerate(text)]

def decode(cipher,P,C,a,seed):
 _,b=maps(P,C); h=mask(a,seed,len(cipher))
 return ''.join(P[(b[y]-h[t])%MOD] for t,y in enumerate(cipher))

def recurrence(h,d):
 """All-equation audit and deterministic earliest independent row basis."""
 piv={}; basis=[]; first_aug=None; reductions=0
 for t in range(d,len(h)):
  original=[h[t-j] for j in range(1,d+1)]; rhs=h[t]
  r=original[:]; v=rhs
  for k in sorted(piv):
   if r[k]:
    factor=r[k]; pr,pv=piv[k]
    r=[(x-factor*y)%MOD for x,y in zip(r,pr)]; v=(v-factor*pv)%MOD
  reductions+=1
  nz=next((i for i,x in enumerate(r) if x),None)
  if nz is None:
   if v and first_aug is None:
    first_aug={'event':t,'row':original,'rhs':rhs,'reduced_rhs':v}
  else:
   inverse=pow(r[nz],-1,MOD)
   piv[nz]=([x*inverse%MOD for x in r],v*inverse%MOD)
   basis.append({'event':t,'row':original,'rhs':rhs})
 taps=None
 if len(piv)==d:
  taps=[0]*d
  for k in sorted(piv,reverse=True):
   row,rhs=piv[k]; taps[k]=(rhs-sum(row[j]*taps[j] for j in range(k+1,d)))%MOD
 witness=None; failed=0; equations=0; forecast_checks=0; forecast_failed=0
 if taps is not None:
  for t in range(d,len(h)):
   expected=sum(taps[j-1]*h[t-j] for j in range(1,d+1))%MOD
   equations+=1
   if expected!=h[t]:
    failed+=1
    if witness is None: witness={'event':t,'expected':expected,'actual':h[t]}
  forecast=mask(taps,h[:d],len(h))
  forecast_checks=len(h); forecast_failed=sum(x!=y for x,y in zip(forecast,h))
  if first_aug or failed: status='CONTRADICTION'
  elif taps[-1]==0: status='OUTSIDE_LAST_TAP_ZERO'
  elif len(h)-d<=d: status='UNIDENTIFIED_NO_NONBASIS'
  else: status='CONSISTENT_COMPLETE'
 else:
  status='CONTRADICTION' if first_aug else 'UNIDENTIFIED_RANK'
 return {'degree':d,'status':status,'rank':len(piv),'basis':basis,
         'basis_indices':[r['event'] for r in basis], 'taps':taps,'seed':h[:d],
         'equations_available':max(0,len(h)-d),'basis_row_reductions':reductions,
         'nonbasis_available':max(0,len(h)-d-len(piv)),
         'literal_equations_evaluated':equations,'equation_failures':failed,
         'first_augmented_contradiction':first_aug,'first_equation_witness':witness,
         'forecast_positions_evaluated':forecast_checks,'forecast_failures':forecast_failed}

def period(a,seed,limit=10):
 state=list(seed)
 for t in range(1,limit+1):
  nxt=sum(a[j-1]*state[-j] for j in range(1,len(a)+1))%MOD
  state=state[1:]+[nxt]
  if state==seed: return t
 return None

def classify(h,rows):
 zero=all(x==0 for x in h)
 for i,row in enumerate(rows):
  if row['status']=='CONSISTENT_COMPLETE':
   if zero:
    row['status']='NONMINIMAL_STATIC_ZERO_ALIAS'
   elif all(r['status']=='CONTRADICTION' for r in rows[:i]):
    row['status']='CRIB_HIT_MINIMAL_COMPLETE'
   elif any(r['status'].startswith('UNIDENTIFIED') for r in rows[:i]):
    row['status']='UNCLEAR_SMALLER_DEGREE_GAP'
   else:
    row['status']='NONMINIMAL_OR_LOWER_OUTSIDE_SCOPE'
  if row['taps'] is not None and row['taps'][-1]!=0:
   row['proposed_state_period_le10']=period(row['taps'],row['seed'])
   row['period_scope']='Exact full state return proof; model alias only, current constraints still tested, no prior negative reuse.'
 return zero

def independent_encoder(text,P,C,a,seed):
 history=list(seed); output=[]
 for t,ch in enumerate(text):
  if t>=len(a):
   total=0
   for j,coef in enumerate(a): total+=coef*history[t-1-j]
   history.append(total%83)
  output.append(P.index(C[(P.index(ch)+history[t])%83]))
 return output,history[:len(text)]

def independent_inverse(cipher,P,C,a,seed):
 history=list(seed); chars=[]
 for t,label in enumerate(cipher):
  if t>=len(a): history.append(sum(coef*history[t-1-j] for j,coef in enumerate(a))%83)
  chars.append(P[(C.index(P[label])-history[t])%83])
 return ''.join(chars)

def rewind(a,state):
 older=(state[-1]-sum(a[j-1]*state[-1-j] for j in range(1,len(a))))*pow(a[-1],-1,83)%83
 return [older]+state[:-1]

def controls(alphabets):
 byid={r['id']:r['characters'] for r in alphabets}; receipts=[]; rank_checks=0; boundary_checks=0
 for ci,(aid,word,a,seed,text) in enumerate(FRESH,1):
  P=byid[aid]; C=unique(word+P); d=len(a)
  assert set(word+text)<=set(P), (aid,'control unsupported')
  oracle,h=independent_encoder(text,P,C,a,seed)
  actual=encode(text,P,C,a,seed)
  assert actual==oracle
  assert decode(actual,P,C,a,seed)==text==independent_inverse(actual,P,C,a,seed)
  residual=[(C.index(P[y])-P.index(ch))%83 for ch,y in zip(text,actual)]
  assert residual==h
  rows=[recurrence(residual,k) for k in range(1,6)]; classify(residual,rows)
  r=rows[d-1]
  assert r['status']=='CRIB_HIT_MINIMAL_COMPLETE' and r['taps']==a and r['seed']==seed
  assert all(x['status']=='CONTRADICTION' for x in rows[:d-1])
  assert encode(decode(actual,P,C,a,seed),P,C,a,seed)==actual
  assert encode(text,P,C,a,seed)==oracle # common body reset
  metadata=[(17*i+ci)%83 for i in range(16)]; changed=[(x+29)%83 for x in metadata]
  record=metadata+oracle; altered=changed+oracle
  assert decode(record[16:],P,C,a,seed)==decode(altered[16:],P,C,a,seed)==text
  assert metadata+encode(text,P,C,a,seed)==record
  assert changed+encode(text,P,C,a,seed)==altered
  for n in [0,1,d-1,d,d+1,15,16,len(text)]:
   short=text[:n]; enc,_=independent_encoder(short,P,C,a,seed)
   assert decode(enc,P,C,a,seed)==short and encode(short,P,C,a,seed)==enc
   boundary_checks+=1
  # Every plaintext rank at every one of five mask events, independent direct oracle.
  for event in range(5):
   hh=mask(a,seed,5)[event]
   for rank in range(83):
    y=P.index(C[(rank+hh)%83])
    assert P[(C.index(P[y])-hh)%83]==P[rank]
    rank_checks+=1
  changed_h=residual[:]; changed_h[-1]=(changed_h[-1]+1)%83
  bad=recurrence(changed_h,d)
  assert bad['status']=='CONTRADICTION' and bad['taps']==a
  assert bad['literal_equations_evaluated']==len(text)-d
  # Exact inverse state transition, including zero tap coefficients, and carried family equivalence.
  state=seed[:]
  for _ in range(15): state=rewind(a,state)
  assert mask(a,state,len(text)+15)[15:]==h
  next_state=seed[1:]+[sum(a[j-1]*seed[-j] for j in range(1,d+1))%83]
  assert rewind(a,next_state)==seed
  receipts.append({'id':ci,'alphabet':aid,'word':word,'taps':a,'seed':seed,'full_body':text,
                   'body_cipher':oracle,'residual':h,'identified':r,'all_smaller_contradict':True,
                   'independent_encode_inverse_exact':True,'metadata_independence':True,
                   'body_reencryption':True,'literal_record_replay_separate':True,
                   'corruption_detected':True,'rewound15_equivalent_family_not_extra_attempt':True})
 assert recurrence([1,2,3],5)['status']=='UNIDENTIFIED_RANK'
 assert recurrence([7]*20,1)['taps']==[1]
 assert period([1],[7])==1 and period([1],[7]) is not None
 assert recurrence([0]*20,1)['status']=='UNIDENTIFIED_RANK'
 zero_rows=[recurrence([0]*20,d) for d in range(1,6)]
 assert classify([0]*20,zero_rows)
 # Last-tap-zero identified system is retained outside reversible scope.
 zmask=mask([2,0],[1,3],20)
 z=recurrence(zmask,2)
 assert z['rank']==2 and z['taps']==[2,0] and z['status']=='OUTSIDE_LAST_TAP_ZERO'
 # Gromark recurrence convention: a4=a5=1, book equivalence is not assumed.
 ga=[0,0,0,1,1]; gs=[1,4,2,8,5]; gh=mask(ga,gs,30)
 assert all(gh[t]==(gh[t-5]+gh[t-4])%83 for t in range(5,30))
 return {'status':'PASS','fresh_exact_keys_and_bodies':4,'controls':receipts,
         'all_rank_event_checks':rank_checks,'boundary_checks':boundary_checks,
         'rank_gap_zero_static_short_period_lasttap_gromark_controls':'PASS',
         'actual_ciphertext_accesses':0,'header_plaintext_claims':0}

def source_packets(root):
 objects={}; pins=[]
 for rel,sha in FIXED.items():
  b=(root/rel).read_bytes(); assert digest(b)==sha, rel
  objects[rel]=json.loads(b); pins.append({'path':rel,'bytes':len(b),'SHA256':sha})
 alphabets=objects[list(FIXED)[0]]['alphabets']+objects[list(FIXED)[1]]['alphabets']
 assert len(alphabets)==30 and len({r['id'] for r in alphabets})==30
 for a in alphabets:
  P=a['characters']; assert len(P)==len(set(P))==83
  assert a['codepoints']==['U+%04X'%ord(c) for c in P]
  assert digest(P.encode())==a['UTF8_sha256']
 raw=[]
 for source,rel,n,field in [('SOC',list(FIXED)[2],38,'cribs'),('KOC',list(FIXED)[3],288,'cribs'),
                             ('CASE',list(FIXED)[4],16,'guesses'),('GRM',list(FIXED)[5],186,'cribs')]:
  rows=objects[rel][field]; assert len(rows)==n
  for r in rows:
   text=r['text']; assert len(text)==r['length_codepoints']
   assert digest(text.encode())==r['UTF8_sha256'] and unicodedata.normalize('NFC',text)==text
   origin={k:v for k,v in r.items() if k not in ['text','ineligible_alphabets','unsupported_by_membership','eligible_alphabet_ids','codepoints']}
   origin.update({'source_family':source,'packet':rel})
   raw.append((text,origin))
 crib_note=(root/'notes/CRIB_ATTACK_PLAN.md').read_text(encoding='utf-8')
 gen=re.findall(r'^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$',crib_note,re.M)
 assert len(gen)==8
 for gid,text,n in gen:
  text=text.strip(); assert len(text)==int(n)
  raw.append((text,{'id':gid,'source_family':'GEN','packet':'notes/CRIB_ATTACK_PLAN.md','provenance':'UNCHANGED GENERATED GUESS'}))
 merged={}
 for text,origin in raw:
  if text not in merged:
   merged[text]={'id':'BODY%04d'%(len(merged)+1),'text':text,'length_codepoints':len(text),
                 'UTF8_sha256':digest(text.encode()),'codepoints':['U+%04X'%ord(c) for c in text], 'origins':[]}
  merged[text]['origins'].append(origin)
 cribs=list(merged.values())
 for r in cribs: r['source_families']=sorted({x['source_family'] for x in r['origins']})
 return objects,alphabets,cribs,pins,collections.Counter(x[1]['source_family'] for x in raw)

def manifest(out):
 return [pin(p,p.relative_to(out).as_posix()) for p in sorted((out/'generated').rglob('*')) if p.is_file()]

def prepare(root,out):
 if out.exists(): raise ValueError('prepare requires a fresh nonexistent --out package')
 objects,alphabets,cribs,pins,raw_counts=source_packets(root)
 ctrl=controls(alphabets)
 out.mkdir(parents=True); gen=out/'generated'; gen.mkdir()
 (out/'.gitignore').write_text('generated/\n',encoding='utf-8',newline='\n')
 source=Path(__file__).resolve(); source_pin=pin(source,'scripts/'+source.name)
 shutil.copyfile(source,gen/'EXECUTED_SOURCE.py')
 for i,rec in enumerate(pins):
  dest=gen/'inputs'/('%02d_'%i+rec['path'].replace('/','__'))
  dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(root/rec['path'],dest)
  rec['snapshot']=dest.relative_to(out).as_posix()
 docpins=[]
 for i,rel in enumerate(DOCS):
  dest=gen/'instructions'/('%02d_'%i+rel.replace('/','__'))
  dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(root/rel,dest)
  rec=pin(root/rel,rel); rec['snapshot']=dest.relative_to(out).as_posix(); docpins.append(rec)
 put(gen/'ALPHABETS.json',alphabets); put(gen/'BODY_CRIBS.json',cribs)
 books=[]; eligibility=[]; eligible=0; unsupported=0; overcapacity=0; perP={}
 for a in alphabets:
  P=a['characters']; perP[a['id']]=collections.Counter()
  for word in WORDS:
   badword=sorted(set(word)-set(P)); C=None if badword else unique(word+P)
   bid=a['id']+'/'+word
   books.append({'id':bid,'alphabet':a['id'],'word':word,'C':C,'unsupported_word':badword,
                 'C_codepoints':None if C is None else ['U+%04X'%ord(c) for c in C]})
   for crib in cribs:
    bad=[{'position':t,'character':ch,'codepoint':'U+%04X'%ord(ch)} for t,ch in enumerate(crib['text']) if ch not in P]
    status='UNSUPPORTED' if badword or bad else 'ELIGIBLE'
    capacities=[lab for lab,n in zip(LABELS,BODY_LENGTHS) if len(crib['text'])>n]
    row={'book':bid,'crib':crib['id'],'membership':status,'unsupported_word':badword,'unsupported_crib':bad,
         'capacity_fail_anchors':capacities,'origin_families':crib['source_families']}
    eligibility.append(row)
    if status=='UNSUPPORTED': unsupported+=45; perP[a['id']]['unsupported_degree_rows']+=45
    else:
     overcapacity+=5*len(capacities); eligible+=5*(9-len(capacities))
     perP[a['id']]['eligible_degree_rows']+=5*(9-len(capacities))
 put(gen/'BOOKS.json',books); put(gen/'ELIGIBILITY.json',eligibility)
 nominal=30*8*len(cribs)*9*5
 assert nominal==eligible+unsupported+overcapacity
 counts={'raw_source_packet_records':dict(raw_counts),'raw_source_records_total':sum(raw_counts.values()),
         'exact_body_literal_texts':len(cribs),'exact_text_origin_alias_records':sum(raw_counts.values())-len(cribs),
         'body_lengths_predeclared':dict(zip(LABELS,BODY_LENGTHS)),'anchors':9,'alphabets':30,'words':8,'degrees':5,
         'nominal_unique_degree_rows':nominal,'eligible_degree_rows':eligible,'unsupported_degree_rows':unsupported,
         'overcapacity_degree_rows':overcapacity,'eligible_anchor_residuals':eligible//5,
         'by_alphabet':perP,'expected_actual_budget_seconds':2700,
         'estimated_runtime':'Eligible rows use tiny d<=5 exact systems and gzip level1; anticipated several minutes to tens of minutes. Fixed2700s cap, no repeated actual run.'}
 put(out/'CONTROLS.json',ctrl)
 put(out/'INPUTS.json',{'schema':'body_crib_lfsr83_inputs_v1','status':'PREPARED_NO_CANONICAL_ACCESS',
                      'assumptions':ASSUMPTIONS,'counts':counts,'input_pins':pins,'instruction_pins':docpins,
                      'source_preEye':source_pin,'canonical_declared_path':CANONICAL,
                      'canonical_declared_SHA256':CANONICAL_PIN,'canonical_declared_schema':'dict.messages dict records[values], ordered nine names, integer0..82',
                      'canonical_declared_lengths':dict(zip(NAMES,LENGTHS)),'no_old_module_execution':True})
 put(out/'PREPARATION.json',{'status':'PASS','controls':'PASS','counts':counts,'source':source_pin,
                           'generated_manifest':manifest(out),'ciphertext_accesses':0})
 (out/'FRESH_REGEN.md').write_text('Dependencies: Python3 standard library only; deterministic, no random seeds. Restore exact input pins at --input-root.\n\n'
  'Use a fresh nonexistent package; prepare never reads canonical ciphertext.\n\n'
  '```text\npython scripts/tier1_body_crib_lfsr_mask83.py prepare --input-root . --out results/body_lfsr83_FRESH\n'
  'python scripts/tier1_body_crib_lfsr_mask83.py run --input-root . --out results/body_lfsr83_FRESH\n```\n\n'
  'Fixed actual-run2700 second elapsed cap. Runtime may leave UNKNOWN_UNPROCESSED on a slower machine. '
  'Source copied before actual access; changing source invalidates prepared pin. No old module execution, private input, source fetch or fitted book. '
  'Root must actually read any full-body candidates; computed flags are preserved unread.\n',encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'prepare','status':'PASS','counts':counts,'source':source_pin},ensure_ascii=False),flush=True)

def gzwrite(handle,row):
 handle.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode())

def run(root,out):
 started=time.monotonic(); inputs=load(out/'INPUTS.json'); gen=out/'generated'
 assert not (out/'RESULT.json').exists(),'no rerun of actual package'
 source=Path(__file__).resolve(); before=pin(source,'scripts/'+source.name)
 assert before==inputs['source_preEye'] and source.read_bytes()==(gen/'EXECUTED_SOURCE.py').read_bytes()
 assert load(out/'CONTROLS.json')['status']=='PASS'
 # Mutable ledger/notes are provenance snapshots; pinned actual mathematical packets must remain exact.
 for rec in inputs['input_pins']: assert pin(root/rec['path'],rec['path'])['SHA256']==rec['SHA256']
 raw=(root/CANONICAL).read_bytes(); assert digest(raw)==CANONICAL_PIN
 parsed=json.loads(raw); messages=parsed['messages']; assert isinstance(messages,dict) and list(messages)==NAMES
 records=[]
 for name,n in zip(NAMES,LENGTHS):
  values=messages[name]['values']; assert isinstance(values,list) and len(values)==n
  assert all(type(x) is int and 0<=x<83 for x in values)
  records.append(values)
 shutil.copyfile(root/CANONICAL,gen/'CANONICAL_MESSAGES.json')
 alphabets=load(gen/'ALPHABETS.json'); cribs=load(gen/'BODY_CRIBS.json'); books=load(gen/'BOOKS.json')
 byP={r['id']:r['characters'] for r in alphabets}; bycrib={r['id']:r for r in cribs}
 allcounts=collections.Counter(); summary={}; origin_stats={}; identities=set(); hits={}; capped=False
 tuples_path=gen/'DEGREE_ROWS.jsonl.gz'; residual_path=gen/'ANCHOR_RESIDUALS.jsonl.gz'
 zero_path=gen/'STATIC_ZERO_ROWS.jsonl.gz'; candidates_path=gen/'BODY_CANDIDATES.jsonl.gz'
 with gzip.GzipFile(filename=str(tuples_path),mode='wb',compresslevel=1,mtime=0) as fh, \
      gzip.GzipFile(filename=str(residual_path),mode='wb',compresslevel=1,mtime=0) as rh, \
      gzip.GzipFile(filename=str(zero_path),mode='wb',compresslevel=1,mtime=0) as zh:
  for book in books:
   if capped: break
   P=byP[book['alphabet']]; C=book['C']; pi={ch:t for t,ch in enumerate(P)}
   if C is None: continue
   _,back=maps(P,C)
   summary[book['id']]=collections.Counter()
   for crib in cribs:
    if capped: break
    text=crib['text']
    if not set(text)<=set(P): continue
    plain=[pi[ch] for ch in text]
    for anchor,record in zip(LABELS,records):
     if len(text)>len(record)-16: continue
     if time.monotonic()-started>=2700: capped=True; break
     h=[(back[y]-p)%83 for y,p in zip(record[16:],plain)]
     rid=book['id']+'/'+crib['id']+'/'+anchor
     gzwrite(rh,{'id':rid,'book':book['id'],'crib':crib['id'],'anchor':anchor,'start_canonical':16,
                 'residuals':h,'ciphertext_prefix':record[16:16+len(text)],'plain_indices':plain,
                 'origin_refs':'generated/BODY_CRIBS.json#'+crib['id']})
     rows=[recurrence(h,d) for d in range(1,6)]; zero=classify(h,rows)
     allcounts['anchor_residual_derivations']+=1; allcounts['residual_positions']+=len(h)
     allcounts['degree0_zero_mask_positions_checked']+=len(h)
     gzwrite(zh,{'anchor_id':rid,'degree0_zero_mask_consistent':zero,
                 'positions_checked':len(h),'first_nonzero':next(({'event':t,'residual':x} for t,x in enumerate(h) if x),None),
                 'scope':'Static model alias tested here; no prior c1 negative reuse, outside d1..5 minimal family.'})
     if zero: allcounts['degree0_static_zero_compatible']+=1
     for r in rows:
      r.update({'id':rid+'/d'+str(r['degree']),'anchor_id':rid,'alphabet':book['alphabet'],
                'word':book['word'],'book':book['id'],'crib':crib['id'],'anchor':anchor,
                'crib_length':len(h),'start_canonical':16,'origin_families':crib['source_families'],
                'prior_result_reuses':0,'full_decoder_frame':'c0..15opaque/bodyc16reset0'})
      allcounts['eligible_degree_rows_processed']+=1; allcounts[r['status']]+=1; summary[book['id']][r['status']]+=1
      allcounts['basis_row_reductions']+=r['basis_row_reductions']
      allcounts['literal_equations_evaluated']+=r['literal_equations_evaluated']
      allcounts['recurrence_equation_positions_available']+=r['equations_available']
      allcounts['forecast_positions_evaluated']+=r['forecast_positions_evaluated']
      allcounts['basis_rows_selected']+=len(r['basis'])
      if r['proposed_state_period_le10'] if 'proposed_state_period_le10' in r else False:
       allcounts['full_state_periodic_model_aliases_current_checks_performed']+=1
      if r['taps'] is not None:
       allcounts['actual_full_rank_tap_seed_calculations']+=1
       identity=(P,C,r['degree'],tuple(r['taps']),tuple(r['seed']))
       if identity in identities:
        allcounts['repeated_exact_proposed_identity_calculations']+=1; r['proposed_identity_repeated']=True
       else: identities.add(identity); r['proposed_identity_repeated']=False
      for family in crib['source_families']:
       origin_stats.setdefault(family,collections.Counter())[r['status']]+=1
      gzwrite(fh,r)
      if r['status']=='CRIB_HIT_MINIMAL_COMPLETE':
       identity=(P,C,r['degree'],tuple(r['taps']),tuple(r['seed']))
       if identity not in hits:
        key={'id':'KEY%06d'%(len(hits)+1),'alphabet':book['alphabet'],'P':P,'C':C,'word':book['word'],
             'degree':r['degree'],'taps':r['taps'],'bodyseed':r['seed'], 'frame':ASSUMPTIONS['framing'],'hypothesis_refs':[]}
        hits[identity]=key
        print(json.dumps({'milestone':'COMPLETE_BODY_CRIB_HIT','key':key,'first_hypothesis':r['id']},ensure_ascii=False),flush=True)
       hits[identity]['hypothesis_refs'].append(r['id'])
   print(json.dumps({'milestone':'book_done','book':book['id'],'processed':allcounts['eligible_degree_rows_processed'],
                     'hits':len(hits),'elapsed_seconds':round(time.monotonic()-started,2)},ensure_ascii=False),flush=True)
 expected=inputs['counts']['eligible_degree_rows']; unprocessed=expected-allcounts['eligible_degree_rows_processed']
 assert unprocessed>=0 and (capped or unprocessed==0)
 allcounts['UNKNOWN_UNPROCESSED']=unprocessed
 outputs=0; replay=0
 with gzip.GzipFile(filename=str(candidates_path),mode='wb',compresslevel=1,mtime=0) as ch:
  for key in hits.values():
   for name,label,record in zip(NAMES,LABELS,records):
    body=record[16:]; text=decode(body,key['P'],key['C'],key['taps'],key['bodyseed'])
    reencoded=encode(text,key['P'],key['C'],key['taps'],key['bodyseed'])
    assert reencoded==body
    assert record[:16]+reencoded==record
    outputs+=1; replay+=1
    gzwrite(ch,{'key_id':key['id'],'message':name,'label':label,'body_text':text,
                'body_length':len(text),'body_reencryption_from_text':True,
                'opaque_metadata':record[:16],'literal_full_record_replay':True,
                'header_plaintext':None,'computed_reading_flag':'UNREAD','reading_owner':'root',
                'credibility':'CRIB_COMPATIBILITY_ONLY_UNREAD'})
 put(gen/'COMPLETE_KEYS.json',list(hits.values()))
 after=pin(source,'scripts/'+source.name); assert after==before
 allcounts['distinct_proposed_tap_seed_identities']=len(identities)
 allcounts['complete_minimal_decoder_keys']=len(hits); allcounts['body_outputs_computed_unread']=outputs
 allcounts['ordinary_from_text_body_reencryptions']=replay; allcounts['literal_opaque_record_replays']=replay
 allcounts['actual_full_body_reads']=0; allcounts['prior_negative_reuses']=0
 gaps=sum(allcounts[s] for s in ['UNIDENTIFIED_RANK','UNIDENTIFIED_NO_NONBASIS','UNCLEAR_SMALLER_DEGREE_GAP'])+unprocessed
 result={'schema':'body_crib_lfsr83_result_v1','status':'UNCLEAR_COMPUTED_UNREAD' if outputs else ('UNCLEAR' if gaps else 'NOTHING'),
         'assumptions':ASSUMPTIONS,'counts':allcounts,'prepared_capacity_counts':inputs['counts'],
         'source_family_rows_nonadditive_when_text_has_multiple_origins':origin_stats,
         'by_book':summary,'elapsed_seconds':round(time.monotonic()-started,3),'elapsed_cap_reached':capped,
         'source_preEye':before,'source_afterEye':after,'source_unchanged_after_controls_and_canonical':True,
         'canonical_pin':pin(root/CANONICAL,CANONICAL),'canonical_values_access':'record[values] only; no other canonical fields used',
         'no_blindness':'All9 already exposed; this attempt records precomputation plan/source controls, not blind validation.',
         'reading':'0 actual reading credit; root must read all full candidate bodies before coherence classification.' if outputs else 'No complete minimal keys;0 outputs or reading credit.',
         'complete_keys_file':'generated/COMPLETE_KEYS.json','candidate_file':'generated/BODY_CANDIDATES.jsonl.gz',
         'counting':'Unique exact-text/anchor/P/book/degree hypotheses. Every eligible row performs current body-position equations; periodic model aliases do not reuse prior negatives. Repeated key identities still perform their own crib constraints.',
         'generated_manifest':manifest(out)}
 put(out/'RESULT.json',result)
 put(out/'ACCOUNTING.json',{'schema':'body_lfsr83_accounting_v1','counts':allcounts,
                          'nominal_equals_eligible_plus_unsupported_plus_capacity':inputs['counts']['nominal_unique_degree_rows']==expected+inputs['counts']['unsupported_degree_rows']+inputs['counts']['overcapacity_degree_rows'],
                          'eligible_equals_processed_plus_unprocessed':expected==allcounts['eligible_degree_rows_processed']+unprocessed,
                          'full_rank_equals_distinct_plus_repeated':allcounts['actual_full_rank_tap_seed_calculations']==len(identities)+allcounts['repeated_exact_proposed_identity_calculations'],
                          'degree_zero_probes_separate':True,'static_periodic_aliases_current_tests_not_prior_preclusions':True,
                          'source_family_totals_nonadditive_if_origin_aliases_overlap':True})
 (out/'KEY_TRIAL_ROWS.md').write_text('Exact tuples in generated/DEGREE_ROWS.jsonl.gz; every row references its full residual and exact literal/origins. '
  'generated/ANCHOR_RESIDUALS.jsonl.gz preserves all h/plain/cipher positions; generated/BODY_CRIBS.json preserves every packet/group/source/case origin. '
  'Books and ordered alphabets are complete in generated/BOOKS.json and ALPHABETS.json.\n\n'
  +json.dumps(dict(allcounts),ensure_ascii=False,indent=2)+'\n\n'
  +'No prior c1 negatives reused. Complete body outputs, if any, remain COMPUTED_UNREAD until root actual reading. '
  'Header metadata replay is literal preservation and does not recover header plaintext.\n',encoding='utf-8',newline='\n')
 put(out/'READING.json',{'status':'COMPUTED_UNREAD_PENDING_ROOT' if outputs else 'NO_CANDIDATES',
                       'computed_body_strings':outputs,'actual_read':0,'unread':outputs,'coherent_uncribbed':'NOT_ASSESSED' if outputs else 'NO_CANDIDATES',
                       'computed_reading_flags_preserved':True,'no_header_plaintext':True})
 put(out/'MANIFEST.json',{'schema':'body_lfsr83_raw_manifest_v1','source':after,'generated':manifest(out),
                        'compact':[pin(out/name,name) for name in ['INPUTS.json','PREPARATION.json','CONTROLS.json','RESULT.json','ACCOUNTING.json','READING.json','KEY_TRIAL_ROWS.md','FRESH_REGEN.md','.gitignore']]})
 print(json.dumps({'stage':'run_done','status':result['status'],'counts':allcounts,'source':after,
                   'elapsed_seconds':result['elapsed_seconds'],'candidate_pin':pin(candidates_path,'generated/BODY_CANDIDATES.jsonl.gz')},ensure_ascii=False),flush=True)

def main():
 if hasattr(sys.stdout,'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
 parser=argparse.ArgumentParser(); parser.add_argument('stage',choices=['prepare','run'])
 parser.add_argument('--input-root',type=Path,required=True); parser.add_argument('--out',type=Path,required=True)
 args=parser.parse_args(); root=args.input_root.resolve(); out=args.out.resolve()
 (prepare if args.stage=='prepare' else run)(root,out)

if __name__=='__main__': main()
