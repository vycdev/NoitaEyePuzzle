"""Experimental unequal83/82 Chaocipher-style literal keyword trials.

No unknown-key fitting, key/order optimization, null or source execution.
Use --run for the declared finite menu and --finalize-no-readable only after
reading every selected full nine-message transcript without finding a passage.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import gzip
import hashlib
import itertools
import json
import math
from pathlib import Path
import re
import time
import unicodedata

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK=Path(__file__).resolve().parents[1]
OUT=WORK/'results/tier1_chaocipher_83_82_20261010'
PACKET=ROOT/'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
CHAOPATH=ROOT/'scripts/tier1_keyword_chaocipher.py'
DECKPATH=ROOT/'scripts/tier1_keyword_deck.py'
PRINTPATH=ROOT/'scripts/tier1_printable_keyword_autokey.py'
LANGPATH=ROOT/'scripts/tier1_game_autokey_language_inspection.py'
UNKNOWN='\ufffd'
MIDPOINT=41
METHOD=dict(family='CHAO83_82_OFFSET',experimental_adaptation_not_Noita_authored_rule=True,
  left='83 output labels0..82 from inherited numericmix or columnar keyword order.',
  right='82 distinct complete printable characters; deduplicated normalized keyword characters in inventory, then remaining increasing-Unicode canonical characters.',
  ordinary='Find plaintext character at right r0..81; emit left j=r+1. Left rotate emitted j to0 and move index1 to final midpoint41. Right rotate r to0, extra left rotation1, then move index2 to final midpoint41.',
  reserved='Observed left j0 emits one U+FFFD UNKNOWN. Continue with left j0 rotation/move1 and right r0 rotation/extra1/move2. Wire reencryption requires an explicit reserved event; UNKNOWN is not proof of a decoded plaintext character.',
  structure='Ordinary emitted card stays at left0 and next ordinary j>=1 prevents adjacent repeats. Shared reset gives shared starts. With SAME initial right state and plaintext, varying left labels gives a fixed label bijection because the left POSITION updates coincide; no arbitrary-right-state isomorph claim.',
  pairs='All1176 diagonal normalized keyword pairs, plus left K0001 LUMIKKI/right each word and left K0002 KOLMISILM\u00c4/right each word; exact ordered normalized pairs deduplicated before execution.',
  normalization='Existing NFC uppercase whitespace normalization; preserve accents and punctuation, no transliteration.',
  settings='Two left constructions numericmix/columnar; right keywordmixed only; full/body16 canonical forward; both disks reset at each message without header warmup.',
  selection='Unchanged source-fixed FI/EN conditional bigram+trigram half/half slot score. Top12 cases per language by equal mean across nine, ties by lower case_id, union<=24; add numericmix/full for first8 diagonal starter pairs. At most32 full nine-message transcripts; no per-message language choice or tiny-probe enlargement.',
  success='Substantive coherent Finnish/English under one reproducible literal pair/rule across messages, with exact ordinary plaintext re-encryption. Printable validity, score or tiny chance words are not signal.',
  nulls=0,p_value=None,no_key_fit=True,no_held_out_or_blinding_claim=True)


def sha(data):return hashlib.sha256(data).hexdigest()

def receipt(p):
 raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=sha(raw))

def write(p,j,compact=False):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(j,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)+'\n',encoding='utf-8',newline='\n')

def guard(p,functions,assignments=()):
 source=p.read_text('utf-8-sig');tree=ast.parse(source);nodes=[];found=set()
 for n in tree.body:
  if isinstance(n,ast.FunctionDef) and n.name in functions:nodes.append(n);found.add(n.name)
  elif isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in assignments for x in n.targets):
   assert all(isinstance(x,ast.Name) and x.id in assignments for x in n.targets);nodes.append(n)
 assert found==set(functions),(p,found)
 ns=dict(Counter=Counter,itertools=itertools,unicodedata=unicodedata,math=math,re=re,hashlib=hashlib,json=json,UNKNOWN=UNKNOWN)
 exec(compile(ast.Module(nodes,type_ignores=[]),str(p)+' [guarded]','exec'),ns)
 selected='\n\n'.join(ast.get_source_segment(source,n) for n in nodes)
 return ns,dict(**receipt(p),guarded_functions=functions,guarded_constants=list(assignments),definition_sha256=sha(selected.encode()),original_main_executed=False)

def helpers():
 old,op=guard(CHAOPATH,['norm_key','keyword_disc','update_discs','encipher','decipher','direct_update_oracle','display_ids','fixtures'],['PLAINTEXT_ALPHABET','ANCHORS','METHODS'])
 deck,dp=guard(DECKPATH,['normalized_keyword','initial_deck'])
 printable,pp=guard(PRINTPATH,[],['UPPER','LOWER','PUNCTUATION','RAW_INVENTORY','CANONICAL'])
 language,lp=guard(LANGPATH,['corpus_body','train','score_codes','codes_from_text','literal_oracle'],['ALPHABET','V','LANGUAGES','CORPORA'])
 assert op['sha256']=='a6ebf095d3ee63dd193cb779bdc4dd563feb618330380dac1ea7a782c4c627f1'
 assert pp['sha256']=='a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9'
 assert lp['sha256']=='a0d58118eac99354633c17edd9f4cc79e89dd37ec7978ffdcd7dcf846a038bef'
 assert len(printable['CANONICAL'])==len(set(printable['CANONICAL']))==82
 assert set(printable['CANONICAL'])==set(printable['RAW_INVENTORY'])
 return dict(old=old,deck=deck,printable=printable,language=language),dict(published_control=op,left_keyword_deck=dp,printable_inventory=pp,language_scorer=lp)

def right_order(key,canonical):
 seed=''.join(dict.fromkeys(c for c in key if c in canonical))
 order=seed+''.join(c for c in canonical if c not in seed)
 assert len(order)==len(set(order))==82 and set(order)==set(canonical)
 return order

def update(left,right,j,r):
 assert len(left)==83 and len(right)==82 and 0<=j<83 and 0<=r<82
 left=left[j:]+left[:j];left.insert(MIDPOINT,left.pop(1))
 k=(r+1)%82;right=right[k:]+right[:k];right.insert(MIDPOINT,right.pop(2))
 return left,right

def direct_oracle(left,right,j,r):
 l=[left[(i+j)%83] for i in range(83)];v=l[1]
 for i in range(1,MIDPOINT):l[i]=l[i+1]
 l[MIDPOINT]=v
 rlist=[right[(i+r+1)%82] for i in range(82)];v=rlist[2]
 for i in range(2,MIDPOINT):rlist[i]=rlist[i+1]
 rlist[MIDPOINT]=v
 return l,rlist

def encrypt(text,left_start,right_start):
 left=list(left_start);right=list(right_start);out=[]
 for p in text:
  r=right.index(p);j=r+1;out.append(left[j]);left,right=update(left,right,j,r)
 return out

def wire_encrypt(text,reserved,left_start,right_start):
 left=list(left_start);right=list(right_start);out=[]
 for i,p in enumerate(text):
  if i in reserved:
   assert p==UNKNOWN;j=r=0
  else:r=right.index(p);j=r+1
  out.append(left[j]);left,right=update(left,right,j,r)
 return out

def decrypt(cipher,left_start,right_start):
 left=list(left_start);right=list(right_start);text=[];reserved=[];positions=[]
 for i,c in enumerate(cipher):
  j=left.index(c);r=j-1 if j else 0
  text.append(right[r] if j else UNKNOWN);positions.append(j)
  if not j:reserved.append(i)
  left,right=update(left,right,j,r)
 shown=''.join(text);assert len(shown)==len(cipher) and shown.count(UNKNOWN)==len(reserved)
 assert wire_encrypt(shown,set(reserved),left_start,right_start)==cipher
 if not reserved:assert encrypt(shown,left_start,right_start)==cipher
 return dict(text=shown,slots=len(cipher),UNKNOWN=len(reserved),reserved_positions=reserved,
             all_valid=bool(cipher) and not reserved,wire_reencrypted=True,
             ordinary_plaintext_reencrypted=True if cipher and not reserved else None)

def fixtures(h,packet,models):
 old=h['old']['fixtures']();assert old['official_26_vector_encipher_and_decipher'] and old['official_first_updated_discs']
 canonical=h['printable']['CANONICAL'];tests=oracles=reaches=iso=0
 for entry in packet['keys'][:8]:
  key=entry['normalized'];right=list(right_order(key,canonical))
  for mode in ['numericmix','columnar']:
   left=h['deck']['initial_deck'](key,mode)
   for j in range(83):
    r=j-1 if j else 0
    assert update(left,right,j,r)==direct_oracle(left,right,j,r)
    oracles+=1
   for text in [canonical,'The eyes return. Noita?','Noita ja Kolmisilm\u00e4. \u00c5\u00c4\u00d6','AAAA aaaa 1111','',canonical[::-1]]:
    cipher=encrypt(text,left,right);rec=decrypt(cipher,left,right)
    assert rec['text']==text and rec['UNKNOWN']==0
    assert all(a!=b for a,b in zip(cipher,cipher[1:]))
    assert encrypt(text,left,right)==cipher
    tests+=1
   a='The eyes return';b='The eyes reveal'
   assert encrypt(a,left,right)[:9]==encrypt(b,left,right)[:9]
   assert decrypt(encrypt(a,left,right),left,right)['text']==a
   # All82 read positions are legal first actions; the initially held card is
   # emitted next using an ordinary action, so all83 cards are reachable.
   first={encrypt(c,left,right)[0] for c in right};assert first==set(left[1:])
   twice=encrypt(right[0]*2,left,right);assert twice==[left[1],left[0]]
   assert first|set(twice)==set(range(83));reaches+=1
   # A single ordinary path can reach all83 left labels as well.
   l=list(left);r=list(right);plain=[]
   target=left[1:]+left[:1]
   for c in target:
    j=l.index(c);assert j>0;p=r[j-1];plain.append(p);l,r=update(l,r,j,j-1)
   assert encrypt(''.join(plain),left,right)==target
   cipher=[left[0],left[1],left[1],left[2],left[0]]
   rec=decrypt(cipher,left,right);assert rec['reserved_positions'][0]==0
   assert rec['text'][0]==UNKNOWN and rec['wire_reencrypted'] and rec['ordinary_plaintext_reencrypted'] is None
   other=h['deck']['initial_deck']('DIFFERENT LEFT KEY',mode)
   bijection=dict(zip(left,other));sample=canonical+canonical[::-1]+'The eyes return'
   c1=encrypt(sample,left,right);c2=encrypt(sample,other,right)
   assert [bijection[c] for c in c1]==c2;iso+=1
 lang=h['language'];oracle_checks=0
 for text in ['', 'a','ABC \u00c5\u00d6','a, \u00e5\u00f6?'+UNKNOWN+' a  ','ab'+UNKNOWN+'cd','   ']:
  scores,bad=lang['score_codes'](lang['codes_from_text'](text),models)
  assert bad==sum(c<0 for c in lang['codes_from_text'](text))
  for score,model in zip(scores,models):assert abs(score-lang['literal_oracle'](text,model))<1e-12;oracle_checks+=1
 assert lang['score_codes'](lang['codes_from_text']('1,!?'),models)[1]==4
 return dict(status='PASS',published_26_control=old,adapted_known_key_roundtrips=tests,
             independent_shift_oracle_checks=oracles,shared_reset_and_no_adjacent_repeat=True,
             common_right_state_left_label_isomorph_cases=iso,isomorph_requires_same_initial_right_state=True,
             all82_read_positions_and_all83_left_card_reachability_cases=reaches,
             explicit_reserved_wire_roundtrip=True,reserved_not_plaintext_character_proof=True,
             corpus_literal_oracle_checks=oracle_checks,invalid_language_floor_context_reset=True,
             before_Eye_access=True,known_key_implementation_tests_not_unknown_key_solver_gate=True)

def pair_packet(packet):
 entries=packet['keys'];assert len(entries)==1176 and len({e['normalized'] for e in entries})==1176
 assert entries[0]['normalized']=='LUMIKKI' and entries[1]['normalized']=='KOLMISILM\u00c4'
 pairs=[];seen=set();origins=Counter()
 def add(left,right,origin):
  key=left['normalized'],right['normalized']
  if key in seen:origins['duplicate_'+origin]+=1;return
  seen.add(key);pairs.append(dict(id=f'P{len(pairs)+1:04d}',left_id=left['id'],right_id=right['id'],
                               independent_keys=1 if key[0]==key[1] else 2,origin=origin))
 for entry in entries:add(entry,entry,'diagonal')
 for anchor in entries[:2]:
  for entry in entries:add(anchor,entry,'fixed_left_anchor')
 assert len(pairs)==3526 and sum(p['independent_keys']==1 for p in pairs)==1176
 return dict(pairs=pairs,normalized_ordered_pairs=3526,diagonal_one_key_pairs=1176,
             off_diagonal_two_key_pairs=2350,deduplicated_proposals=dict(origins),source_packet_sha256=PACKET_SHA,
             anchors=[{k:e[k] for k in ['id','literal','normalized']} for e in entries[:2]])

def duplicate_check():
 terms=['chaocipher','chao83_82','unequal83/82','unequal83','83/82','unequal-disk']
 matches={}
 for name in ['notes/IDEAS.md','data/research-map.json']:
  matches[name]=[dict(line=i,text=line) for i,line in enumerate((ROOT/name).read_text('utf-8-sig').splitlines(),1) if any(t in line.lower() for t in terms)]
 return dict(matches=matches,conclusion='Prior equal83 disks/30-readable-ID menu is different. This declared unequal83/82 offset+reserved rule and diagonal/anchor finite pair menu have no previous numerical run; ledger RUNNING row is current-task declaration.')

def keep(top,candidate,language):
 top.append(candidate);top.sort(key=lambda x:(-x['scores'][language],x['case_id']));del top[12:]

def rows(packet,pairs,keybest,selected,manual=False):
 entries={e['id']:e for e in packet['keys']};coverage=Counter(c['pair_id'] for c in selected)
 lines=['# Unequal83/82 Chaocipher literal-pair trials','',
        'Experimental hand-cipher adaptation, not an authored/verified Noita rule. Rank is independent supplied key count: diagonal1, offdiagonal2. Same rule resets across all9 messages.',
        'Source-complete1176-key packet is unchanged; each ordered literal pair has its own row. Long key labels below are bounded display only: full exact normalized key is indexed in the pinned original KEYS.json and pair IDs in generated/KEY_PAIRS.json.',
        'Scores and printable validity are inspection selectors only. NOTHING means the selected full transcripts were inspected; unselected settings remain UNCLEAR. No whole-key or family exclusion.','',
        '| Pair | Left literal key/ID | Right literal key/ID | Independent keys | Cases | Valid frames | Nine-valid cases | UNKNOWN/slots | Best FI | Best EN | Inspected | Status |',
        '|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|']
 def label(keyid):
  text=entries[keyid]['literal'];text=text if len(text)<=64 else text[:64]+'...'
  return json.dumps(text,ensure_ascii=False).replace('|','&#124;')+' ('+keyid+')'
 for pair in pairs:
  a=keybest[pair['id']];n=coverage[pair['id']]
  status='NOTHING (selected settings only)' if manual and n else 'UNCLEAR: computed, not inspected'
  lines.append(f"| {pair['id']} | {label(pair['left_id'])} | {label(pair['right_id'])} | {pair['independent_keys']} | 4 | {a['valid_frames']} | {a['nine_valid']} | {a['UNKNOWN']}/{a['slots']} | {a['FI']:.8f} | {a['EN']:.8f} | {n} | {status} |")
 (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 assert (OUT/'KEY_TRIAL_ROWS.md').stat().st_size<1048576

def command():
 return 'python scripts/tier1_chaocipher_83_82.py --run --keys results/tier1_keyword_autokey_20261010/generated/KEYS.json'

def run(packet_path):
 started=time.time();packet_path=packet_path.resolve();raw=packet_path.read_bytes()
 assert len(raw)==765762 and sha(raw)==PACKET_SHA;packet=json.loads(raw)
 for e in packet['keys']:assert e['normalized']==unicodedata.normalize('NFC',' '.join(unicodedata.normalize('NFC',e['literal']).upper().split()))
 h,hpins=helpers();pairs=pair_packet(packet);OUT.mkdir(parents=True,exist_ok=True);gen=OUT/'generated';gen.mkdir(exist_ok=True)
 write(gen/'KEY_PAIRS.json',pairs,True)
 prior_paths=[]
 for stem in ['tier1_keyword_chaocipher','tier1_keyword_autokey','tier1_keyword_deck','tier1_printable_keyword_autokey','tier1_game_autokey_language_inspection']:
  prior_paths.extend(ROOT/f'results/{stem}_20261010/{name}.json' for name in ['INPUTS','RESULT'])
 priors={str(p):receipt(p) for p in prior_paths}
 old_inputs=json.loads((ROOT/'results/tier1_keyword_chaocipher_20261010/INPUTS.json').read_bytes())
 prior_model=json.loads((ROOT/'results/tier1_game_autokey_language_inspection_20261010/RESULT.json').read_bytes())['model_summaries']
 models=[];corpora=[];lang=h['language']
 for language in lang['LANGUAGES']:
  rel,size,pin,_=lang['CORPORA'][language];p=ROOT/rel;data=p.read_bytes();assert len(data)==size and sha(data)==pin
  model=lang['train'](lang['corpus_body'](data.decode('utf-8-sig')));assert model['summary']==prior_model[language]
  models.append(model);corpora.append(dict(language=language,**receipt(p),model_summary=model['summary']))
 checks=fixtures(h,packet,models);write(gen/'PRE_EYE_FIXTURES.json',checks)
 read_paths=[ROOT/name for name in ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','data/reference_texts/kalevala_manifest.json']]
 inputs=dict(date='2026-10-10',tier=1,owned_paths=['scripts/tier1_chaocipher_83_82.py','results/tier1_chaocipher_83_82_20261010/**'],
             exact_read_allowlist=[str(p) for p in read_paths+prior_paths]+[str(p) for p in [packet_path,CHAOPATH,DECKPATH,PRINTPATH,LANGPATH,ROOT/'data/derived/messages.json']]+[c['path'] for c in corpora],
             root_receipts=[receipt(p) for p in read_paths],keyword_packet=receipt(packet_path),helper_pins=hpins,
             inherited_primary_source=old_inputs['primary_source'],primary_source_scope='Original26 control/update verified earlier. Unequal83/82 offset+reserved rule is an explicit experiment; no new source retrieval and no attribution to the historical cipher or Noita.',
             prior_receipts=priors,duplicate_check=duplicate_check(),method_declared_before_Eyes=METHOD,
             pair_counts={k:v for k,v in pairs.items() if k!='pairs'},pair_packet=receipt(gen/'KEY_PAIRS.json'),
             inventory=h['printable']['CANONICAL'],corpora=corpora,pre_Eye_fixtures=checks,script=receipt(Path(__file__)),
             dependencies=['Python3.12 standard library'],random_seeds=[],regeneration=command())
 write(OUT/'INPUTS.json',inputs)
 print('Pre-Eye fixtures PASS; 3526 pairs/14104 cases declared. Opening Eyes now.',flush=True)
 eye_path=ROOT/'data/derived/messages.json';eye=json.loads(eye_path.read_bytes())['messages'];names=list(eye)
 assert names==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 full={name:e['values'] for name,e in eye.items()}
 for name,e in eye.items():
  assert all(t['value']==v and t['index']==i for i,(v,t) in enumerate(zip(e['values'],e['trigrams'])))
  assert len(e['values'])==len(e['trigrams']) and all(0<=v<83 for v in e['values'])
  assert all(a!=b for a,b in zip(e['values'],e['values'][1:]))
 frames=dict(full=full,body16={name:v[16:] for name,v in full.items()})
 inputs.update(Eye_receipt=receipt(eye_path),message_lengths={name:len(v) for name,v in full.items()});write(OUT/'INPUTS.json',inputs)
 byid={e['id']:e for e in packet['keys']};canonical=h['printable']['CANONICAL'];top={l:[] for l in lang['LANGUAGES']};fixed=[];best={};totals=Counter();case_id=0
 counts=gen/'CASE_COUNTS.jsonl.gz'
 with counts.open('wb') as f,gzip.GzipFile(fileobj=f,mode='wb',filename='',mtime=0,compresslevel=6) as stream:
  for pair in pairs['pairs']:
   lk=byid[pair['left_id']]['normalized'];rk=byid[pair['right_id']]['normalized'];right=list(right_order(rk,canonical))
   b=dict(FI=-math.inf,EN=-math.inf,valid_frames=0,nine_valid=0,UNKNOWN=0,slots=0);best[pair['id']]=b
   for construction in ['numericmix','columnar']:
    left=h['deck']['initial_deck'](lk,construction)
    for frame in ['full','body16']:
     decoded={};scores={l:0.0 for l in lang['LANGUAGES']};unknown=slots=validframes=languagebad=0
     for name,cipher in frames[frame].items():
      rec=decrypt(cipher,left,right);decoded[name]=rec
      values=lang['codes_from_text'](rec['text']);assert len(values)==rec['slots']
      message_scores,bad=lang['score_codes'](values,models);rec['language_penalized_slots']=bad;rec['language_scores']=dict(zip(lang['LANGUAGES'],message_scores))
      for language,score in zip(lang['LANGUAGES'],message_scores):scores[language]+=score/9
      unknown+=rec['UNKNOWN'];slots+=rec['slots'];validframes+=rec['all_valid'];languagebad+=bad
     settings=dict(left_construction=construction,right_order='keywordmixed_Unicode82',frame=frame,direction='forward')
     compact=dict(case_id=case_id,pair_id=pair['id'],left_id=pair['left_id'],right_id=pair['right_id'],independent_keys=pair['independent_keys'],
                  setting=settings,scores=scores,slots=slots,UNKNOWN=unknown,all_valid_messages=validframes,nine_message_all_valid=validframes==9,
                  language_penalized_slots=languagebad,exact_wire_reencryption=True,ordinary_plaintext_reencrypted_frames=validframes)
     stream.write((json.dumps(compact,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
     selection=dict(compact,normalized_left=lk,normalized_right=rk,decoded=decoded)
     for language in lang['LANGUAGES']:keep(top[language],selection,language);b[language]=max(b[language],scores[language])
     if pair['id'] in [f'P{i:04d}' for i in range(1,9)] and construction=='numericmix' and frame=='full':fixed.append(selection)
     for key,value in [('cases',1),('message_frames',9),('slots',slots),('UNKNOWN',unknown),('all_valid_frames',validframes),('all_nine_valid',validframes==9),('wire_reencrypted_frames',9),('ordinary_reencrypted_frames',validframes)]:totals[key]+=value
     b['valid_frames']+=validframes;b['nine_valid']+=validframes==9;b['UNKNOWN']+=unknown;b['slots']+=slots;case_id+=1
   if int(pair['id'][1:])%600==0:print('Completed '+pair['id'],flush=True)
 assert case_id==14104 and totals['message_frames']==126936
 selected={}
 for language in lang['LANGUAGES']:
  for case in top[language]:
   if case['case_id'] not in selected:selected[case['case_id']]=dict(case,selection_reasons=[])
   selected[case['case_id']]['selection_reasons'].append('top12_'+language)
 for case in fixed:
  if case['case_id'] not in selected:selected[case['case_id']]=dict(case,selection_reasons=[])
  selected[case['case_id']]['selection_reasons'].append('first8_diagonal_numericmix_full')
 selected_list=[selected[n] for n in sorted(selected)];assert len(selected_list)<=32
 write(gen/'SELECTED_TRANSCRIPTS.json',dict(UNKNOWN_glyph=UNKNOWN,selection=METHOD['selection'],case_punctuation_and_all_slots_preserved=True,cases=selected_list))
 write(gen/'PAIR_COUNTS.json',best,True);rows(packet,pairs['pairs'],best,selected_list)
 result=dict(status='UNCLEAR_PENDING_MANUAL_INSPECTION',family=METHOD['family'],tier=1,keys=1176,ordered_pairs=3526,one_key_diagonal_pairs=1176,two_key_offdiagonal_pairs=2350,
             cases=14104,totals=dict(totals),fixture_checks=checks,selected_cases=len(selected_list),selected_message_transcripts=9*len(selected_list),
             top12_case_ids={l:[c['case_id'] for c in top[l]] for l in lang['LANGUAGES']},
             selected_distinct_pairs=len({c['pair_id'] for c in selected_list}),manual_inspection=None,
             corpus_probe_scores_selection_only=True,printable_validity_expected_NOT_SIGNAL=True,nulls=0,p_value=None,
             limitations=[METHOD['structure'],'Experimental unequal-disk construction is not verified as a Noita mechanism.',
                          'Only the declared finite literal pairs/orders/frames were tested; unselected settings remain UNCLEAR.',
                          'Corpus controls are cached public training proxies, not developer-source identification or held-out validation.',
                          'Reserved wire events are numerically reversible but are not decoded plaintext characters.'],
             regeneration=command(),dependencies=['Python3.12 standard library'],elapsed_seconds=time.time()-started,
             artifacts=dict(script=receipt(Path(__file__)),inputs=receipt(OUT/'INPUTS.json'),rows=receipt(OUT/'KEY_TRIAL_ROWS.md'),
                            generated=[receipt(p) for p in [gen/'KEY_PAIRS.json',gen/'PRE_EYE_FIXTURES.json',counts,gen/'SELECTED_TRANSCRIPTS.json',gen/'PAIR_COUNTS.json']]))
 write(OUT/'RESULT.json',result)
 print(json.dumps({k:result[k] for k in ['status','ordered_pairs','cases','totals','selected_cases','selected_distinct_pairs','elapsed_seconds']},ensure_ascii=True),flush=True)

def finalize_no_readable():
 result=json.loads((OUT/'RESULT.json').read_bytes());selected=json.loads((OUT/'generated/SELECTED_TRANSCRIPTS.json').read_bytes())['cases']
 pairs=json.loads((OUT/'generated/KEY_PAIRS.json').read_bytes())['pairs'];packet=json.loads(PACKET.read_bytes());best=json.loads((OUT/'generated/PAIR_COUNTS.json').read_bytes())
 inspected={c['pair_id'] for c in selected};one_key=sum(p['independent_keys']==1 and p['id'] in inspected for p in pairs)
 manual=dict(status='NOTHING',method='Full original nine-message transcripts for every preselected case read with case, punctuation and UNKNOWN retained.',
             substantive_coherent_passages=0,nine_message_plaintext_candidates=0,selected_cases=len(selected),selected_messages=9*len(selected),
             inspected_pairs=len(inspected),inspected_one_key_pairs=one_key,inspected_two_key_pairs=len(inspected)-one_key,
             unselected_pairs=3526-len(inspected),settings_exhaustively_read_for_any_pair=False,
             scope='NOTHING covers bounded selected transcripts only. All remaining settings/readability remain UNCLEAR; no key or family exclusion.',
             selected_case_ids=[c['case_id'] for c in selected],transcript_receipt=receipt(OUT/'generated/SELECTED_TRANSCRIPTS.json'))
 write(OUT/'generated/INSPECTION.json',manual);rows(packet,pairs,best,selected,True)
 result.update(status='NOTHING',manual_inspection=manual,substantive_readable_passages=0)
 result['artifacts']['script']=receipt(Path(__file__));result['artifacts']['rows']=receipt(OUT/'KEY_TRIAL_ROWS.md')
 result['artifacts']['generated']=[p for p in result['artifacts']['generated'] if Path(p['path']).name!='INSPECTION.json']+[receipt(OUT/'generated/INSPECTION.json')]
 result['regeneration_with_inspection']=command()+'; read generated/SELECTED_TRANSCRIPTS.json, then --finalize-no-readable only after confirming no substantive passage.'
 write(OUT/'RESULT.json',result)
 print(json.dumps(dict(status='NOTHING',cases=result['cases'],inspection=manual),ensure_ascii=True))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',action='store_true');parser.add_argument('--keys',type=Path,default=PACKET);parser.add_argument('--finalize-no-readable',action='store_true')
 args=parser.parse_args()
 if args.run:run(args.keys)
 if args.finalize_no_readable:finalize_no_readable()
 if not(args.run or args.finalize_no_readable):print(json.dumps(METHOD,ensure_ascii=True,indent=2))
