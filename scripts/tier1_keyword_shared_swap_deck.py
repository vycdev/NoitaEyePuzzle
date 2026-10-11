"""Single Finnish30 shared-B keyword swap deck. Standard library; no fitting.
Prepare-only runs controls without Eye access. Run consumes pinned preparation.
Finalize records manual inspection of an exact transcript without decoding again.
"""
from __future__ import annotations
import argparse, ast, hashlib, itertools, json, unicodedata
from collections import Counter, deque
from pathlib import Path
OUT='results/tier1_keyword_shared_swap_deck_20261011'
KEYS='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
KEY_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_LF_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
EYES='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
ALPHABET='ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
DOCS=['AGENTS.md','notes/IDEAS.md','data/research-map.json','notes/SOLVE_GOAL.md']
STARTER_IDS=['K0001','K0002','K0003','K0004','K0005','K0006','K0007','K0008']
READ_CAP=216

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p,name=None):
 b=p.read_bytes();return {'path':name or str(p),'bytes':len(b),'sha256':sha(b)}
def save(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n',encoding='utf-8')

def helpers(root):
 p=root/HELPER;raw=p.read_bytes();lf=raw.replace(b'\r\n',b'\n');assert sha(lf)==HELPER_LF_SHA
 tree=ast.parse(lf.decode('utf-8-sig'));names=['normalize','alphabet','invert']
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in nodes}==set(names) and all(not n.decorator_list for n in nodes)
 forbidden={'open','exec','eval','compile','__import__','read_text','read_bytes'}
 for n in nodes:
  assert not any(isinstance(a,(ast.Import,ast.ImportFrom)) for a in ast.walk(n))
  for a in ast.walk(n):
   if isinstance(a,ast.Call):
    assert not(isinstance(a.func,ast.Name) and a.func.id in forbidden)
    assert not(isinstance(a.func,ast.Attribute) and a.func.attr in forbidden)
 env={'unicodedata':unicodedata};exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),str(p)+':guarded-defs','exec'),env)
 return env,{'source':pin(p,HELPER),'canonical_LF_sha256':sha(lf),'loaded_pure_definitions':names,
             'AST_sha256':{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes},'whole_module_CLI_context_input_readers_executed':False}

def cycles(B):
 assert B[0]==0 and sorted(B)==list(range(len(B)));seen={0};result=[]
 for first in range(1,len(B)):
  if first in seen:continue
  j=first;c=[]
  while j not in seen:c.append(j);seen.add(j);j=B[j]
  assert j==first;result.append(c)
 return result

def reachable(B,S):
 selected=set(S);touched=[c for c in cycles(B) if selected.intersection(c)]
 return ({0} if selected else set()).union(*(set(c) for c in touched))

def derive(row,h):
 k=row['normalized'];assert k and h['normalize'](row['literal'])==k
 assert sha(k.encode())==row['normalization_sha256']
 D=h['alphabet'](k,'numeric_mixed');P=''.join(dict.fromkeys(c for c in k if c in ALPHABET));P+=''.join(c for c in ALPHABET if c not in P)
 B=[0]+sorted(range(1,83),key=lambda i:(ord(k[(i-1)%len(k)]),i))
 assert len(P)==len(set(P))==30 and set(P)==set(ALPHABET) and sorted(D)==list(range(83))
 return {'id':row['id'],'D':D,'P':P,'B':B}

def step(D,p,B):
 d=list(D);d[0],d[p]=d[p],d[0];return [d[i] for i in B]

def oracle_step(D,p,B):
 destination={old:new for new,old in enumerate(B)};result=[None]*len(D)
 for old,card in enumerate(D):
  middle=p if old==0 else 0 if old==p else old;result[destination[middle]]=card
 assert None not in result;return result

def encode_ranks(ranks,D,B,oracle=False):
 d=list(D);wire=[];op=oracle_step if oracle else step
 for p in ranks:wire.append(d[p]);d=op(d,p,B)
 return wire,d

