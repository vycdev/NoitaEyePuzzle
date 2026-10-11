#!/usr/bin/env python3
"""Fixed83 identity-coordinate ciphertext-autokey sourced-crib screen.
Standard-library implementation only; old project modules/CLIs are never run.
"""
import argparse
from collections import deque, Counter
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path

REGISTRY='results/plaintext_alphabets_20261011/ALPHABETS.json'
PACKET='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
INSTANCES='results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json'
PACK_INPUT='results/sourced_opening_cribs_20261011/INPUTS.json'
PACK_RESULT='results/sourced_opening_cribs_20261011/RESULT.json'
EYES='data/derived/messages.json'
PINS={REGISTRY:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 PACKET:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 INSTANCES:(127820,'a68904b326d045bdf49d52f01fd385f085484611e69639c0812fb3837f9d731d'),
 PACK_INPUT:(9001,'93eda972430ae85463e37f6fbb9434ba292434680d26207d167ca0b6771c8cb1'),
 PACK_RESULT:(21204,'f761a6492cdb069d8fd9caedf9f3358edea3c84378a834659f07f3d40a1bedc7'),
 EYES:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md',
 'notes/PLAINTEXT_ALPHABETS.md','notes/SOURCED_OPENING_CRIBS.md']
GROUPS=[('A',['east1','west1','east2'],24),('B',['east4','west4','east5'],20)]
LAGS=list(range(1,11))
FAMILY='identity-coordinate ciphertext-autokey83'
EQUATION='y[t]=(p[t]+k[t])%83; k[t]=primer[t] if t<L else y[t-L]'
FRAME={'direction':'canonical forward','ciphertext_coordinates':'identity literal labels0..82',
 'c0':'ignored metadata, not text or feedback','first_text_cipher_index':1,'first_text_phase':0,
 'header_cipher_indices':'1..15','header_text_slots':15,'body_first_cipher_index':16,
 'body_first_text_phase':15,'body_feedback':'same full y=c[1:] at absolute t>=15; no reset',
 'message_reset':'same complete primer at c1 per original message','padding':'none',
 'terminal_rule':'one ordinary plaintext symbol per observed label c1 onward',
 'spaces_case_punctuation':'unchanged exact ordered P83; preserve case,marks,spaces and source-window boundaries',
 'reserved_positions':[],'unsupported_rule':'skip whole prefix, no repair'}
LIMITS=[
 'Current English tablet field prefixes have October XML-reference provenance, not authenticated October2020 wording; no Finnish source column.',
 'Every SOC prefix/case/window is unchanged. A partial final word is a predeclared source slice, not evidence for a recovered word.',
 'All83 plaintext positions are ordinary. This fixed83 adaptation is not a Noita-authored rule.',
 'The initialL crib slots identify the complete primer but are imposed, not independent verification; all remaining n-L equations are recorded.',
 'Short13-symbol windows do not provide two cycles for larger lags; no two-cycle claim or new lag selection.',
 'Identical ciphertext openings reuse the same constraints, not three independent plaintext confirmations.',
 'This family permits adjacent ciphertext repeats; no universal no-repeat,flatness,mod101 or actual-isomorph explanation.',
 'No free label permutation,keyword dictionary,source fetch,old-module execution,fitted solver,scorer,null,p-value,freeze,reviewer or map node.',
 'All nine messages were already exposed; synthetic controls are implementation checks, not blind validation or unknown-key recovery calibration.',
 'NOTHING closes only the exact tested alphabet/source-prefix/group/lag tuple. Unsupported capacity rows remain UNCLEAR.',
 'Zero historical supplied-word-pair credit. Crib compatibility is separate from substantive coherent uncribbed FI/EN and ordinary reencryption.'
]

def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()

def meta(path,rel=None):
 b=path.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'path':rel or str(path),'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),
 'BOM_preserving_LF_bytes':len(lf),'BOM_preserving_LF_sha256':hashlib.sha256(lf).hexdigest()}

