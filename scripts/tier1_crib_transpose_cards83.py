#!/usr/bin/env python3
"""Tier1 fixed83 direct-card transpose-list: deterministic complete-rho cribs.

No old program imports, source fetch, scorer, null, free deck fitting or rotation
menu. prepare validates synthetic implementation controls before run may read
canonical data. All-nine exposure is already known; no blindness claim.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys
import time

N = 83
BOOK_WORD = 'LUMIKKI'
ALPHABET_PATHS = (
 'results/plaintext_alphabets_20261011/ALPHABETS.json',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
)
PACKET_PATHS = {
 'SOC': 'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'KOC': 'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'CASE': 'results/sentence_case_opening_cribs_20261011/GUESSES.json',
 'GRM': 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json',
}
CONTEXT_PATHS = (
 'AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md',
 'notes/CRIB_ATTACK_PLAN.md', 'notes/DECRYPTION_ASSUMPTIONS.md',
 'notes/PLAINTEXT_ALPHABETS.md', 'data/research-map.json',
)
CANONICAL = 'data/derived/messages.json'
CANONICAL_EXPECTED = {'bytes': 834847, 'sha256': 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
MESSAGE_LENGTHS = dict(zip(
 ('east1','west1','east2','west2','east3','west3','east4','west4','east5'),
 (99,103,118,102,137,124,119,120,114)))
GROUPS = {'G24': {'members':['east1','west1','east2'], 'capacity':24},
          'G20': {'members':['east4','west4','east5'], 'capacity':20}}
GEN = (
 ('G01','TERVETULOA MATKAAJA'), ('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'), ('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'), ('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'), ('G08','THE SONG OF KALEVALA'))
ASSUMPTIONS = {
 'cipher':'Own direct-card fixed-plaintext-rank transpose-list83 adaptation',
 'alphabet':'Unchanged combined P83-001..030; exact83 distinct symbols; no repair',
 'book':'C=stableunique(LUMIKKI+P); B[i]=index_P(C[i])',
 'key':'rho mod83; D0[i]=B[(i+rho)mod83]; entire deck is identified',
 'encrypt':'r=index_P(plaintext); emit D[r]; then exchange D[r],D[r-1] if r>0',
 'decrypt':'r=index_current_D(ciphertext); output P[r]; apply identical exchange',
 'derivation':'pi starts identity; rho=(index_B(y)-pi[r])mod83 must remain constant at every known event; update pi by selector swap',
 'framing':'Forward canonical integer labels; c0 opaque unchanged metadata; c1 event0; c1..c15 text header; c16 body carries deck after15 events; common reset D0 each message',
 'cribs':'Exact unchanged598 SOC/GEN/KOC/CASE/GRM group/text hypotheses; unsupported or over20/24 are not trimmed',
 'free_entries':0, 'independent_supplied_books':1, 'rotation_enumeration':False,
 'structural_limits':'Allows adjacent repeats iff next rank=max(previous rank-1,0); conditional card relabeling for common selector histories; no universal no-repeat/mod101/author claim',
 'overlap':'A78 emits numeric moving-list ranks, this emits cards; [2,1,2] identity selectors give [2,2,1] here vs[2,2,2] A78. MTF/MTB/Hutton/prefix-flips use other updates; no operation novelty claim',
 'evidence':'Shared identical ciphertext prefixes repeat the imposed constraints, not independent key confirmation; crib hit and readable uncribbed plaintext separate',
 'gate':'Four fresh exact rho/fulltext controls plus independent synthetic implementation checks before canonical access; no fitted unknown-key recovery',
 'success':'Complete crib key plus substantive coherent uncribbed FI/EN, all-nine ordinary from-text reencryption; stop reading handoff if candidates nonempty',
 'scope':'Tier1 deterministic direct decryption; no p-value/null/freeze/review/map entry. Negative closes only exact book/P/crib/rho/frame tuple. All-nine inputs previously exposed, no blind validation',
 'ownership':['scripts/tier1_crib_transpose_cards83.py','results/tier1_crib_transpose_cards83_20261012/'],
 'forbidden':'No private Finnish fixture, broad scratch/results/raw/truth search, old-program execution/import, run_all.py, fetch/login, free deck fitting, scoring/statistics/null, main/Git writes',
 'budget_seconds':3600, 'cap':'Unprocessed/capped work UNKNOWN, never exclusion',
}

def sha(raw): return hashlib.sha256(raw).hexdigest()
def dump(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def load(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def file_pin(path,relative=None):
 raw=path.read_bytes()
 return {'path':relative or str(path.resolve()),'bytes':len(raw),'sha256':sha(raw)}
def stable_unique(text): return ''.join(dict.fromkeys(text))
def make_book(P):
 assert len(P)==len(set(P))==N and all(c in P for c in BOOK_WORD)
 C=stable_unique(BOOK_WORD+P)
 B=[P.index(c) for c in C]
 assert len(C)==N and sorted(B)==list(range(N))
 return C,B

def initial_deck(B,rho): return list(B[rho:])+list(B[:rho])
def encrypt_ranks(ranks,D):
 D=list(D); out=[]
 for r in ranks:
  assert isinstance(r,int) and 0<=r<N
  out.append(D[r])
  if r: D[r-1],D[r]=D[r],D[r-1]
 return out,D

def decrypt_values(values,P,D):
 D=list(D); text=[]
 for y in values:
  assert isinstance(y,int) and 0<=y<N
  r=D.index(y); text.append(P[r])
  if r: D[r-1],D[r]=D[r],D[r-1]
 return ''.join(text),D

def encrypt_text(text,P,D): return encrypt_ranks([P.index(c) for c in text],D)
def derive(ranks,values,B):
 assert len(ranks)==len(values) and ranks
 inv={v:i for i,v in enumerate(B)}; pi=list(range(N)); rho=None
 events=[]; first=None
 for t,(r,y) in enumerate(zip(ranks,values)):
  source_slot=pi[r]; implied=(inv[y]-source_slot)%N
  if rho is None: rho=implied
  expected=B[(source_slot+rho)%N]
  event={'event':t,'canonical_index':t+1,'rank':r,'initial_position':source_slot,
         'observed_label':y,'index_B_observed':inv[y], 'implied_rho':implied,
         'expected_label':expected,'agrees':implied==rho}
  events.append(event)
  if implied!=rho and first is None: first=event
  if r: pi[r-1],pi[r]=pi[r],pi[r-1]
 return {'rho':rho,'D0':initial_deck(B,rho),'complete_key':True,
         'free_entries':0,'compatible':first is None,'first_contradiction':first,
         'events':events,'final_position_map':pi}

# Independent immutable-position encryption and card-to-position inverse.
def oracle_encrypt(ranks,B,rho):
 pi=tuple(range(N)); out=[]
 for r in ranks:
  out.append(B[(pi[r]+rho)%N]); old=pi
  pi=tuple(old[r] if r and j==r-1 else old[r-1] if r and j==r else old[j] for j in range(N))
 return out,[B[(j+rho)%N] for j in pi]
def oracle_decrypt(values,P,D):
 at={v:i for i,v in enumerate(D)}; cards=dict(enumerate(D)); out=[]
 for y in values:
  r=at[y]; out.append(P[r])
  if r:
   other=cards[r-1]; cards[r-1],cards[r]=y,other
   at[y],at[other]=r-1,r
 return ''.join(out),[cards[i] for i in range(N)]

def controls(alphabets):
 catalog={a['id']:a['characters'] for a in alphabets}; rows=[]
 planted=(
 ('P83-015',1,'WELCOME TO THE OLD FOREST. THE TRAVELLER READS THE NEXT LINE AND FINDS A SMALL KEY.','EN'),
 ('P83-016',20,'Tervetuloa matkaaja. Tämä kirje kertoo vanhan metsän salaisuuden ja näyttää tien kotiin.','FI'),
 ('P83-025',41,'A traveller enters the forest. SHE READS A SECOND LINE, then opens the little box.','mixed-case EN'),
 ('P83-011',82,'Hyvää päivää, etsijä. The hidden letter tells a quiet story about an old forest.','FI/EN'))
 for aid,rho,text,lang in planted:
  P=catalog[aid]; C,B=make_book(P); ranks=[P.index(c) for c in text]
  D=initial_deck(B,rho); wire,state=encrypt_ranks(ranks,D)
  oracle,os=oracle_encrypt(ranks,B,rho); assert wire==oracle and state==os
  crib_len=20 if lang=='EN' else 24; crib=text[:crib_len]
  got=derive(ranks[:crib_len],wire[:crib_len],B)
  assert got['compatible'] and got['rho']==rho and got['D0']==D
  decoded,ds=decrypt_values(wire,P,got['D0']); independent,ids=oracle_decrypt(wire,P,D)
  assert decoded==independent==text and ds==ids==state
  reen,_=encrypt_text(decoded,P,D); assert reen==wire
  header,hs=encrypt_text(text[:15],P,D); body,bs=encrypt_text(text[15:],P,hs)
  assert header+body==wire and bs==state
  dh,dhstate=decrypt_values(wire[:15],P,D); db,dbstate=decrypt_values(wire[15:],P,dhstate)
  assert dh+db==text and dbstate==state
  assert encrypt_text(text,P,D)[0]==wire
  bad=list(wire[:crib_len]); bad[-1]=(bad[-1]+1)%N
  reject=derive(ranks[:crib_len],bad,B); assert not reject['compatible']
  wrong_text=text[:-1]+P[(P.index(text[-1])+1)%N]
  assert encrypt_text(wrong_text,P,D)[0]!=wire
  rows.append({'alphabet':aid,'language':lang,'rho':rho,'D0':D,'plaintext':text,
   'ciphertext':wire,'crib':crib,'derived_rho':got['rho'],
   'exact_rho':True,'exact_complete_deck':True,'exact_full_plaintext':True,
   'ordinary_reencryption':True,'independent_inverse':True,'header15_state_carry':True,
   'corruption_rejected':True})
 single=0
 for a in alphabets:
  P=a['characters']; _,B=make_book(P)
  for rho in range(N):
   D=initial_deck(B,rho)
   for r in (0,1,82):
    wire,state=encrypt_ranks([r],D); got=derive([r],wire,B)
    assert got['compatible'] and got['rho']==rho and got['D0']==D
    assert decrypt_values(wire,P,D)[0]==P[r]
    assert oracle_encrypt([r],B,rho)==(wire,state)
    single+=1
  D=initial_deck(B,20)
  for ranks in ([],[0],[0,0,0],[1,1,1],[82,82,82],[2,1,2],[5,11,5],[0,1,82,1,0,82,82,1]):
   wire,state=encrypt_ranks(ranks,D); assert oracle_encrypt(ranks,B,20)==(wire,state)
   text,ds=decrypt_values(wire,P,D); independent,ids=oracle_decrypt(wire,P,D)
   assert [P.index(c) for c in text]==ranks and text==independent and ds==ids==state
  relabel=lambda x:(7*x+9)%N
  ranks=[0,1,82,2,1,2,5,11,5,82,81,1]
  wire,state=encrypt_ranks(ranks,D)
  rw,rs=encrypt_ranks(ranks,[relabel(x) for x in D])
  assert rw==[relabel(x) for x in wire] and rs==[relabel(x) for x in state]
 # Independently manually evaluated nonidentity vector; no Eye input.
 toy_B=[(2*i+5)%N for i in range(N)]
 toy_ranks=[0,1,82,82,1,0]; toy_expected=[19,21,17,15,19,19]
 toy_wire,toy_state=encrypt_ranks(toy_ranks,initial_deck(toy_B,7))
 assert toy_wire==toy_expected and toy_state==initial_deck(toy_B,7)
 toy_derivation=derive(toy_ranks,toy_expected,toy_B)
 assert toy_derivation['compatible'] and toy_derivation['rho']==7
 assert [e['initial_position'] for e in toy_derivation['events']]==[0,1,82,81,0,0]
 toy_bad=toy_expected[:]; toy_bad[1]=23
 assert not derive(toy_ranks,toy_bad,toy_B)['compatible']
 identity=list(range(N)); distinction,_=encrypt_ranks([2,1,2],identity)
 assert distinction==[2,2,1]
 # A78 rank-channel oracle accesses fixed cards and emits their current rank.
 current=identity[:]; rank_channel=[]
 for card in [2,1,2]:
  r=current.index(card); rank_channel.append(r)
  if r: current[r-1],current[r]=current[r],current[r-1]
 assert rank_channel==[2,2,2]
 adjacent=0
 for prev in range(N):
  for nxt in range(N):
   wire,_=encrypt_ranks([prev,nxt],identity)
   assert (wire[0]==wire[1])==(nxt==max(prev-1,0)); adjacent+=1
 return {'schema':'transpose_cards83_controls_v1','status':'PASS',
   'four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,
   'first_symbol_rho_rank0_1_82_cases':single,'adjacent_repeat_equivalence_cases':adjacent,
   'all83_rotations_tested_only_on_synthetic_controls':True,
   'independent_immutable_position_oracle':True,'independent_card_position_inverse':True,
   'edge_empty_singleton_repeated_selector_ABA_reset_headercarry_relabeling':'PASS',
   'A78_distinction':{'selectors':[2,1,2],'direct_cards':distinction,'old_rank_channel':rank_channel},
   'known_key_controls':rows,'blinding':'No blind/recovery validation claim; own fresh implementation controls'}

def hypotheses(packets):
 out=[]
 def add(origin,row,group):
  text=row['text']; assert row.get('length_codepoints',len(text))==len(text)
  out.append({'id':origin+'-'+row['id']+'-'+group,'origin':origin,'origin_id':row['id'],
   'group':group,'capacity':GROUPS[group]['capacity'],'members':GROUPS[group]['members'],
   'text':text,'length':len(text),'UTF8_sha256':sha(text.encode('utf-8')),
   'source_instance_ids':row.get('source_instance_ids',[]),
   'provenance':'GENERATED GUESS' if origin in ('GEN','CASE') else 'Unchanged source-prepared packet; origins retained in exact raw input snapshot'})
 for row in packets['SOC']['cribs']:
  for group in GROUPS: add('SOC',row,group)
 for gid,text in GEN:
  for group in GROUPS: add('GEN',{'id':gid,'text':text},group)
 for origin in ('KOC','GRM'):
  for row in packets[origin]['cribs']: add(origin,row,row['group'])
 for row in packets['CASE']['hypotheses']: add('CASE',row,row['group'])
 assert Counter(h['origin'] for h in out)==Counter(SOC=76,GEN=16,KOC=288,CASE=32,GRM=186)
 assert len(out)==598 and len({h['id'] for h in out})==598
 bykey=defaultdict(list)
 for h in out: bykey[(h['group'],h['text'])].append(h['id'])
 aliases=[{'group':g,'text':text,'hypothesis_ids':ids} for (g,text),ids in bykey.items() if len(ids)>1]
 return out,aliases

def snapshot_input(root,out,rel,index):
 path=root/rel; raw=path.read_bytes(); target=out/'generated'/('INPUT_%02d_%s'%(index,path.name))
 target.parent.mkdir(parents=True,exist_ok=True); target.write_bytes(raw)
 return {'source':rel,'snapshot':target.relative_to(out).as_posix(),**file_pin(path,rel)}

def prepare(root,out):
 assert not (out/'PREPARED.json').exists(), 'Use a fresh --out for regeneration; no overwrite'
 src=Path(__file__).resolve(); source_raw=src.read_bytes()
 inputs=[]
 for i,rel in enumerate(CONTEXT_PATHS+ALPHABET_PATHS+tuple(PACKET_PATHS.values()),1):
  inputs.append(snapshot_input(root,out,rel,i))
 snap={p['source']:out/p['snapshot'] for p in inputs}
 alphabets=[]
 for rel in ALPHABET_PATHS: alphabets+=load(snap[rel])['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 enriched=[]
 for a in alphabets:
  P=a['characters']; assert sha(P.encode('utf-8'))==a['UTF8_sha256']
  C,B=make_book(P); enriched.append({**a,'book_word':BOOK_WORD,'C':C,'B':B})
 packets={k:load(snap[v]) for k,v in PACKET_PATHS.items()}
 hs,aliases=hypotheses(packets); ctl=controls(enriched)
 snapshot=out/'generated/EXECUTED_SOURCE.py'; snapshot.write_bytes(source_raw)
 dump(out/'ALPHABETS.json',{'schema':'fixed30_transpose_cards_books_v1','alphabets':enriched})
 dump(out/'HYPOTHESES.json',{'schema':'unchanged598_group_text_hypotheses_v1','hypotheses':hs,'exact_group_text_aliases':aliases})
 dump(out/'CONTROLS.json',ctl)
 dump(out/'ASSUMPTIONS.json',ASSUMPTIONS)
 dump(out/'INPUTS.json',{'schema':'exact_raw_input_snapshots_v1','inputs':inputs,
   'canonical_access':'Not opened, read or hashed during prepare; parent supplied prior exposed raw pin for later check',
   'canonical_expected':CANONICAL_EXPECTED,'source_snapshot':file_pin(snapshot,'generated/EXECUTED_SOURCE.py')})
 dump(out/'PREPARED.json',{'status':'CONTROLS_PASS_BEFORE_CANONICAL','source':file_pin(src),
   'source_sha256':sha(source_raw),'fixed_orders':30,'hypotheses':598,
   'control_key_and_fulltext_success':4,'canonical_opened':False,'budget_seconds':3600})
 print(json.dumps({'stage':'prepare','status':'PASS','orders':30,'hypotheses':598,'controls':4,
   'source_sha256':sha(source_raw),'out':str(out)}))

def finish_manifest(out):
 files=[]
 for path in sorted(out.rglob('*')):
  if path.is_file() and path.name!='MANIFEST.json':
   files.append(file_pin(path,path.relative_to(out).as_posix()))
 dump(out/'MANIFEST.json',{'schema':'transpose_cards83_package_manifest_v1','files':files,
   'total_bytes':sum(p['bytes'] for p in files),
   'generated_ignored':'All raw snapshots, source snapshot and full event trial rows under generated/',
   'regeneration_commands':[
    'python scripts/tier1_crib_transpose_cards83.py --root . --out results/tier1_crib_transpose_cards83_REGEN --stage prepare',
    'python scripts/tier1_crib_transpose_cards83.py --root . --out results/tier1_crib_transpose_cards83_REGEN --stage run',
    'python scripts/tier1_crib_transpose_cards83.py --out results/tier1_crib_transpose_cards83_REGEN --stage verify'],
   'dependencies':'Python3 standard library only; no package install, random seed or external source',
   'source_unchanged_after_controls_and_canonical':True})

def run(root,out):
 started=time.monotonic(); prepared=load(out/'PREPARED.json')
 assert prepared['status']=='CONTROLS_PASS_BEFORE_CANONICAL'
 assert not (out/'RESULT.json').exists(), 'Already completed; use fresh --out, never repeat actual run'
 assert sha(Path(__file__).read_bytes())==prepared['source_sha256'], 'Source changed after controls'
 assert load(out/'CONTROLS.json')['status']=='PASS'
 inputs=load(out/'INPUTS.json')
 for pin in inputs['inputs']:
  p=out/pin['snapshot']; actual=file_pin(p)
  assert all(actual[k]==pin[k] for k in ('bytes','sha256'))
 # This is the first canonical access. Inputs were already exposed historically.
 canonical_path=root/CANONICAL; raw=canonical_path.read_bytes()
 actual={'bytes':len(raw),'sha256':sha(raw)}; assert actual==CANONICAL_EXPECTED
 cp=out/'generated/INPUT_CANONICAL_messages.json'; cp.write_bytes(raw)
 packet=json.loads(raw.decode('utf-8-sig')); records=packet['messages']
 assert set(records)==set(MESSAGE_LENGTHS)
 messages={k:records[k]['values'] for k in MESSAGE_LENGTHS}
 for key,values in messages.items():
  assert len(values)==MESSAGE_LENGTHS[key] and all(type(v) is int and 0<=v<N for v in values)
 for group,spec in GROUPS.items():
  ref=messages[spec['members'][0]][1:1+spec['capacity']]
  assert all(messages[k][1:1+spec['capacity']]==ref for k in spec['members'])
  assert len({messages[k][1+spec['capacity']] for k in spec['members']})>1
 alphabets=load(out/'ALPHABETS.json')['alphabets']; hs=load(out/'HYPOTHESES.json')['hypotheses']
 aliases=load(out/'HYPOTHESES.json')['exact_group_text_aliases']
 trials=[]; counts=Counter(); origin=defaultdict(Counter); alpha=defaultdict(Counter); hits=[]
 event_count=0; postfirst=0; reuse=0; evaluated={}
 for a in alphabets:
  P=a['characters']; B=a['B']
  for h in hs:
   row={'alphabet_id':a['id'],'hypothesis_id':h['id'],'origin':h['origin'],'group':h['group'],
        'crib':h['text'],'length':h['length'],'frame':'c0metadata/c1event0/header15carry/common_reset'}
   absent=[{'index':i,'character':c,'codepoint':'U+%04X'%ord(c)} for i,c in enumerate(h['text']) if c not in P]
   over=h['length']>h['capacity']; row['unsupported_positions']=absent; row['overcapacity']=over
   if absent or over:
    status='UNSUPPORTED_AND_OVERCAPACITY' if absent and over else 'UNSUPPORTED' if absent else 'OVERCAPACITY'
   elif time.monotonic()-started>3600:
    status='UNKNOWN_CAPPED'
   else:
    key=(a['id'],h['group'],h['text'])
    if key in evaluated:
     prior=evaluated[key]; row['alias_of']=prior['hypothesis_id']; row['derived_key']=prior['derived_key']
     status='EXACT_CURRENT_ALIAS'; reuse+=1
    else:
     values=messages[h['members'][0]][1:1+h['length']]
     got=derive([P.index(c) for c in h['text']],values,B)
     row['derived_key']=got; event_count+=len(got['events']); postfirst+=len(got['events'])-1
     status='CRIB_HIT' if got['compatible'] else 'CONTRADICT'
     evaluated[key]=row
     if got['compatible']: hits.append({'alphabet':a,'hypothesis':h,'key':got})
   row['status']=status; counts[status]+=1; origin[h['origin']][status]+=1; alpha[a['id']][status]+=1
   trials.append(row)
 decoded=[]
 for hit in hits:
  a,h,key=hit['alphabet'],hit['hypothesis'],hit['key']; P=a['characters']; D=key['D0']
  for message,values in messages.items():
   text,finaldeck=decrypt_values(values[1:],P,D); reen,state=encrypt_text(text,P,D)
   assert [values[0]]+reen==values and state==finaldeck
   if message in h['members']: assert text.startswith(h['text'])
   decoded.append({'alphabet_id':a['id'],'hypothesis_id':h['id'],'message':message,
    'rho':key['rho'],'D0':D,'c0_metadata':values[0],'full':text,'header':text[:15],'body':text[15:],
    'uncribbed':text[h['length']:] if message in h['members'] else text,
    'ordinary_from_text_reencryption':True,'final_deck':finaldeck,'reading_status':'PENDING_ROOT_HANDOFF'})
 dump(out/'generated/TRIALS.json',{'schema':'all_nominal_transpose_cards83_rows_v1','trials':trials})
 if decoded: dump(out/'generated/READING_HANDOFF.json',{'outputs':decoded})
 accounting={'nominal':len(trials),'status_counts':dict(counts),'by_origin':{k:dict(v) for k,v in origin.items()},
  'by_alphabet':{k:dict(v) for k,v in alpha.items()},'new_eligible_whole_crib_checks':len(evaluated),
  'new_event_constraints_including_identification':event_count,'new_post_first_constraints':postfirst,
  'exact_current_aliases':reuse,'prior_result_reuses':0,'exact_group_text_aliases':aliases,
  'compatible_complete_keys':len(hits),'unknown_free_deck_entries':0,
  'full_outputs':len(decoded),'ordinary_reencryptions':len(decoded),'actually_read_outputs':0,
  'reading_credit':0,'reading_handoff_required':bool(decoded),'unprocessed':counts['UNKNOWN_CAPPED']}
 assert sum(counts.values())==30*598
 status='CRIB_HIT_READING_PENDING' if hits else 'UNCLEAR_CAPPED' if counts['UNKNOWN_CAPPED'] else 'NOTHING'
 dump(out/'ACCOUNTING.json',accounting)
 result={'schema':'tier1_transpose_cards83_result_v1','date':'2026-10-12','status':status,
  'source_pin':prepared['source'],'source_sha256':prepared['source_sha256'],
  'assumptions':ASSUMPTIONS,'fixed_alphabet_count':30,'hypothesis_count':598,'groups':GROUPS,
  'canonical_pin':{'path':CANONICAL,**actual,'snapshot':'generated/INPUT_CANONICAL_messages.json'},
  'four_fresh_exact_rho_fulltext_controls':'4/4 PASS before first canonical access',
  'counts':accounting,'interpretation':'Only this exact book/P/crib/rho/frame tuple is contradicted; no broader family exclusion, no independent shared-prefix confirmation, no solve',
  'readable_uncribbed_FI_EN':'PENDING ROOT READING' if decoded else '0 candidates/0 outputs; no reading performed or credit',
  'source_unchanged_after_controls_and_actual_access':sha(Path(__file__).read_bytes())==prepared['source_sha256'],
  'runtime_seconds':round(time.monotonic()-started,6),'python_version':sys.version,
  'control_vs_recovery':'Synthetic implementation checks, not a reopened fitted-key recovery campaign'}
 dump(out/'RESULT.json',result)
 (out/'KEY_TRIAL_ROWS.md').write_text(
  '# Direct-card transpose-list83\n\nStatus: '+status+'.\n\n'
  'Every nominal tuple, complete rho/D0, all known-event equations, contradiction witness, unsupported positions and aliases is retained in manifest-pinned ignored generated/TRIALS.json. Full fixed P/C/B orders are in ALPHABETS.json. Ordinary decryptions, if any, are in generated/READING_HANDOFF.json for actual reading.\n\n'
  'This is the direct-card channel, with c0 metadata, c1 event0, 15 text-header events and state carry. No trim/pad/fit/rotation enumeration. Shared openings repeat constraints; nothing here independently confirms a crib.\n\n'
  'Counts: '+json.dumps(dict(counts),sort_keys=True)+'. New whole-crib checks: '+str(len(evaluated))+'. Complete hits: '+str(len(hits))+'. Full outputs: '+str(len(decoded))+'. Actual reading credit:0.\n',encoding='utf-8',newline='\n')
 assert result['source_unchanged_after_controls_and_actual_access']
 finish_manifest(out)
 print(json.dumps({'stage':'run','status':status,'counts':dict(counts),'new_checks':len(evaluated),
  'compatible_keys':len(hits),'outputs':len(decoded),'reading_credit':0,'out':str(out)}))

def verify(out):
 manifest=load(out/'MANIFEST.json'); checked=0
 for pin in manifest['files']:
  actual=file_pin(out/pin['path'])
  assert all(actual[k]==pin[k] for k in ('bytes','sha256')),pin['path']; checked+=1
 assert sum(p['bytes'] for p in manifest['files'])==manifest['total_bytes']
 print(json.dumps({'stage':'verify','status':'PASS','files':checked,'total_bytes':manifest['total_bytes'],
  'manifest':file_pin(out/'MANIFEST.json'),'reran_experiment':False}))

def main():
 parser=argparse.ArgumentParser(); parser.add_argument('--root',type=Path,default=Path('.'))
 parser.add_argument('--out',type=Path,required=True); parser.add_argument('--stage',choices=('prepare','run','verify'),required=True)
 args=parser.parse_args(); root=args.root.resolve(); out=args.out.resolve()
 if args.stage=='prepare': prepare(root,out)
 elif args.stage=='run': run(root,out)
 else: verify(out)
if __name__=='__main__': main()