def encode_text(text,D,P,B):
 assert all(c in P for c in text);return encode_ranks([1+P.index(c) for c in text],D,B)

def decode(wire,D,P,B,oracle=False):
 d=list(D);ranks=[];plain=[];header=None;op=oracle_step if oracle else step
 for t,c in enumerate(wire):
  p=d.index(c);ranks.append(p);plain.append(P[p-1] if 1<=p<=len(P) else None);d=op(d,p,B);assert d[0]==c
  if t==15:header=list(d)
 return {'plain':plain,'ranks':ranks,'final_deck':d,'after_header16':header}

def render(plain):return ''.join('[UNKNOWN]' if c is None else c for c in plain)

def reach_oracle(B,S):
 start=tuple(range(len(B)));seen={start};q=deque([start]);emitted=set()
 while q:
  d=q.popleft()
  for p in S:
   emitted.add(d[p]);next_d=tuple(oracle_step(d,p,B))
   if next_d not in seen:seen.add(next_d);q.append(next_d)
 return emitted,len(seen)

def fixtures(items):
 tiny=capacity=states=0
 for n in [3,4,5]:
  for tail in itertools.permutations(range(1,n)):
   B=[0]+list(tail)
   for mask in range(1,1<<(n-1)):
    S=[i for i in range(1,n) if mask&(1<<(i-1))];actual,count=reach_oracle(B,S)
    assert actual==reachable(B,S);capacity+=1;states+=count
    for length in range(4):
     for ranks in itertools.product(S,repeat=length):
      for D in [list(range(n)),list(reversed(range(n)))]:
       wire,end=encode_ranks(ranks,D,B);assert (wire,end)==encode_ranks(ranks,D,B,True)
       assert all(a!=b for a,b in zip(wire,wire[1:]));d=list(D);back=[]
       for c in wire:back.append(d.index(c));d=oracle_step(d,back[-1],B)
       assert back==list(ranks) and d==end;tiny+=1
 full=invalid=0
 samples=['T\u00c4M\u00c4 ON TUNNETTU AVAIN NOITA JA SAMPO \u00c5\u00c4\u00d6','THIS IS A KNOWN KEY THE EYES HAVE A MESSAGE']
 for x in items:
  D,P,B=x['D'],x['P'],x['B'];header=''.join(P[i%30] for i in range(16))
  for body in samples:
   text=header+body;wire,end=encode_text(text,D,P,B);ranks=[1+P.index(c) for c in text]
   assert (wire,end)==encode_ranks(ranks,D,B,True);d=decode(wire,D,P,B);assert d==decode(wire,D,P,B,True)
   assert d['plain']==list(text) and d['ranks']==ranks and d['final_deck']==end
   assert encode_text(body,d['after_header16'],P,B)[0]==wire[16:]
   assert all(a!=b for a,b in zip(wire,wire[1:]))
   assert encode_text(text,[(c+17)%83 for c in D],P,B)[0]==[(c+17)%83 for c in wire]
   assert encode_text(header+body[::-1],D,P,B)[0][:16]==wire[:16];full+=1
  for ranks in [[0,31,82,1,30,0,32],[]]:
   wire,end=encode_ranks(ranks,D,B);d=decode(wire,D,P,B);assert d==decode(wire,D,P,B,True)
   assert d['ranks']==ranks and d['final_deck']==end
   assert [c is None for c in d['plain']]==[not 1<=p<=30 for p in ranks]
   assert render(d['plain']).count('[UNKNOWN]')==sum(not 1<=p<=30 for p in ranks)
   assert encode_ranks(d['ranks'],D,B)[0]==wire;invalid+=1
 return {'passed_before_Eye_access':True,'tiny_literal_permutation_roundtrips':tiny,'small_n':[3,4,5],
         'all_B_fixing_zero_and_nonempty_supports_checked':True,'independent_BFS_capacity_cases':capacity,'BFS_states_checked':states,
         'full83_known_supplied_key_FI_EN_cases':full,'full83_empty_invalid_rank_cases':invalid,
         'full_and_carried_body_roundtrip':True,'c0_decoded_first_card':True,'UNKNOWN_actual_rank_update':True,
         'NoRepeat_and_shared_reset_prefix_checked':True,'conditional_label_isomorphism_checked':True,'independent_relocation_oracle_matches':True}