def read(root,rel):
 b=(root/rel).read_bytes()
 if rel in PINS:assert (len(b),hashlib.sha256(b).hexdigest())==PINS[rel],rel+' pin mismatch'
 return json.loads(b.decode('utf-8-sig'))

def save(path,data):path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def encrypt(p,primer):
 L=len(primer);assert 1<=L<=10 and all(0<=a<83 for a in primer)
 y=[]
 for t,v in enumerate(p):
  assert 0<=v<83
  y.append((v+(primer[t] if t<L else y[t-L]))%83)
 return y

def decrypt(y,primer):
 L=len(primer)
 return [(v-(primer[t] if t<L else y[t-L]))%83 for t,v in enumerate(y)]

def oracle_encrypt(p,primer):
 """Independent FIFO formulation of ciphertext feedback."""
 pending=deque(primer);out=[]
 for plain in p:
  key=pending.popleft();cipher=(plain+key)%83;out.append(cipher);pending.append(cipher)
 return out

def body_encrypt_from_text(p,primer):
 """Rebuild header from plaintext, then append body with its carried ciphertext history."""
 header=encrypt(p[:15],primer);y=header.copy();L=len(primer)
 for t in range(15,len(p)):
  key=primer[t] if t<L else y[t-L]
  y.append((p[t]+key)%83)
 return y[15:]

def check_crib(y,p,L):
 assert len(y)>=len(p)>=L
 primer=[(y[t]-p[t])%83 for t in range(L)]
 readouts=[(y[t]-y[t-L])%83 for t in range(L,len(p))]
 matches=[actual==expected for actual,expected in zip(readouts,p[L:])]
 failure=None
 for offset,ok in enumerate(matches):
  if not ok:
   t=L+offset;failure={'text_phase':t,'cipher_index':t+1,'observed_cipher':y[t],
    'feedback_cipher_phase':t-L,'feedback_cipher_index':t-L+1,'feedback_cipher':y[t-L],
    'required_source_residue':p[t],'decoded_residual':readouts[offset]};break
 return {'derived_complete_primer':primer,'imposed_initial_slot_count':L,
  'feedback_constraint_count':len(matches),'feedback_slot_phases':list(range(L,len(p))),
  'feedback_residuals':readouts,'required_source_residues':p[L:],
  'constraint_matches':matches,'feedback_matched_count':sum(matches),
  'first_failure':failure,'whole_window_match':all(matches),
  'two_cycles_present':len(p)>=2*L}

