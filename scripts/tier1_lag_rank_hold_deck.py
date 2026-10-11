"""Eight literal keywords: swap-to-hold, then tail rotate by OLD previous rank.

Tier1 direct decryption, no fitting/scoring/null. prepare never reads Eyes.
All I/O is exact and restricted; guarded AST loads only three pure definitions.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import itertools
import json
import re
import shutil
import sys
import time
import unicodedata
from pathlib import Path

FAMILY = 'keyword-lag-rank-held-deck'
RESULT_DIR = 'results/tier1_lag_rank_hold_deck_20261011'
SCRIPT_NAME = 'scripts/tier1_lag_rank_hold_deck.py'
HELPER = 'scripts/tier1_keyword_autokey.py'
HELPER_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE = 'data/derived/messages.json'
EYE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
PRIOR = ['tier1_plaintext_feedback_autokey_20261010', 'tier1_keyword_rank_deck_20261010', 'tier1_shared_swap_complete82_20261011']
RECEIPTS = [f'results/{family}/{name}.json' for family in PRIOR for name in ['INPUTS', 'RESULT']]
STARTERS = ['LUMIKKI', 'KOLMISILMÄ', 'NOITA', 'SAMPO', 'KALEVALA', 'VÄINÄMÖINEN', 'ILMARINEN', 'LOUHI']
INVENTORY_SHA = 'e234e0652f8f178bf32c1eec91a194013a7f1cb6dd3f593e617731e84026817d'
RULE_ID = 'emit-D-r__swap-0-r__rotate-tail-left-OLD-prev-rank__prev-rank-r'
METHOD = {
 'family': FAMILY, 'source': 'Invented direct-key adaptation; no Noita authorship or historical encoder claim.',
 'keys': 'Exactly first8 unchanged original normalized starter words; one independent literal word each.',
 'D': 'Existing alphabet(K,numeric_mixed): dedup ord(c)%83, then remaining0..82.',
 'P82': 'Dedup normalized keyword characters, then remaining complete82 Unicode-sorted inventory.',
 'ranks': 'Ordinary plaintext character P82[r-1] has physical rank r=1..82.',
 'reset': 'Reset D and prev_rank=0 once per original message; forward only.',
 'step': 'Read/emit D[r]; swap0/r; rotate ONLY D[1:] left by OLD prev_rank modulo82; finally prev_rank=r.',
 'reserved': 'Observed rank0 renders [UNKNOWN]; swap0/0, rotate tail by OLD prev_rank, then set prev_rank=0. No skipping or guesses.',
 'framing': 'c0 is decoded card, not metadata/IV. All16 header events update D and previous-rank memory. Body=full[16:], no reset.',
 'isomorphism': 'Left-label substitution commutes with identical rank actions given matching prior-rank memory; plaintext interpretation also needs matching P82. Different memory contexts are not covered.',
 'no_adjacent_repeat': 'Emitted card remains at hold0; tail rotation fixes0; ordinary ranks1..82 exclude the last output.',
 'reach': 'All82 nonhold cards are selectable now; old hold card moves into tail after any ordinary action and is selectable next.',
 'success': 'Substantive coherent Finnish/English under one fixed supplied-word rule, exact ordinary plaintext reencryption. Printable validity and tiny words are not SIGNAL.',
 'inspection': 'ALL8x9 FULL/header16/carried-body outputs, every UNKNOWN retained; no score selection.',
 'limits': 'One finite direct-key recipe; no family-wide exclusion, no flatness/mod101 or allEye-isomorphism claim. All9 public and exposed.',
 'settings_per_word': 1, 'nulls': 0, 'p_value': None, 'fitting': False,
}


def sha(data):
 return hashlib.sha256(data).hexdigest()


def pin(path):
 data=Path(path).read_bytes()
 return {'path':str(path), 'bytes':len(data), 'sha256':sha(data)}


def jread(path):
 return json.loads(Path(path).read_text('utf-8-sig'))


def jwrite(path,obj):
 Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf-8')


def fingerprint(value):
 return sha(json.dumps(value,ensure_ascii=True,separators=(',',':')).encode())


def guarded_helper(path):
 data=Path(path).read_bytes()
 assert sha(data)==HELPER_SHA, 'Pinned helper changed'
 tree=ast.parse(data.decode('utf-8-sig'))
 selected=[]; defs={}
 for name in ['normalize','alphabet','invert']:
  nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
  assert len(nodes)==1
  selected.extend(nodes)
  defs[name]=sha(ast.dump(nodes[0],include_attributes=False).encode())
 env={'unicodedata':unicodedata}
 exec(compile(ast.Module(body=selected,type_ignores=[]),str(path),'exec'),env)
 return env, {'source':pin(path),'definitions':list(defs),'AST_sha256':defs,'whole_module_executed':False,'transitive_reads_or_imports':False}


def derive(key,base,helper):
 D=helper['alphabet'](key['normalized'],'numeric_mixed')
 P=''.join(dict.fromkeys(key['normalized']))
 assert all(ch in base for ch in P)
 P+=''.join(ch for ch in base if ch not in P)
 assert sorted(D)==list(range(83)) and len(P)==len(set(P))==82
 return {'key_id':key['id'],'literal':key['literal'],'normalized':key['normalized'],'D':D,'P82':P,'initial_prev_rank':0,'rule_id':RULE_ID,'tuple_sha256':fingerprint([D,P,RULE_ID,0])}


def state(model):
 return {'D':model['D'][:],'prev_rank':0,'events':0}


def clone(s):
 return {'D':s['D'][:],'prev_rank':s['prev_rank'],'events':s['events']}


def step(s,r):
 D=s['D'][:]; n=len(D)-1
 assert n>=1 and 0<=r<=n and 0<=s['prev_rank']<=n
 emitted=D[r]
 D[0],D[r]=D[r],D[0]
 k=s['prev_rank']%n
 tail=D[1:]
 D=[D[0]]+tail[k:]+tail[:k]
 return emitted,{'D':D,'prev_rank':r,'events':s['events']+1}


def oracle_step(s,r):
 # Independent position-dictionary construction, no slicing/step call.
 n=len(s['D'])-1
 positions={i:card for i,card in enumerate(s['D'])}
 emitted=positions[r]
 positions[0],positions[r]=positions[r],positions[0]
 old=s['prev_rank']
 gathered={0:positions[0]}
 for new in range(1,n+1):
  gathered[new]=positions[1+(new-1+old)%n]
 return emitted,{'D':[gathered[i] for i in range(n+1)],'prev_rank':r,'events':s['events']+1}


def undo_deck(next_state,r,old_prev):
 # Previous memory is explicit: the full update overwrites it and is not claimed bijective.
 D=next_state['D'][:]; n=len(D)-1; k=old_prev%n
 tail=D[1:]
 if k:tail=tail[-k:]+tail[:-k]
 D=[D[0]]+tail
 D[0],D[r]=D[r],D[0]
 return D


def encode_ranks(ranks,initial):
 s=clone(initial); out=[]
 for r in ranks:
  c,s=step(s,r);out.append(c)
 return out,s


def encode_text(text,model,initial=None):
 assert all(ch in model['P82'] for ch in text)
 return encode_ranks([model['P82'].index(ch)+1 for ch in text],state(model) if initial is None else initial)


def decode(values,model,initial=None):
 s=state(model) if initial is None else clone(initial)
 ranks=[]; chars=[]; states=[clone(s)]
 for c in values:
  r=s['D'].index(c)
  ranks.append(r);chars.append(model['P82'][r-1] if r else None)
  emitted,s=step(s,r); assert emitted==c
  states.append(clone(s))
 return {'ranks':ranks,'chars':chars,'states':states,'end':clone(s)}


def render(chars):
 return ''.join('[UNKNOWN]' if ch is None else ch for ch in chars)


def controls(models):
 counts={'tiny_oracle_sequences':0,'tiny_inverse_steps':0,'known_text_full_roundtrips':0,'known_text_carried_body_roundtrips':0,'conditional_label_isomorphs':0,'full83_noadj_pairs':0,'all83_reach_checks':0,'reserved_memory_checks':0}
 witnesses=[]
 for size in [2,3,4]:
  for perm in itertools.permutations(range(size)):
   for old in range(size):
    init={'D':list(perm),'prev_rank':old,'events':0}
    for length in range(4):
     for ranks in itertools.product(range(size),repeat=length):
      a=clone(init);b=clone(init);wire=[]
      for rank in ranks:
       c,nxt=step(a,rank);d,oracle=oracle_step(b,rank)
       assert c==d and nxt==oracle
       assert undo_deck(nxt,rank,a['prev_rank'])==a['D']
       counts['tiny_inverse_steps']+=1
       wire.append(c);a=nxt;b=oracle
      # Independent literal locate/read oracle from emitted wire.
      b=clone(init);recovered=[]
      for card in wire:
       rank=next(i for i,v in enumerate(b['D']) if v==card)
       recovered.append(rank);_,b=oracle_step(b,rank)
      assert tuple(recovered)==ranks and a==b
      counts['tiny_oracle_sequences']+=1
 texts=[
  'HEADER STATE 16! This is a known supplied English plaintext. Read every mark, digit123 and shared reset.',
  'OTSIKKO TILA 16! Tämä on tunnettu suomenkielinen teksti. ÅÄÖ ja åäö säilyvät, eikä mitään ohiteta.',
 ]
 for model in models:
  for text in texts:
   wire,end=encode_text(text,model)
   dec=decode(wire,model)
   assert dec['chars']==list(text) and dec['end']==end
   assert all(a!=b for a,b in zip(wire,wire[1:]))
   assert encode_text(text,model)[0]==wire
   carried=dec['states'][16]
   body=decode(wire[16:],model,carried)
   assert body['chars']==dec['chars'][16:] and body['end']==end
   assert encode_text(text[16:],model,carried)[0]==wire[16:]
   assert decode(wire[16:],model)['chars']!=list(text[16:]), 'Synthetic warmup must exercise state'
   counts['known_text_full_roundtrips']+=1
   counts['known_text_carried_body_roundtrips']+=1
   witnesses.append({'key_id':model['key_id'],'text':text,'wire':wire,'after_header16_state':carried,'decoded_body':render(body['chars'])})
  sigma=lambda c:(3*c+11)%83
  other=dict(model,D=[sigma(c) for c in model['D']])
  ranks=[1+(11*t*t+7*t)%82 for t in range(180)]
  w,s=encode_ranks(ranks,state(model));v,z=encode_ranks(ranks,state(other))
  assert v==[sigma(c) for c in w] and z['D']==[sigma(c) for c in s['D']] and z['prev_rank']==s['prev_rank']
  # Matching memory is necessary to assert the same action update.
  for old in [0,17,82]:
   a=state(model);b=state(other);a['prev_rank']=b['prev_rank']=old
   w,s=encode_ranks(ranks,a);v,z=encode_ranks(ranks,b)
   assert v==[sigma(c) for c in w] and z['D']==[sigma(c) for c in s['D']]
  counts['conditional_label_isomorphs']+=1
  first=set()
  for r in range(1,83):
   c,s=step(state(model),r);first.add(c)
   assert s['D'][0]==c
   for q in range(1,83):
    d,z=step(s,q);assert d!=c
    counts['full83_noadj_pairs']+=1
  assert len(first)==82 and model['D'][0] not in first
  _,s=step(state(model),1)
  r=s['D'].index(model['D'][0]);assert r>=1
  assert step(s,r)[0]==model['D'][0]
  counts['all83_reach_checks']+=1
  a=state(model);a['prev_rank']=17
  c,b=step(a,0)
  assert c==a['D'][0] and b['prev_rank']==0
  assert b['D'][1:]==a['D'][18:]+a['D'][1:18]
  assert decode([model['D'][0]],model)['chars']==[None]
  assert decode([],model)['chars']==[] and encode_text('',model)[0]==[]
  counts['reserved_memory_checks']+=1
 # OLD-vs-current-rank fixture distinguishes this exact convention.
 a={'D':list(range(5)),'prev_rank':1,'events':0}
 c,b=step(a,3)
 assert (c,b['D'],b['prev_rank'])==(3,[3,2,0,4,1],3)
 return {'passed':True,'counts':counts,'literal_OLD_memory_fixture':{'before':a,'rank':3,'after':b},'known_text_witnesses':witnesses,'not_unknown_key_recovery':True}


def duplicate_preflight(repo):
 sources={name:jread(repo/name) for name in RECEIPTS}
 feedback=sources[f'results/{PRIOR[0]}/INPUTS.json']['method_declared_before_this_decoding']
 rank=sources[f'results/{PRIOR[1]}/INPUTS.json']['protocol']
 shared=sources[f'results/{PRIOR[2]}/INPUTS.json']['method']
 assert 'p[t-L]' in feedback['decode'] and 'insert' in rank['update'].lower()
 assert 'swapped[B[i]]' in shared['update']
 pattern=re.compile(r'lag.?rank|prev_rank|previous plaintext rank|rank.mask|plaintext.feedback|shared.B',re.I)
 hits={}
 for name in ['notes/IDEAS.md','data/research-map.json']:
  hits[name]=[{'line':i,'text':line[:1200]} for i,line in enumerate((repo/name).read_text('utf-8').splitlines(),1) if pattern.search(line)]
 return {'exact_prior_test_found':False,'scope':'Exact current ledger/map and six named receipts; no filesystem search.',
 'reason':'Feedback changes modular key by prior plaintext; rank-mask deck removes/inserts at endpoints; shared-B gathers one fixed keyword permutation. Proposed update swaps then rotates tail by OLD decoded-rank memory, which these rules lack.',
 'related_methods':{'feedback':feedback,'repeating_rank_mask':rank,'shared_B':shared},
 'ledger_map_hits':hits,'own_proposal_is_not_prior_execution':True}


def regenerate(out):
 dest=out.as_posix()
 return {'prepare':f'python {SCRIPT_NAME} --repo . --out {dest} --stage prepare',
 'run':f'python {SCRIPT_NAME} --repo . --out {dest} --stage run',
 'inspection':'Manually read every FULL/header/body entry in generated/TRANSCRIPTS.txt; record all72 identities and coherent-passage disposition in generated/INSPECTION.json.',
 'finalize':f'python {SCRIPT_NAME} --repo . --out {dest} --stage finalize'}


def prepare(repo,out):
 out.mkdir(parents=True,exist_ok=True);gen=out/'generated';gen.mkdir(exist_ok=True)
 helper,hpin=guarded_helper(repo/HELPER)
 packet_path=repo/PACKET;packet_pin=pin(packet_path)
 assert packet_pin['sha256']==PACKET_SHA and packet_pin['bytes']==765762
 keys=jread(packet_path)['keys'][:8]
 assert [k['normalized'] for k in keys]==STARTERS
 assert [k['id'] for k in keys]==[f'K{i:04d}' for i in range(1,9)]
 for key in keys:assert helper['normalize'](key['literal'])==key['normalized']
 duplicate=duplicate_preflight(repo)
 assert not duplicate['exact_prior_test_found']
 previous=jread(repo/f'results/{PRIOR[2]}/INPUTS.json')
 base=previous['guarded_sources']['inventory']['exact_inventory']
 assert len(base)==len(set(base))==82 and ''.join(sorted(base))==base and sha(base.encode())==INVENTORY_SHA
 models=[derive(k,base,helper) for k in keys]
 representatives={};aliases=[]
 for model in models:
  fp=model['tuple_sha256']
  model['alias_of']=representatives.get(fp)
  if fp not in representatives:representatives[fp]=model['key_id']
  else:aliases.append({'key_id':model['key_id'],'alias_of':model['alias_of']})
 fixture=controls(models)
 own_path=Path(__file__).resolve();snapshot=gen/'EXECUTED_SCRIPT.py'
 shutil.copyfile(own_path,snapshot)
 jwrite(gen/'MODELS.json',models);jwrite(gen/'FIXTURES.json',fixture);jwrite(gen/'DUPLICATE_PREFLIGHT.json',duplicate)
 inputs={'date':'2026-10-11','phase':'prepared_controls_passed_before_Eye','Eye_input_accessed':False,'tier':1,
 'owned_paths':[SCRIPT_NAME,RESULT_DIR+'/'],'exact_read_allowlist':DOCS+RECEIPTS+[HELPER,PACKET,EYE,'own new script/result files only'],
 'method':METHOD,'source_pins':{name:pin(repo/name) for name in DOCS+RECEIPTS},'guarded_helper':hpin,
 'keyword_packet':packet_pin,'key_subset':'First8 entries ONLY; no later key used. Whole public packet pinned as supplied.',
 'inventory':{'literal':base,'bytes':len(base.encode()),'sha256':INVENTORY_SHA,'source':'exact_inventory field of allowed shared-B INPUTS; no transitive source read'},
 'counts_before_Eye':{'literal_rows':8,'distinct_D_P_rule_prev_tuples':len(representatives),'aliases':len(aliases),'candidate_message_frames':9*len(representatives),'Eye_transforms':0},
 'aliases':aliases,'controls':{'passed':fixture['passed'],'counts':fixture['counts'],'not_unknown_key_recovery':True},
 'duplicate_disposition':{'exact_prior_test_found':False,'reason':duplicate['reason'],'details':'generated/DUPLICATE_PREFLIGHT.json'},
 'original_execution_source':pin(snapshot),'current_source':pin(own_path),'regeneration':regenerate(Path(RESULT_DIR)),
 'dependencies':['Python3.12 standard library only'],'RNG_seeds':[],'privacy':'No private fixture/raw/truth/scratch or broad filesystem search. No downloaded/game/Lua/source execution. Only selected pure AST helper definitions compiled.',
 'all_nine_already_public_not_blinded':True}
 jwrite(out/'INPUTS.json',inputs)
 print(json.dumps({'prepared':True,'controls':fixture['counts'],'distinct_models':len(representatives),'aliases':len(aliases),'Eye_accessed':False,'script_sha256':inputs['current_source']['sha256']},ensure_ascii=False))


def run(repo,out):
 begin=time.perf_counter();gen=out/'generated';inputs=jread(out/'INPUTS.json')
 assert inputs['controls']['passed'] and not inputs['duplicate_disposition']['exact_prior_test_found']
 assert pin(Path(__file__).resolve())['sha256']==inputs['original_execution_source']['sha256'], 'Source changed after controls'
 fixture=jread(gen/'FIXTURES.json');assert fixture['passed']
 models=jread(gen/'MODELS.json')
 epin=pin(repo/EYE);assert epin['sha256']==EYE_SHA
 packet=jread(repo/EYE)['messages']
 assert isinstance(packet,dict) and len(packet)==9
 messages=[(mid,rec['values']) for mid,rec in packet.items()]
 assert sorted(len(v) for _,v in messages)==sorted([99,103,118,102,137,124,119,120,114])
 assert all(type(c) is int and 0<=c<83 for _,v in messages for c in v)
 assert set(c for _,v in messages for c in v)==set(range(83))
 assert all(a!=b for _,v in messages for a,b in zip(v,v[1:]))
 cases=[];transcripts=[];lines=[];rows=[]
 totals={'new_actual_literal_family_key_pairs':0,'distinct_models_executed':0,'message_frames':0,'full_slots':0,'header_slots':0,'body_slots':0,'UNKNOWN_full':0,'UNKNOWN_header':0,'UNKNOWN_body':0,'all_valid_full_frames_NOT_SIGNAL':0,'all_valid_body_frames_NOT_SIGNAL':0,'wire_full_replays':0,'wire_carried_body_replays':0,'ordinary_full_reencryptions':0,'ordinary_carried_body_reencryptions':0,'carried_body_decode_matches':0}
 for model in models:
  row={'key_id':model['key_id'],'literal':model['literal'],'normalized':model['normalized'],'tuple_sha256':model['tuple_sha256'],'independent_keys':1,'alias_of':model['alias_of'],'actual_frames':0,'full_slots':0,'body_slots':0,'UNKNOWN_full':0,'UNKNOWN_body':0,'all_valid_full':0,'all_valid_body':0,'inspection_status':'PENDING','coherent_passages':None}
  if model['alias_of']:
   row['execution_status']='REUSED_ALIAS_NO_NEW_TRIAL';rows.append(row);continue
  totals['new_actual_literal_family_key_pairs']+=1;totals['distinct_models_executed']+=1
  row['execution_status']='EXECUTED_ONE_FIXED_RULE'
  lines.append(f"=== {model['key_id']} {model['normalized']} ===")
  for mid,values in messages:
   dec=decode(values,model); chars=dec['chars'];ranks=dec['ranks'];header_state=dec['states'][16]
   body=chars[16:]; unknown=[i for i,ch in enumerate(chars) if ch is None]
   assert all(i==0 for i in unknown), 'No-adj input excludes later held-card observations'
   wire,end=encode_ranks(ranks,state(model));assert wire==values and end==dec['end']
   bwire,bend=encode_ranks(ranks[16:],header_state);assert bwire==values[16:] and bend==dec['end']
   carried=decode(values[16:],model,header_state)
   assert carried['chars']==body and carried['ranks']==ranks[16:] and carried['end']==dec['end']
   full_valid=not unknown;body_valid=all(ch is not None for ch in body)
   if full_valid:assert encode_text(''.join(chars),model)[0]==values
   if body_valid:assert encode_text(''.join(body),model,header_state)[0]==values[16:]
   case={'case_id':f"{model['key_id']}/{mid}",'key_id':model['key_id'],'message_id':mid,'full_slots':len(values),'header_slots':16,'body_slots':len(body),'UNKNOWN_full':len(unknown),'UNKNOWN_header':sum(i<16 for i in unknown),'UNKNOWN_body':sum(i>=16 for i in unknown),'unknown_full_positions':unknown,'full_valid_NOT_SIGNAL':full_valid,'body_valid_NOT_SIGNAL':body_valid,'wire_full_exact':True,'wire_carried_body_exact':True,'ordinary_full_exact':True if full_valid else None,'ordinary_carried_body_exact':True if body_valid else None,'carried_body_decode_exact':True,'cipher_sha256':fingerprint(values),'ranks_sha256':fingerprint(ranks),'full_text_sha256':sha(render(chars).encode()),'body_text_sha256':sha(render(body).encode())}
   cases.append(case)
   transcripts.append(dict(case,normalized_key=model['normalized'],full=render(chars),header=render(chars[:16]),body=render(body),full_character_slots=chars,physical_ranks=ranks,after_header16_state=header_state,final_state=dec['end']))
   lines.extend([f"--- {mid} full_slots={len(values)} UNKNOWN={unknown} ---",'FULL   '+json.dumps(render(chars),ensure_ascii=False),'HEADER '+json.dumps(render(chars[:16]),ensure_ascii=False),'BODY   '+json.dumps(render(body),ensure_ascii=False)])
   for k in ['full_slots','body_slots','UNKNOWN_full','UNKNOWN_body']:row[k]+=case[k]
   row['actual_frames']+=1;row['all_valid_full']+=int(full_valid);row['all_valid_body']+=int(body_valid)
   totals['message_frames']+=1
   for k in ['full_slots','header_slots','body_slots','UNKNOWN_full','UNKNOWN_header','UNKNOWN_body']:totals[k]+=case[k]
   totals['all_valid_full_frames_NOT_SIGNAL']+=int(full_valid);totals['all_valid_body_frames_NOT_SIGNAL']+=int(body_valid)
   totals['wire_full_replays']+=1;totals['wire_carried_body_replays']+=1;totals['carried_body_decode_matches']+=1
   totals['ordinary_full_reencryptions']+=int(full_valid);totals['ordinary_carried_body_reencryptions']+=int(body_valid)
  rows.append(row)
 jwrite(gen/'CASE_COUNTS.json',cases);jwrite(gen/'KEY_COUNTS.json',rows);jwrite(gen/'TRANSCRIPTS.json',transcripts)
 (gen/'TRANSCRIPTS.txt').write_text('\n'.join(lines)+'\n','utf-8')
 inputs['phase']='executed_pending_manual_ALL_reading';inputs['Eye_input_accessed']=True
 inputs['Eye']={'source':epin,'numeric_support':'Identity integers0..82, all83 present; no recoding','message_ids':[mid for mid,_ in messages],'lengths':[len(v) for _,v in messages],'no_adjacent_repeats':True,'all_nine_exposed':True}
 jwrite(out/'INPUTS.json',inputs)
 result={'date':'2026-10-11','tier':1,'status':'UNCLEAR_PENDING_MANUAL_READING','method':METHOD,'literal_rows':len(models),'distinct_tuples':len(set(m['tuple_sha256'] for m in models)),'derived_aliases':sum(bool(m['alias_of']) for m in models),'totals':totals,'rows':rows,'controls':inputs['controls'],'original_execution_source':inputs['original_execution_source'],'Eye':inputs['Eye'],'regeneration':inputs['regeneration'],'elapsed_decoder_seconds':time.perf_counter()-begin,'nulls':0,'p_value':None,'limitations':METHOD['limits']}
 jwrite(out/'RESULT.json',result)
 print(json.dumps({'executed':True,'status':result['status'],'totals':totals},ensure_ascii=False))


def manifest(out):
 return [pin(path)|{'path':str(path.relative_to(out)).replace('\\','/')} for path in sorted((out/'generated').iterdir()) if path.is_file()]


def finalize(out):
 gen=out/'generated';inputs=jread(out/'INPUTS.json');result=jread(out/'RESULT.json');inspection=jread(gen/'INSPECTION.json')
 cases=jread(gen/'CASE_COUNTS.json');models=jread(gen/'MODELS.json')
 assert set(inspection['case_ids'])==set(c['case_id'] for c in cases) and len(inspection['case_ids'])==len(cases)
 assert inspection['all_full_header_body_read'] is True and inspection['UNKNOWNs_retained'] is True
 assert inspection['selection']=='ALL executed cases; no scoring, filtering or backfill'
 assert inspection['coherent_passages']==0, 'A possible readable passage requires immediate escalation, not negative finalize'
 assert pin(Path(__file__).resolve())['sha256']==inputs['original_execution_source']['sha256']
 rows=jread(gen/'KEY_COUNTS.json')
 for row in rows:
  if not row['alias_of']:
   row['inspection_status']='ALL9_FULL_HEADER_BODY_READ';row['coherent_passages']=0;row['status']='NOTHING_FOR_THIS_LITERAL_RULE'
  else:row['inspection_status']='REUSED_ALIAS';row['status']='REUSED_DERIVED_CONSTRUCTION'
 jwrite(gen/'KEY_COUNTS.json',rows)
 result['status']='NOTHING';result['rows']=rows;result['inspection']=inspection
 result['inspected_full_outputs']=len(cases);result['coherent_passages']=0
 result['totals']['inspected_full_header_body_outputs']=len(cases)
 result['totals']['coherent_passages']=0
 result['generated_manifest']=manifest(out)
 result['final_script']=pin(Path(__file__).resolve())
 result['numeric_line']=f"NOTHING: {result['literal_rows']} literal rows / {result['distinct_tuples']} distinct tuples / {result['derived_aliases']} aliases; {result['totals']['message_frames']} full/header/body outputs read; {result['totals']['UNKNOWN_full']} UNKNOWN full / {result['totals']['UNKNOWN_body']} UNKNOWN body; 0 coherent; wire {result['totals']['wire_full_replays']} full + {result['totals']['wire_carried_body_replays']} body; ordinary {result['totals']['ordinary_full_reencryptions']} full + {result['totals']['ordinary_carried_body_reencryptions']} body."
 inputs['phase']='final_ALL_manual_reading_complete';inputs['final_script']=result['final_script'];inputs['generated_manifest']=result['generated_manifest']
 jwrite(out/'INPUTS.json',inputs);jwrite(out/'RESULT.json',result)
 lines=['# Lag-rank held deck - literal key rows','', 'One supplied word per row; exactly one forward/reset rule. c0 decoded, header16 state carried. All-valid printable output is expected, not evidence.','', '| Key ID | Normalized literal | Independent keys | Distinct / alias | Frames read | UNKNOWN full / body | Result |','| --- | --- | ---: | --- | ---: | ---: | --- |']
 for row in rows:
  lines.append(f"| {row['key_id']} | {row['normalized']} | 1 | {row['alias_of'] or 'distinct'} | {row['actual_frames']} | {row['UNKNOWN_full']} / {row['UNKNOWN_body']} | {row['status']} |")
 lines.extend(['','Full per-output slots, exact numerical roundtrips, preserved UNKNOWN events and every full/header/body string are in ignored generated/ with hashes in RESULT.json. No fitted keys, nulls, p-value, alternative frame or family-wide exclusion.'])
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n','utf-8')
 assert (out/'INPUTS.json').stat().st_size<1048576 and (out/'RESULT.json').stat().st_size<1048576
 print(result['numeric_line'])
 print(json.dumps({'compact':[pin(out/name) for name in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']],'script':result['final_script'],'generated_artifacts':len(result['generated_manifest']),'generated_bytes':sum(p['bytes'] for p in result['generated_manifest'])},ensure_ascii=False))


def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--repo',type=Path,default=Path('.'))
 parser.add_argument('--out',type=Path,default=Path(RESULT_DIR))
 parser.add_argument('--stage',choices=['prepare','run','finalize'],required=True)
 args=parser.parse_args();repo=args.repo.resolve();out=args.out.resolve()
 if args.stage=='prepare':prepare(repo,out)
 elif args.stage=='run':run(repo,out)
 else:finalize(out)


if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf-8')
 main()