def prepare(root,key_path,out):
 h,hpin=helpers(root);raw=key_path.read_bytes();assert len(raw)==765762 and sha(raw)==KEY_SHA
 keys=json.loads(raw)['keys'];assert len(keys)==1176 and len({r['id'] for r in keys})==1176 and [r['id'] for r in keys[:8]]==STARTER_IDS
 seen={};items=[];rows=[]
 for r in keys:
  x=derive(r,h);tpl=(tuple(x['D']),x['P'],tuple(x['B']));rep=seen.get(tpl)
  if rep is None:rep=r['id'];seen[tpl]=rep;items.append(x)
  missing=[c for c in cycles(x['B']) if not set(c).intersection(range(1,31))]
  rows.append({'id':r['id'],'literal_preview':r['literal'][:48],'normalized_length':len(r['normalized']),
               'normalized_sha256':r['normalization_sha256'],'representative':rep,'derived_alias':rep!=r['id'],
               'derived_tuple_sha256':sha(json.dumps([x['D'],x['P'],x['B']],ensure_ascii=True).encode()),
               'eligible':not missing,'capacity_reason':'every B cycle intersects1..30' if not missing else 'unselected B cycle cannot emit its initial labels',
               'B_identity':x['B']==list(range(83)),'B_cycle_lengths':sorted(map(len,cycles(x['B']))),
               'unreachable_cycles':missing,'unreachable_positions':sum(map(len,missing)),'known_all83_fact_used':True,'origins_count':len(r['origins'])})
 controls=fixtures(items);gen=out/'generated';gen.mkdir(parents=True,exist_ok=True)
 save(gen/'FIXTURES.json',controls);save(gen/'SOURCE_PREFLIGHT.json',{'rows':rows,'unique_constructions':items})
 (gen/'EXECUTED_SCRIPT.py').write_bytes(Path(__file__).read_bytes())
 assert [r['id'] for r in rows[:8] if r['eligible']]==['K0001','K0002','K0004','K0006']
 counts={'literal_keys':len(rows),'distinct_constructions':len(items),'eligible_literal_keys':sum(r['eligible'] for r in rows),
         'eligible_distinct_constructions':sum(r['eligible'] and not r['derived_alias'] for r in rows),
         'capacity_only_literal_keys':sum(not r['eligible'] for r in rows),'all_derived_aliases':sum(r['derived_alias'] for r in rows),
         'eligible_aliases':sum(r['eligible'] and r['derived_alias'] for r in rows)}
 command='python scripts/tier1_keyword_shared_swap_deck.py --root . --keys '+KEYS+' --out '+OUT
 inp={'date':'2026-10-11','status':'PREPARED; controls passed; no Eye input',
      'owned_paths':['scripts/tier1_keyword_shared_swap_deck.py',OUT+'/'],
      'exact_input_allowlist':DOCS+[HELPER+' guarded normalize/alphabet/invert only',KEYS,EYES+' ONLY after controls'],
      'context_pins':[pin(root/r,r) for r in DOCS],'key_packet':pin(key_path,KEYS),'guarded_helper':hpin,
      'original_execution_source':pin(Path(__file__),'scripts/tier1_keyword_shared_swap_deck.py'),
      'preparation_failure':{'kind':'Windows command-length limit OS206','process_started':False,'Eye_access':False,'scientific_result':False,'repair':'split owned script write into bounded portions'},
      'method':{'family':'fixed-hold swap then ONE shared keyword-columnar gather','independent_keys':1,
                'normalization':'original normalize: NFC upper NFC then whitespace collapse; no spelling changes',
                'D':'alphabet(K,numeric_mixed): dedup ord(c)%83 followed remaining0..82',
                'P30_inventory':ALPHABET,'P30_order':'dedup keyword characters in inventory then remaining inventory',
                'plaintext_ranks':'physical1..30; character=P30[rank-1]',
                'Q':'sort1..82 by(ord(K[(i-1)%len(K)]),i); same Q after every action',
                'B_gather':'B=[0]+Q; emit D[p], swap0/p, new[i]=swapped[B[i]]',
                'invalid':'rank0 or31..82 is UNKNOWN; update using ACTUAL rank and same swap+B; no guesses/deletion',
                'framing':'ONE full canonical forward stream; c0 decoded first card at identical reset; no seed conditioning',
                'header_body':'first16 cards decoded/updated under same ordinary support; BODY=decoded[16:] carried; no reset/opcodes',
                'capacity_rule':'skip before Eye if any nonhold B cycle disjoint from1..30',
                'capacity_proof':'untouched cycles cannot exchange with hold; repeated selection traverses each touched cycle plus initial hold',
                'capacity_scope':'ordinary ranks1..30 apply to WHOLE message including header with one common initial deck; nontext header opcodes/extra ranks alter this scope',
                'known_fact':'all nine published full messages jointly use all83 labels; reused metadata, not new input finding',
                'alias_rule':'exact(D,P30,Q) tuples reuse first representative; preserve each literal row',
                'inspection':'ALL all-valid FULL frames and all-valid carried BODY suffixes retaining invalid headers; also all four eligible starter sets retaining UNKNOWN',
                'resource_bound':'first216 all-valid frame union in packet/message order if huge, plus all eligible starter frames; unread remain UNCLEAR',
                'success':'substantive coherent English/Finnish plus exact reencryption; validity and tiny words insufficient',
                'invariants':'emitted card becomes hold0; B fixes0 so next ordinary output differs. Same reset/action prefix gives same headers; card-label isomorph requires aligned identical actions',
                'limits':'experimental keyword recipe; no Noita-authorship or automatic actual Eye-isomorph/flatness/mod101 explanation'},
      'duplicate_check':{'ledger_and_exact_map_checked':True,'exact_literal_recipe_previously_tested':False,
                         'XGAK_difference':'previous Qp depends on selected rank/independent row; here ONE Q',
                         'endpoint_difference':'swap instead of remove/insert','historical_scope':'atmost24 common-body-reset support bound does not close30; other gates retain their precise framing/reset premises'},
      'preflight_counts':counts,'starter_preflight':rows[:8],'fixtures':controls,
      'preflight_generated_pins':[pin(gen/name,'generated/'+name) for name in ['FIXTURES.json','SOURCE_PREFLIGHT.json','EXECUTED_SCRIPT.py']],
      'dependencies':'Python3 standard library','seeds':None,'public_all_nine_not_blind':True,
      'regenerate':command+' --prepare-only\n'+command+' --run'}
 save(out/'INPUTS.json',inp);print(json.dumps({'preflight':counts,'controls':controls,'Eye_opened':False},indent=2));return inp