def controls(alpha):
 P=next(x['characters'] for x in alpha if x['id']=='P83-015')
 tests=[
  (1,[17], 'Welcome, traveller. This is a fresh supplied-primer control with retained punctuation.'),
  (3,[82,0,44], 'TERVETULOA MATKAAJA. TAMA ON OMA KOETEKSTI, EI RATKAISU.'),
  (7,[3,8,13,21,34,55,82], 'Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4, etsij\u00e4! T\u00e4m\u00e4 on ennalta kirjoitettu testi.'),
  (10,[1,5,9,13,17,21,25,29,33,37], 'A MESSAGE FOR YOU: the known primer stays fixed across the header and body. 0123456789.')]
 receipt=[]
 for ordinal,(L,primer,text) in enumerate(tests,1):
  assert all(ch in P for ch in text);p=[P.index(ch) for ch in text]
  y=oracle_encrypt(p,primer);assert y==encrypt(p,primer)
  cr=check_crib(y,p[:24],L);assert cr['whole_window_match'] and cr['derived_complete_primer']==primer
  got=decrypt(y,cr['derived_complete_primer']);assert got==p and ''.join(P[a] for a in got)==text
  assert encrypt(got,primer)==y and body_encrypt_from_text(got,primer)==y[15:]
  assert encrypt(p[15:],primer)!=y[15:] # Detect an illicit body reset.
  for metadata in [0,82]:
   framed=[metadata]+y;assert decrypt(framed[1:],primer)==p
  assert [decrypt(y,primer) for _ in range(9)]==[p]*9
  receipt.append({'id':ordinal,'L':L,'primer':primer,'plaintext':text,'plaintext_codes':p,
   'ciphertext_y':y,'derived_primer':cr['derived_complete_primer'],
   'whole_source_window_length':24,'full_plaintext_recovery':True,
   'ordinary_full_reencryption':True,'ordinary_carried_body_reencryption':True,'reset_body_differs':True})
 p=[2,5,8,11,14,17,20];primer=[3,7,20];y=encrypt(p,primer)
 assert y[:4]==[5,12,28,16] and y[3]!=13 # Plaintext feedback would yield13.
 assert decrypt(y,primer)==p
 cases=0
 for L in [1,2,5,10]:
  primer=[(29*i+L)%83 for i in range(L)]
  for n in [0,1,L-1,L,L+1,14,15,16,37,83]:
   p=[(i*31+7)%83 for i in range(n)]
   y=encrypt(p,primer);assert y==oracle_encrypt(p,primer) and decrypt(y,primer)==p
   assert len(y)==len(p) and body_encrypt_from_text(p,primer)==y[15:]
   if n>=L:
    c=check_crib(y,p,L);assert c['whole_window_match'] and c['derived_complete_primer']==primer
   cases+=1
 assert encrypt([0,0,0],[0])==[0,0,0] # Repeat-label counterexample.
 return {'status':'PASS','four_exact_primer_and_fulltext_recoveries':4,'recoveries':receipt,
  'independent_FIFO_cipherfeedback':'PASS','ciphertext_not_plaintext_feedback_fixture':{'p':[2,5,8,11,14,17,20],'primer':[3,7,20],'y':[5,12,28,16,26,45,36]},
  'empty_short_header_end_reset_carry_cases':cases,'all83_ordinary_indices_and_negative_modular_wrap':'PASS',
  'c0_ignored_header15_carried_body':'PASS','repeat_output_counterexample':[0,0,0],
  'limitations':'Fresh source-fixed synthetic implementation checks, not blind/fitted-key recovery evidence.'}

def assert_source(out):
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes(),'source changed after preparation'
 return meta(Path(__file__))

def preflight(root):
 reg=read(root,REGISTRY);pack=read(root,PACKET);instances=read(root,INSTANCES)
 read(root,PACK_INPUT);read(root,PACK_RESULT)
 alpha=reg['alphabets'];cribs=pack['cribs']
 assert len(alpha)==29 and len(cribs)==38 and len(instances['source_instances'])==56
 source_ids={x['id'] for x in instances['source_instances']}
 assert len({c['text'] for c in cribs})==38
 for a in alpha:
  P=a['characters'];assert len(P)==len(set(P))==83
  pa=next(x for x in pack['alphabet_assumptions'] if x['id']==a['id'])
  assert pa['characters']==P and pa['UTF8_sha256']==hashlib.sha256(P.encode('utf-8')).hexdigest()
 for c in cribs:
  assert len(c['text'])==c['length_codepoints'] and len(c['text']) in [13,17,19]
  assert hashlib.sha256(c['text'].encode('utf-8')).hexdigest()==c['UTF8_sha256']
  assert set(c['source_instance_ids'])<=source_ids
  assert [a['id'] for a in alpha if all(ch in a['characters'] for ch in c['text'])]==c['eligible_alphabet_ids']
 eligible=sum(len(c['eligible_alphabet_ids']) for c in cribs)*2*10
 assert eligible==10560
 return alpha,cribs,pack,{'nominal_attempts':22040,'eligible_attempts':eligible,'unsupported_attempts':11480,
  'whole_window_capacity_skips':0,'supported_alphabet_prefix_pairs':528,'lags':LAGS,
  'source_instances':56,'unique_source_prefixes':38,'alphabet_orders':29}

def prepare(root,out):
 assert not out.exists(),'fresh output required'
 alpha,cribs,packet,count=preflight(root)
 ctrl=controls(alpha) # No canonical Eye read before this succeeds.
 (out/'generated').mkdir(parents=True)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/CONTROLS.json',ctrl)
 save(out/'generated/DECLARED_MENU.json',{'counts':count,'equation':EQUATION,'frame':FRAME,
  'groups':GROUPS,'lags':LAGS,'alphabets':alpha,
  'cribs':[{k:c[k] for k in ['id','text','length_codepoints','UTF8_sha256','source_instance_ids','eligible_alphabet_ids']} for c in cribs],
  'source_prefix_assumptions':packet['assumptions'],'limits':LIMITS})
 rels=DOCS+[REGISTRY,PACKET,INSTANCES,PACK_INPUT,PACK_RESULT]
 save(out/'INPUTS.json',{'schema':1,'date':'2026-10-11','prepared_utc':stamp(),
  'owned_paths':['scripts/tier1_sourced_crib_ciphertext_autokey.py','results/tier1_sourced_crib_ciphertext_autokey_20261011/'],
  'input_allowlist':rels+[EYES],'input_pins':[meta(root/r,r) for r in rels],
  'expected_Eye_pin':{'path':EYES,'bytes':PINS[EYES][0],'raw_sha256':PINS[EYES][1]},
  'source':meta(Path(__file__)),'executed_source':'generated/EXECUTED_SOURCE.py',
  'family':FAMILY,'equation':EQUATION,'frame':FRAME,'preflight_counts':count,
  'key_derivation':'primer[t]=(y[t]-P.index(crib[t]))%83 for t=0..L-1; all remaining whole-window slots must equal y[t]-y[t-L]',
  'complete_key_dedup':'exact P ordered characters,L,primer,identity coordinates and full declared frame, across successful source prefixes/groups',
  'controls_status':ctrl['status'],'fresh_exact_recoveries':4,'Eye_access_before_controls':0,
  'duplicate_check':'Root IDEAS/map: new sourced fixed83 identity-coordinate C-feedback crib screen, distinct from plaintext feedback, old82 keyword palettes and third-order-feedback30-codebook exclusion.',
  'limits':LIMITS})
 print(json.dumps({'stage':'prepared','controls':'PASS','four_exact_recoveries':4,'counts':count,'source':meta(Path(__file__))}))

def write_jsonl_gz(path,records):
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as g:
   for r in records:g.write((json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))