def manifest(out):
 names=['FIXTURES.json','SOURCE_PREFLIGHT.json','EXECUTED_SCRIPT.py','CASE_COUNTS.json','KEY_COUNTS.json','SELECTED_TRANSCRIPTS.json','SELECTED_TRANSCRIPTS.txt','INSPECTION.json']
 return [pin(out/'generated'/n,'generated/'+n) for n in names if (out/'generated'/n).exists()]

def trial_rows(out,rows):
 lines=['# Finnish30 shared-B literal keyword trials','',
        'ONE fixed rule per original packet key. IDs and SHA prefixes reference the unchanged public packet; long phrases are not reproduced.',
        'Capacity-only rows have zero Eye execution and supply no negative cipher evidence. Exact aliases reuse their representative.','',
        '| ID | Literal preview | SHA prefix | Capacity/representative | Frames | Valid full/body | Read full/body | Status |',
        '|---|---|---|---|---:|---:|---:|---|']
 for r in rows:
  preview=r['literal_preview'].replace('|','\\|').replace('\n',' ');marker='capacity-only' if not r['eligible'] else 'alias:'+r['representative'] if r['derived_alias'] else 'eligible'
  lines.append('| '+r['id']+' | '+preview+' | '+r['normalized_sha256'][:16]+' | '+marker+' | '+str(r.get('frames',0))+' | '+str(r.get('all_valid_full_frames',0))+'/'+str(r.get('all_valid_body_frames',0))+' | '+str(r.get('full_read',0))+'/'+str(r.get('body_read',0))+' | '+r.get('status','UNCLEAR')+' |')
 lines+=['','Expected: substantive coherent Finnish/English under one word/rule plus exact numeric reencryption; every UNKNOWN remains in place.',
          'Ordinary rank support applies to header and body. Nontext-header opcodes, extra ranks or different resets are outside the capacity result.',
          'Unread invalid outputs remain UNCLEAR. No scoring/null/p-value/fitting/alternate recipe/review was used. Generated details are ignored and manifest-pinned.']
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def run(root,key_path,out):
 if not(out/'INPUTS.json').exists():prepare(root,key_path,out)
 inp=json.loads((out/'INPUTS.json').read_text(encoding='utf-8'));assert inp['status'].startswith('PREPARED')
 assert inp['original_execution_source']['sha256']==sha(Path(__file__).read_bytes()) and sha(key_path.read_bytes())==KEY_SHA
 _,hp=helpers(root);assert hp['canonical_LF_sha256']==inp['guarded_helper']['canonical_LF_sha256'] and inp['fixtures']['passed_before_Eye_access']
 for p in inp['preflight_generated_pins']:assert pin(out/p['path'],p['path'])==p
 pre=json.loads((out/'generated/SOURCE_PREFLIGHT.json').read_text(encoding='utf-8'));rows=pre['rows'];byid={x['id']:x for x in pre['unique_constructions']}
 reps=[r['id'] for r in rows if r['eligible'] and not r['derived_alias']];assert reps
 # FIRST Eye access strictly after pre-input capacity/aliases and known-key fixtures.
 raw=(root/EYES).read_bytes();assert sha(raw)==EYE_SHA;msgs=json.loads(raw)['messages'];assert set(msgs)==set(NAMES)
 values=[v for n in NAMES for v in msgs[n]['values']];assert all(type(v)is int for v in values) and set(values)==set(range(83))
 assert [len(msgs[n]['values']) for n in NAMES]==[99,103,118,102,137,124,119,120,114]
 inp['status']='EXECUTED; human inspection pending';inp['Eye_receipt']=pin(root/EYES,EYES)
 inp['context_pins_at_Eye_access']=[pin(root/r,r) for r in DOCS];inp['Eye_support']={'literal':True,'min':0,'max':82,'distinct':83,'recoding':False};save(out/'INPUTS.json',inp)
 counts=[];candidates=[];mandatory=[];repcounts={};fullordinary=bodyordinary=fullwire=bodywire=0
 for key in reps:
  x=byid[key];D,P,B=x['D'],x['P'],x['B'];these=[]
  for name in NAMES:
   wire=msgs[name]['values'];d=decode(wire,D,P,B);assert d==decode(wire,D,P,B,True)
   plain,ranks=d['plain'],d['ranks'];assert encode_ranks(ranks,D,B)[0]==wire
   assert encode_ranks(ranks[16:],d['after_header16'],B)[0]==wire[16:];fullwire+=1;bodywire+=1
   un=sum(c is None for c in plain);ub=sum(c is None for c in plain[16:]);fv,bv=un==0,ub==0
   if fv:assert encode_text(''.join(plain),D,P,B)[0]==wire;fullordinary+=1
   if bv:assert encode_text(''.join(plain[16:]),d['after_header16'],P,B)[0]==wire[16:];bodyordinary+=1
   c={'id':key,'message':name,'full_slots':len(plain),'body_slots':len(plain[16:]),'UNKNOWN_full':un,'UNKNOWN_header16':un-ub,'UNKNOWN_body':ub,
      'held_rank0_events':ranks.count(0),'unsupported_nonhold_events':sum(p>30 for p in ranks),'all_valid_full':fv,'all_valid_body':bv,
      'exact_full_wire_replay_including_UNKNOWN':True,'exact_body_wire_replay_including_UNKNOWN':True,
      'ordinary_full_plaintext_reencryption':fv,'ordinary_body_plaintext_reencryption_given_header_wire_state':bv,
      'full_plaintext_slot_array_sha256':sha(json.dumps(plain,ensure_ascii=True).encode())}
   counts.append(c);these.append(c);reasons=[]
   if fv:reasons.append('all-valid FULL')
   if bv:reasons.append('all-valid carried BODY; invalid header retained' if un else 'all-valid carried BODY')
   if key in STARTER_IDS:reasons.append('mandatory eligible starter including UNKNOWN')
   if reasons:
    rec={**c,'selection_reasons':reasons,'full_plaintext':render(plain),'header16_plaintext':render(plain[:16]),'body_plaintext':render(plain[16:]),'full_plaintext_slots':plain,'actual_action_ranks':ranks}
    if fv or bv:candidates.append(rec)
    if key in STARTER_IDS:mandatory.append(rec)
  repcounts[key]={'frames':9,'full_slots':sum(c['full_slots'] for c in these),'body_slots':sum(c['body_slots'] for c in these),
                  'UNKNOWN_full':sum(c['UNKNOWN_full'] for c in these),'UNKNOWN_body':sum(c['UNKNOWN_body'] for c in these),
                  'all_valid_full_frames':sum(c['all_valid_full'] for c in these),'all_valid_body_frames':sum(c['all_valid_body'] for c in these),
                  'all_nine_full_valid':all(c['all_valid_full'] for c in these),'all_nine_body_valid':all(c['all_valid_body'] for c in these)}
 chosen={(r['id'],r['message']):r for r in candidates[:READ_CAP]+mandatory};selected=list(chosen.values());order={k:i for i,k in enumerate(reps)}
 selected.sort(key=lambda r:(order[r['id']],NAMES.index(r['message'])))
 for r in rows:
  r['full_read']=r['body_read']=0
  if r['eligible']:r.update(repcounts[r['representative']]);r['status']='UNCLEAR - inspection pending';r['execution']='same-batch alias reuse' if r['derived_alias'] else 'new actual fixed-rule pair'
  else:r['frames']=0;r['status']='UNCLEAR - precluded capacity-only; no Eye execution';r['execution']='unexecuted source-capacity preflight'
 gen=out/'generated';save(gen/'CASE_COUNTS.json',{'records':counts});save(gen/'KEY_COUNTS.json',{'rows':rows})
 save(gen/'SELECTED_TRANSCRIPTS.json',{'inventory':ALPHABET,'records':selected,'all_valid_candidate_index':[{'id':r['id'],'message':r['message'],'selected':(r['id'],r['message']) in chosen} for r in candidates]})
 text=['ALL declared selected FULL/header16/BODY outputs. c0 decoded first card, not seed metadata.',
       'Every UNKNOWN retained. No score/word selection. BODY state carries all16 actual header actions.']
 for r in selected:text+=['','=== '+r['id']+' '+r['message']+' === '+'; '.join(r['selection_reasons']),'FULL: '+r['full_plaintext'],'HEADER16: '+r['header16_plaintext'],'BODY: '+r['body_plaintext']]
 (gen/'SELECTED_TRANSCRIPTS.txt').write_text('\n'.join(text)+'\n',encoding='utf-8')
 result={'date':'2026-10-11','status':'UNCLEAR','reason':'finite-key computation complete; human inspection pending',
         'family':'Finnish30 shared-B fixed-hold keyword swap deck',**inp['preflight_counts'],'new_actual_family_key_pairs':len(reps),
         'actual_representative_message_frames':len(counts),'settings_per_key':1,
         'full_plaintext_slots':sum(c['full_slots'] for c in counts),'body_plaintext_slots':sum(c['body_slots'] for c in counts),
         'UNKNOWN_full_slots':sum(c['UNKNOWN_full'] for c in counts),'UNKNOWN_body_slots':sum(c['UNKNOWN_body'] for c in counts),
         'all_valid_full_frames':sum(c['all_valid_full'] for c in counts),'all_valid_body_frames':sum(c['all_valid_body'] for c in counts),
         'all_nine_full_valid_keys':sum(c['all_nine_full_valid'] for c in repcounts.values()),'all_nine_body_valid_keys':sum(c['all_nine_body_valid'] for c in repcounts.values()),
         'exact_full_wire_replays_including_UNKNOWN':fullwire,'exact_body_wire_replays_including_UNKNOWN':bodywire,
         'exact_ordinary_full_plaintext_reencryptions':fullordinary,'exact_ordinary_body_plaintext_reencryptions_given_header_wire_state':bodyordinary,
         'all_valid_candidate_frames':len(candidates),'selected_frames':len(selected),
         'all_valid_candidates_selected':sum(r['all_valid_full'] or r['all_valid_body'] for r in selected),
         'all_valid_candidates_unread_due_cap':sum((r['id'],r['message']) not in chosen for r in candidates),
         'selected_body_valid_with_invalid_header_frames':sum(r['all_valid_body'] and not r['all_valid_full'] for r in selected),
         'mandatory_starter_ids':sorted({r['id'] for r in mandatory}),'mandatory_starter_frames':len(mandatory),
         'inspection':{'complete_for_selected':False,'full_frames_read':0,'headers_read':0,'body_suffixes_read':0},'fixture_gate':inp['fixtures'],
         'starter_capacity':[{k:r[k] for k in ['id','eligible','B_cycle_lengths','unreachable_positions','status']} for r in rows[:8]],
         'key_row_coverage':'all1176 literal keys; capacity-only and exact aliases separated from new actual pairs',
         'limits':['Only this literal word/rule/support/framing; no general fixed-hold exclusion.',
                   'Capacity skips use all83 observed labels plus common full reset and ordinary header ranks1..30; nontext-header opcodes change that premise.',
                   'UNKNOWN wire replay verifies state mechanics, not decoded-character proof. Body-only text proof is conditional on actual header wire actions.',
                   'Unselected invalid outputs are linguistically unassessed and remain UNCLEAR.',
                   'No score/null/p-value/fitting/alternate recipe/source or game execution; no Noita-authored cipher provenance; all9 public.'],
         'original_execution_source':inp['original_execution_source'],'input_pins':{'key_packet':inp['key_packet'],'guarded_helper':inp['guarded_helper'],'Eye':inp['Eye_receipt']},
         'dependencies':'Python3 standard library','seeds':None,'regenerate':inp['regenerate'],'generated_manifest':manifest(out)}
 result['numerical_line']=str(len(reps))+' new pairs; '+str(inp['preflight_counts']['capacity_only_literal_keys'])+' capacity-only; '+str(inp['preflight_counts']['eligible_aliases'])+' eligible aliases; '+str(len(counts))+' frames; full/body all-valid '+str(result['all_valid_full_frames'])+'/'+str(result['all_valid_body_frames'])+'; selected '+str(len(selected))+' frames; inspection pending'
 save(out/'RESULT.json',result);trial_rows(out,rows)
 print(json.dumps({k:result[k] for k in ['new_actual_family_key_pairs','capacity_only_literal_keys','eligible_aliases','actual_representative_message_frames','all_valid_full_frames','all_valid_body_frames','selected_frames','UNKNOWN_full_slots','UNKNOWN_body_slots']},indent=2))
 print('SELECTED_TRANSCRIPTS_SHA256='+sha((gen/'SELECTED_TRANSCRIPTS.txt').read_bytes()))

def finalize(out,expected,verdict):
 transcript=out/'generated/SELECTED_TRANSCRIPTS.txt';assert sha(transcript.read_bytes())==expected
 result=json.loads((out/'RESULT.json').read_text(encoding='utf-8'));selected=json.loads((out/'generated/SELECTED_TRANSCRIPTS.json').read_text(encoding='utf-8'))['records']
 assert len(selected)==result['selected_frames'];rows=json.loads((out/'generated/KEY_COUNTS.json').read_text(encoding='utf-8'))['rows'];read=Counter(r['id'] for r in selected)
 for r in rows:
  if not r['eligible']:continue
  r['full_read']=r['body_read']=read[r['representative']]
  if verdict=='SIGNAL' and r['full_read']:r['status']='SIGNAL - see immediate notification'
  elif r['full_read']==9:r['status']='NOTHING - all9 full/header/body inspected; no coherent passage'
  elif r['full_read']:r['status']='NOTHING in inspected frames; others UNCLEAR'
  else:r['status']='UNCLEAR - invalid outputs uninspected'
 save(out/'generated/KEY_COUNTS.json',{'rows':rows})
 inspection={'complete_for_selected':True,'method':'Manual reading of EVERY selected FULL/header16/BODY, retaining UNKNOWN; no scores or word selection',
             'transcript':pin(transcript,'generated/SELECTED_TRANSCRIPTS.txt'),'full_frames_read':len(selected),'headers_read':len(selected),'body_suffixes_read':len(selected),
             'unique_representative_keys_read':len(read),'coherent_substantive_passages':0 if verdict=='NOTHING' else 'see immediate notification',
             'per_representative':[{'id':k,'full_read':v,'body_read':v,'messages':[r['message'] for r in selected if r['id']==k],'verdict':verdict} for k,v in read.items()]}
 save(out/'generated/INSPECTION.json',inspection);result['inspection']=inspection
 result['status']='SIGNAL' if verdict=='SIGNAL' else 'NOTHING in inspected outputs; other invalid transcripts UNCLEAR'
 result['reason']='No substantive coherent English/Finnish in all selected valid candidates and eligible starter diagnostics' if verdict=='NOTHING' else 'Possible coherent plaintext reported; stop'
 result['literal_keys_with_all9_read']=sum(r['eligible'] and r['full_read']==9 for r in rows);result['representative_keys_with_all9_read']=sum(v==9 for v in read.values())
 result['literal_keys_without_any_read']=sum(r['eligible'] and not r['full_read'] for r in rows)
 result['numerical_line']=result['numerical_line'].replace('inspection pending',str(len(selected))+' full + '+str(len(selected))+' bodies read; 0 coherent passages' if verdict=='NOTHING' else 'possible coherent passage')
 result['historical_inspection_reproduction']='python scripts/tier1_keyword_shared_swap_deck.py --root . --out '+OUT+' --finalize-inspection --expected-transcript-sha '+expected+' --readability-result '+verdict
 result['generated_manifest']=manifest(out);save(out/'RESULT.json',result);trial_rows(out,rows);print(result['status']+': '+result['numerical_line'])

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path('.'));p.add_argument('--keys',type=Path,default=Path(KEYS));p.add_argument('--out',type=Path,default=Path(OUT))
 g=p.add_mutually_exclusive_group(required=True);g.add_argument('--prepare-only',action='store_true');g.add_argument('--run',action='store_true');g.add_argument('--finalize-inspection',action='store_true')
 p.add_argument('--expected-transcript-sha');p.add_argument('--readability-result',choices=['NOTHING','SIGNAL']);a=p.parse_args();root=a.root.resolve()
 keys=a.keys if a.keys.is_absolute() else root/a.keys;out=a.out if a.out.is_absolute() else root/a.out
 if a.prepare_only:prepare(root,keys,out)
 elif a.run:run(root,keys,out)
 else:assert a.expected_transcript_sha and a.readability_result;finalize(out,a.expected_transcript_sha,a.readability_result)

if __name__=='__main__':main()