def read_jsonl_gz(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:return [json.loads(line) for line in f]

def run(root,out):
 assert_source(out);inp=load(out/'INPUTS.json');assert inp['controls_status']=='PASS'
 assert not (out/'generated/ATTEMPTS.jsonl.gz').exists(),'actual run already exists'
 menu=load(out/'generated/DECLARED_MENU.json')
 # Verify unchanged fixed nonmutable input pins without opening unlisted/transitive sources.
 for r in [REGISTRY,PACKET,INSTANCES,PACK_INPUT,PACK_RESULT]:read(root,r)
 eyes=read(root,EYES);messages=list(eyes['messages'].items())
 assert [k for k,_ in messages]==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert [len(v['values']) for _,v in messages]==[99,103,118,102,137,124,119,120,114]
 bymsg={k:o['values'] for k,o in messages}
 assert all(all(type(x)==int and 0<=x<83 for x in y) for y in bymsg.values())
 for _,members,capacity in GROUPS:
  assert len({tuple(bymsg[m][1:capacity+1]) for m in members})==1
 records=[];candidates={};derived=set();eligible=0;success=0;constraint_count=0;failure_hist=Counter()
 for a in menu['alphabets']:
  P=a['characters'];alph={'id':a['id'],'ordered_characters':P,'ordered_codepoints':[f'U+{ord(ch):04X}' for ch in P],
   'UTF8_sha256':hashlib.sha256(P.encode('utf-8')).hexdigest(),'ordering':a['ordering'],'membership_id':a['membership_id']}
  for c in menu['cribs']:
   unsupported=[{'index':i,'character':ch,'codepoint':f'U+{ord(ch):04X}'} for i,ch in enumerate(c['text']) if ch not in P]
   for group,members,capacity in GROUPS:
    for L in LAGS:
     rid=f"{a['id']}-{c['id']}-{group}-L{L:02d}"
     r={'id':rid,'family':FAMILY,'equation':EQUATION,'adaptation':'All83 ordinary plaintext/cipher residues; canonical identity cipher coordinates; no reserved/null/escape positions.',
      'alphabet':alph,'crib':c,'source_instances_pin':PINS[INSTANCES][1],
      'group':group,'group_messages':members,'shared_opening_capacity':capacity,'L':L,'frame':FRAME,
      'whole_window_length':len(c['text']),'imposed_initial_slots':L,
      'feedback_slots_per_message':max(0,len(c['text'])-L),'two_cycles_present':len(c['text'])>=2*L,
      'key_derivation':inp['key_derivation'],'unsupported':unsupported,'status':'UNCLEAR' if unsupported else 'NOTHING',
      'actual_key':None,'message_checks':[],'failure_witness':None,'candidate_key_id':None}
     if not unsupported:
      eligible+=1;p=[P.index(ch) for ch in c['text']];checks=[]
      for msg in members:
       check=check_crib(bymsg[msg][1:],p,L);check['message']=msg;checks.append(check)
       constraint_count+=check['feedback_constraint_count']
      primers=[tuple(x['derived_complete_primer']) for x in checks]
      same=len(set(primers))==1
      r['message_checks']=checks;r['actual_key']={'L':L,'primer':list(primers[0]),'common_across_group':same,'cipher_coordinates':'identity0..82'}
      key=(P,L,primers[0]);derived.add(key)
      matched=same and all(x['whole_window_match'] for x in checks)
      witness=next(({'message':x['message'],**x['first_failure']} for x in checks if x['first_failure'] is not None),None)
      if not same:witness={'failure':'group primers disagree','primers':[list(k) for k in primers]}
      r['failure_witness']=witness
      if witness and 'cipher_index' in witness:failure_hist[witness['cipher_index']]+=1
      if matched:
       success+=1;r['status']='CRIB HIT'
       if key not in candidates:candidates[key]={'id':f'K{len(candidates)+1:04d}','alphabet':alph,'L':L,'primer':list(primers[0]),'origin_attempt_ids':[],'messages':[]}
       candidates[key]['origin_attempt_ids'].append(rid);r['candidate_key_id']=candidates[key]['id']
     records.append(r)
 assert len(records)==22040 and eligible==10560
 transcripts=[]
 for key,candidate in candidates.items():
  P,L,primer=key;outs=[]
  for msg,obj in messages:
   values=obj['values'];y=values[1:];p=decrypt(y,list(primer));text=''.join(P[v] for v in p)
   ordinary=encrypt([P.index(ch) for ch in text],list(primer));assert ordinary==y
   body=body_encrypt_from_text([P.index(ch) for ch in text],list(primer));assert body==y[15:]
   assert [values[0]]+ordinary==values
   outs.append({'message':msg,'c0_ignored_metadata':values[0],'full_plaintext':text,'header15':text[:15],'carried_body':text[15:],
    'plaintext_residues':p,'plaintext_codepoints':[ord(ch) for ch in text],
    'full_slots':len(text),'header_slots':15,'body_slots':len(text)-15,
    'ordinary_full_reencryption':True,'ordinary_carried_body_reencryption':True,
    'full_checked_cipher_slots':len(y),'body_checked_cipher_slots':len(y)-15,
    'consumed_source_windows':[{'attempt':r['id'],'first_text_phase':0,'slots':r['whole_window_length']} for r in records if r['candidate_key_id']==candidate['id'] and msg in r['group_messages']]})
  candidate['messages']=outs;transcripts.append(candidate)
 write_jsonl_gz(out/'generated/ATTEMPTS.jsonl.gz',records)
 save(out/'generated/TRANSCRIPTS.json',transcripts)
 save(out/'generated/INSPECTION.json',{'actually_read_key_ids':[],'assessments':[],
  'rule':'Only mark after every FULL/header15/body of that candidate has actually reached the reader context.'})
 save(out/'generated/RUN_SUMMARY.json',{'nominal_attempts':len(records),'eligible_attempts':eligible,
  'unsupported_attempts':len(records)-eligible,'whole_window_capacity_skips':0,'message_constraint_checks':eligible*3,
  'feedback_constraints_checked':constraint_count,'eligible_complete_key_instances':eligible,
  'distinct_complete_keys_before_crib_filter':len(derived),
  'whole_group_crib_hits':success,'deduplicated_candidate_keys':len(transcripts),
  'successful_key_alias_attempts':success-len(transcripts),'all9_candidate_sets':len(transcripts),
  'full_candidate_decryptions':len(transcripts)*9,'ordinary_full_reencryptions':len(transcripts)*9,
  'ordinary_carried_body_reencryptions':len(transcripts)*9,
  'first_failure_cipher_index_histogram':dict(sorted(failure_hist.items())),
  'historical_supplied_word_pair_credit':0,'source_changes_after_Eye':'none'})
 print(json.dumps({'stage':'run_complete',**load(out/'generated/RUN_SUMMARY.json')}))

def show(out):
 assert_source(out);sets=load(out/'generated/TRANSCRIPTS.json')
 for x in sets:
  print('\nKEY '+x['id']+' '+x['alphabet']['id']+' L='+str(x['L'])+' primer='+json.dumps(x['primer']))
  for m in x['messages']:
   print('MESSAGE '+m['message']+' C0_METADATA '+str(m['c0_ignored_metadata']))
   print('FULL '+json.dumps(m['full_plaintext'],ensure_ascii=False))
   print('HEADER15 '+json.dumps(m['header15'],ensure_ascii=False))
   print('CARRIED BODY '+json.dumps(m['carried_body'],ensure_ascii=False))
 print('END ALL CANDIDATES '+str(len(sets))+' FULL OUTPUTS '+str(9*len(sets))+'; reading unchanged.')

def mark(out,key_id,assessment):
 assert_source(out);sets=load(out/'generated/TRANSCRIPTS.json');assert key_id in [x['id'] for x in sets]
 r=load(out/'generated/INSPECTION.json');assert key_id not in r['actually_read_key_ids'];assert assessment
 r['actually_read_key_ids'].append(key_id);r['assessments'].append({'key_id':key_id,'assessment':assessment,'recorded_utc':stamp()})
 save(out/'generated/INSPECTION.json',r)

def finalize(out):
 source=assert_source(out);inp=load(out/'INPUTS.json');summary=load(out/'generated/RUN_SUMMARY.json')
 records=read_jsonl_gz(out/'generated/ATTEMPTS.jsonl.gz');sets=load(out/'generated/TRANSCRIPTS.json');inspection=load(out/'generated/INSPECTION.json')
 assert set(inspection['actually_read_key_ids'])=={x['id'] for x in sets},'candidate reading incomplete'
 summary['actually_read_candidate_sets']=len(inspection['actually_read_key_ids']);summary['actually_read_full_outputs']=9*len(inspection['actually_read_key_ids'])
 names=['EXECUTED_SOURCE.py','CONTROLS.json','DECLARED_MENU.json','ATTEMPTS.jsonl.gz','TRANSCRIPTS.json','INSPECTION.json','RUN_SUMMARY.json']
 status='NOTHING' if not sets else 'READ_CANDIDATES_ASSESSED'
 save(out/'RESULT.json',{'schema':1,'date':'2026-10-11','status':status,'counts':summary,
  'source':source,'source_changes_after_Eye':'none; matches pre-Eye snapshot','Eye_pin':inp['expected_Eye_pin'],
  'family':FAMILY,'equation':EQUATION,'frame':FRAME,'controls':'PASS, four exact fresh supplied-primer/fulltext recoveries',
  'nominal_menu':'29 alphabets x38 sourced prefix strings x2 groups x10 lags',
  'all_attempt_assumptions_and_keys':'generated/ATTEMPTS.jsonl.gz','compact_rows':'KEY_TRIAL_ROWS.md',
  'limits':LIMITS,'generated_manifest':[meta(out/'generated'/n,'generated/'+n) for n in names],
  'dependencies':'Python3 standard library only; no external sources or old project module execution',
  'regeneration':[f'python -X utf8 scripts/tier1_sourced_crib_ciphertext_autokey.py --root . --out results/tier1_sourced_crib_ciphertext_autokey_20261011 --stage {s}' for s in ['prepare','run','show','finalize']],
  'reading_regeneration':'show does not mark. Surviving keys require actual full/header/body reading and explicit mark before finalize; empty candidate set claims0 reads.'})
 # Group only presentation: every individual L row/constraint/key persists in ATTEMPTS.
 grouped={}
 for r in records:grouped.setdefault((r['alphabet']['id'],r['crib']['id'],r['group']),[]).append(r)
 lines=['# Sourced ciphertext-autokey83 crib attempts, October11','',
 f"{status}: {summary['eligible_attempts']} eligible whole-window tuples; {summary['unsupported_attempts']} unsupported UNCLEAR tuples. {summary['whole_group_crib_hits']} crib hits, {summary['deduplicated_candidate_keys']} deduplicated candidate keys, {summary['actually_read_full_outputs']} full outputs actually read.",
 'Fixed identity coordinates, c0 metadata, c1 phase0/header15/body16 carry; no settings or source repair.',
 'One table row groups the10 fixed lag rows for presentation. Every lag actual primer, all remaining residual equations, source origins and first contradiction are retained in manifest-pinned ATTEMPTS.jsonl.gz.',
 'Lag states: X=whole-window contradiction; U=unsupported/UNCLEAR; H=compatible crib, not independent plaintext confirmation.',
 '', '| Alphabet | Source prefix | Group | Source length | Origins | L1..10 states | Feedback constraints/msg L1..10 | First failure c-index L1..10 |',
 '| --- | --- | --- | --- | --- | --- | --- | --- |']
 for (a,c,g),rows in grouped.items():
  assert [r['L'] for r in rows]==LAGS
  state=''.join({'UNCLEAR':'U','NOTHING':'X','CRIB HIT':'H'}[r['status']] for r in rows)
  witnesses=','.join(str((r['failure_witness'] or {}).get('cipher_index','-')) for r in rows)
  constraint=','.join(str(r['feedback_slots_per_message']) for r in rows)
  lines.append(f"| {a} | {c} | {g} | {rows[0]['whole_window_length']} | {','.join(rows[0]['crib']['source_instance_ids'])} | {state} | {constraint} | {witnesses} |")
 lines+=['','No family exclusion, supplied-word credit or read credit for skipped/empty candidates. Source wording is current English, not authenticated October2020 text.','']
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'finalized','status':status,'counts':summary,'source':source}))

def main():
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=Path('.'));a.add_argument('--out',type=Path,required=True)
 a.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True);a.add_argument('--key-id');a.add_argument('--assessment')
 n=a.parse_args()
 if n.stage=='prepare':prepare(n.root,n.out)
 elif n.stage=='run':run(n.root,n.out)
 elif n.stage=='show':show(n.out)
 elif n.stage=='mark':mark(n.out,n.key_id,n.assessment)
 else:finalize(n.out)

if __name__=='__main__':main()
