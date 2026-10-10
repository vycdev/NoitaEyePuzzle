"""Body-only inspection after unchanged unequal83/82 full-stream decoding.
Existing family/key pairs only; no new cryptographic trial or fitted settings.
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
OUT=WORK/'results/tier1_chaocipher_header_state_body_20261010'
PRIOR=ROOT/'results/tier1_chaocipher_83_82_20261010'
PACKET=ROOT/'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
UNKNOWN='\ufffd'
PINS={
 'KEY_PAIRS.json':(349461,'35b0078f86db5ccc09f1d5cb954f7d61126591f88492675399f5fda4cc96ff10'),
 'PRE_EYE_FIXTURES.json':(1101,'f2c925294c472ce555505df211580ad6a5324d4edec4e4a85387e8f894fdda74'),
 'CASE_COUNTS.jsonl.gz':(446361,'85768edf3cc1f11e30fd96451ba499689d4606ad857a7db16d7fa32cfa0592d2'),
 'SELECTED_TRANSCRIPTS.json':(143017,'3eac40b7880247ed95f82ff48e7d3e692c8aa23fdde30230cecd8a9dee0b6e8c'),
 'PAIR_COUNTS.json':(409084,'87bb2e62a760954d9b7348256653b9ac27e8b72fc65901a2bd93601615292c08'),
 'INSPECTION.json':(1163,'a69c01c68a1caa726657f3535fd8786f763ac0e6cc86506930c5938bd39ee5d7')}
METHOD=dict(hypothesis='The first16 ciphertext labels initialize both unequal Chaocipher disks; readable text begins at decoded suffix[16:].',
 family='CHAO83_82_OFFSET',new_family_key_trials=0,existing_pairs=3526,existing_full_cases=7052,
 unchanged='Same original1176 normalized keys,3526 ordered pairs,two left constructions,right82 keywordmixed Unicode inventory,ordinary/reserved updates and per-message full-stream shared reset. No new keys/settings or body reset.',
 body='Decode original full stream then retain every decoded slot[16:] for scoring and reading. Header16 is processed, not discarded before state evolution.',
 reserved='Inherited observed left j0 produces U+FFFD UNKNOWN, then left j0/right r0 update. Preserve all body UNKNOWNs; wire reencryption distinguishes explicit reserved events from ordinary plaintext.',
 selection='Unchanged FI/EN half-bigram/half-trigram floor-penalized language model. Equal nine-message mean; top6 per language per independent-key stratum1/2, ties by lower original case_id, union<=24 plus first8 diagonal numericmix/full cases. Union<=32. No per-message language choice, tuning or backfill.',
 success='Substantive coherent Finnish/English passage under reproducible existing key/rule with exact reencryption. Automatic printable validity, probe scores and small chance words are not signals.',
 no_null=True,p_value=None,no_key_fit=True,no_blinding_claim=True,
 scope='New inspection framing only. Unselected readability remains UNCLEAR; no family/key exclusion.')


def sha(data):return hashlib.sha256(data).hexdigest()
def receipt(p):
 raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def write(p,j,compact=False):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(j,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)+'\n',encoding='utf-8',newline='\n')
def guard(p,functions,assignments=()):
 source=p.read_text('utf-8-sig');nodes=[];found=set()
 for n in ast.parse(source).body:
  if isinstance(n,ast.FunctionDef) and n.name in functions:nodes.append(n);found.add(n.name)
  elif isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id in assignments for x in n.targets):
   assert all(isinstance(x,ast.Name) and x.id in assignments for x in n.targets);nodes.append(n)
 assert found==set(functions)
 ns=dict(Counter=Counter,itertools=itertools,unicodedata=unicodedata,math=math,re=re,hashlib=hashlib,json=json,UNKNOWN=UNKNOWN)
 exec(compile(ast.Module(nodes,type_ignores=[]),str(p)+' [guarded definitions only]','exec'),ns)
 selected='\n\n'.join(ast.get_source_segment(source,n) for n in nodes)
 return ns,dict(**receipt(p),guarded_functions=functions,guarded_constants=list(assignments),definition_sha256=sha(selected.encode()),original_main_executed=False)
def helpers():
 ch,cp=guard(ROOT/'scripts/tier1_chaocipher_83_82.py',['right_order','update','encrypt','wire_encrypt','decrypt'],['MIDPOINT'])
 deck,dp=guard(ROOT/'scripts/tier1_keyword_deck.py',['normalized_keyword','initial_deck'])
 pr,pp=guard(ROOT/'scripts/tier1_printable_keyword_autokey.py',[],['UPPER','LOWER','PUNCTUATION','RAW_INVENTORY','CANONICAL'])
 lang,lp=guard(ROOT/'scripts/tier1_game_autokey_language_inspection.py',['corpus_body','train','score_codes','codes_from_text','literal_oracle'],['ALPHABET','V','LANGUAGES','CORPORA'])
 assert cp['sha256']=='0ef2641313b5cd03b0816012c3471289b28a83224ff128c5555e9c2a7ea6f82f'
 assert dp['sha256']=='dafb4551d1746e7c2e867855a4408b57c4ed77a0cefa32b7135ae8a40937953b'
 assert pp['sha256']=='a301a99f96d0ede101dcce4503f358af5cd76aff0aef2e2627cb116508f0d0c9'
 assert lp['sha256']=='a0d58118eac99354633c17edd9f4cc79e89dd37ec7978ffdcd7dcf846a038bef'
 return dict(ch=ch,deck=deck,printable=pr,lang=lang),dict(cipher=cp,left_deck=dp,inventory=pp,language=lp)
def carried_state(cipher,left,right,ch):
 left=list(left);right=list(right)
 for c in cipher:
  j=left.index(c);r=j-1 if j else 0;left,right=ch['update'](left,right,j,r)
 return left,right

def fixtures(h,packet,models):
 ch=h['ch'];canonical=h['printable']['CANONICAL'];checks=0;reserved_checks=0;reset_differences=0
 for entry in packet['keys'][:8]:
  for mode in ['numericmix','columnar']:
   left=h['deck']['initial_deck'](entry['normalized'],mode);right=list(ch['right_order'](entry['normalized'],canonical))
   text='The eyes return. Noita ja Kolmisilm\u00e4! '+canonical
   wire=ch['encrypt'](text,left,right);full=ch['decrypt'](wire,left,right)
   l,r=carried_state(wire[:16],left,right,ch);suffix=ch['decrypt'](wire[16:],l,r)
   assert suffix['text']==full['text'][16:]==text[16:]
   assert ch['encrypt'](suffix['text'],l,r)==wire[16:]
   assert full['wire_reencrypted'] and full['ordinary_plaintext_reencrypted']
   assert (l,r)!=(left,right) and ch['decrypt'](wire[16:],left,right)['text']!=suffix['text']
   reset_differences+=1;checks+=1
   # Explicit reserved events both inside the header and the retained body.
   displayed=text[:];events={0,8,19,31};displayed=''.join(UNKNOWN if i in events else c for i,c in enumerate(displayed))
   wire=ch['wire_encrypt'](displayed,events,left,right);rec=ch['decrypt'](wire,left,right)
   assert rec['text']==displayed and set(rec['reserved_positions'])==events and len(rec['text'])==len(wire)
   l,r=carried_state(wire[:16],left,right,ch);body=ch['decrypt'](wire[16:],l,r)
   assert body['text']==rec['text'][16:] and set(body['reserved_positions'])=={i-16 for i in events if i>=16}
   assert ch['wire_encrypt'](body['text'],set(body['reserved_positions']),l,r)==wire[16:]
   reserved_checks+=1
 assert checks==reserved_checks==reset_differences==16
 oracle=0
 for text in ['', 'a','ABC \u00c5\u00d6','a, \u00e5\u00f6?'+UNKNOWN+' a  ','ab'+UNKNOWN+'cd','   ']:
  scores,bad=h['lang']['score_codes'](h['lang']['codes_from_text'](text),models)
  assert bad==sum(c<0 for c in h['lang']['codes_from_text'](text))
  for score,model in zip(scores,models):assert abs(score-h['lang']['literal_oracle'](text,model))<1e-12;oracle+=1
 return dict(status='PASS',known_key_full_and_carried_suffix_roundtrips=checks,suffix_equals_full_decode_16=True,
  reset_body_differs_on_fixed_synthetic_text=reset_differences,reserved_header_and_body_slot_preservation=reserved_checks,
  full_and_suffix_wire_roundtrip=True,ordinary_text_roundtrip=True,unchanged_score_literal_oracle_checks=oracle,
  no_unknown_key_solver_or_recovery_gate_claim=True,before_Eye_access=True)

def duplicate_check():
 result={}
 for name in ['notes/IDEAS.md','data/research-map.json']:
  result[name]=[dict(line=i,text=line) for i,line in enumerate((ROOT/name).read_text('utf-8-sig').splitlines(),1) if any(t in line.lower() for t in ['chaocipher','chao83_82','header-state','carried-header'])]
 return dict(matches=result,conclusion='Existing unequal83/82 full/reset-body cases are retained, not new family/key trials. This body-only inspection carries the original full header state and adds fixed one/two-key selection strata; no previous carried-state body score/readout.')
def keep(top,c,language):
 top.append(c);top.sort(key=lambda a:(-a['scores'][language],a['original_case_id']));del top[6:]
def command():return 'python scripts/tier1_chaocipher_header_state_body.py --run --keys results/tier1_keyword_autokey_20261010/generated/KEYS.json'
def rows(packet,pairs,best,selected,manual=False):
 byid={e['id']:e for e in packet['keys']};coverage=Counter(c['pair_id'] for c in selected)
 lines=['# Existing unequal83/82 pairs: carried-header body inspection','',
 'These are inspection rows for existing family/key pairs, not new trials. Original full stream is decoded and suffix[16:] retained without either-disk reset. One/two-word stratum selection is fixed. Printable validity is expected. Unselected readability remains UNCLEAR.',
 'Keys shown below are bounded labels; exact literals/normalizations remain in the unchanged pinned KEYS.json and ordered pair packet.','',
 '| Existing pair | Left key/ID | Right key/ID | Independent keys | Existing full cases rescored | Body valid frames | Best FI | Best EN | Selected settings read | Status |',
 '|---|---|---|---:|---:|---:|---:|---:|---:|---|']
 def label(i):
  text=byid[i]['literal'];return json.dumps(text[:64]+('...' if len(text)>64 else ''),ensure_ascii=False).replace('|','&#124;')+' ('+i+')'
 for p in pairs:
  b=best[p['id']];n=coverage[p['id']];status='NOTHING: selected body settings only' if manual and n else 'UNCLEAR: readability not inspected'
  lines.append(f"| {p['id']} | {label(p['left_id'])} | {label(p['right_id'])} | {p['independent_keys']} | 2 | {b['body_valid_frames']} | {b['FI']:.8f} | {b['EN']:.8f} | {n if manual else 0} | {status} |")
 (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 assert (OUT/'KEY_TRIAL_ROWS.md').stat().st_size<1048576

def run(packet_path):
 started=time.time();raw=packet_path.read_bytes();assert len(raw)==765762 and sha(raw)==PACKET_SHA;packet=json.loads(raw)
 h,hpins=helpers();gen=OUT/'generated';gen.mkdir(parents=True,exist_ok=True)
 prior_files=[]
 for name,(size,pin) in PINS.items():
  p=PRIOR/'generated'/name;r=receipt(p);assert r['bytes']==size and r['sha256']==pin;prior_files.append(r)
 pairs=json.loads((PRIOR/'generated/KEY_PAIRS.json').read_bytes())['pairs'];assert len(pairs)==3526
 assert sum(p['independent_keys']==1 for p in pairs)==1176
 for entry in packet['keys']:assert entry['normalized']==h['deck']['normalized_keyword'](entry['literal'])
 old_full={}
 with gzip.open(PRIOR/'generated/CASE_COUNTS.jsonl.gz','rt',encoding='utf-8') as f:
  for line in f:
   c=json.loads(line)
   if c['setting']['frame']=='full':old_full[c['case_id']]=c
 assert len(old_full)==7052
 models=[];corpora=[];prior_models=json.loads((ROOT/'results/tier1_game_autokey_language_inspection_20261010/RESULT.json').read_bytes())['model_summaries']
 for language in h['lang']['LANGUAGES']:
  rel,size,pin,_=h['lang']['CORPORA'][language];p=ROOT/rel;data=p.read_bytes();assert len(data)==size and sha(data)==pin
  model=h['lang']['train'](h['lang']['corpus_body'](data.decode('utf-8-sig')));assert model['summary']==prior_models[language]
  models.append(model);corpora.append(dict(language=language,**receipt(p),model_summary=model['summary']))
 checks=fixtures(h,packet,models);write(gen/'PRE_EYE_FIXTURES.json',checks)
 compact_prior=[receipt(PRIOR/name) for name in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']]
 roots=[ROOT/name for name in ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json','data/reference_texts/kalevala_manifest.json']]
 language_receipts=[receipt(ROOT/'results/tier1_game_autokey_language_inspection_20261010'/name) for name in ['INPUTS.json','RESULT.json']]
 inputs=dict(date='2026-10-10',tier=1,owned_paths=['scripts/tier1_chaocipher_header_state_body.py','results/tier1_chaocipher_header_state_body_20261010/**'],
  exact_read_allowlist=[str(p) for p in roots]+[r['path'] for r in compact_prior+prior_files+language_receipts]+[str(packet_path),str(ROOT/'data/derived/messages.json')]+[r['path'] for r in hpins.values()]+[r['path'] for r in corpora],
  root_receipts=[receipt(p) for p in roots],keyword_packet=receipt(packet_path),prior_compact_receipts=compact_prior,prior_generated_receipts=prior_files,
  unchanged_helper_pins=hpins,language_receipts=language_receipts,corpora=corpora,duplicate_check=duplicate_check(),method_declared_before_Eyes=METHOD,
  pre_Eye_fixtures=checks,dependencies=['Python3.12 standard library'],seeds=[],regeneration=command(),script=receipt(Path(__file__)))
 write(OUT/'INPUTS.json',inputs)
 print('Pre-Eye state/roundtrip fixtures PASS;7052 existing full cases; fixed top6 per language/stratum plus8 declared. Opening Eyes.',flush=True)
 p=ROOT/'data/derived/messages.json';eye=json.loads(p.read_bytes())['messages'];names=list(eye)
 assert names==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 full={name:e['values'] for name,e in eye.items()}
 for name,cipher in full.items():
  assert len(cipher)>16 and all(0<=v<83 for v in cipher) and all(a!=b for a,b in zip(cipher,cipher[1:]))
 inputs.update(Eye_receipt=receipt(p),message_lengths={n:len(v) for n,v in full.items()});write(OUT/'INPUTS.json',inputs)
 byid={e['id']:e for e in packet['keys']};ch=h['ch'];lang=h['lang'];canonical=h['printable']['CANONICAL']
 top={(s,l):[] for s in [1,2] for l in ['FI','EN']};fixed=[];best={};totals=Counter();case_count=0
 countpath=gen/'CASE_COUNTS.jsonl.gz'
 with countpath.open('wb') as f,gzip.GzipFile(fileobj=f,mode='wb',filename='',mtime=0,compresslevel=6) as stream:
  for pi,pair in enumerate(pairs):
   lk=byid[pair['left_id']]['normalized'];rk=byid[pair['right_id']]['normalized'];right=list(ch['right_order'](rk,canonical))
   b=dict(FI=-math.inf,EN=-math.inf,body_valid_frames=0,body_UNKNOWN=0,body_slots=0);best[pair['id']]=b
   for mi,mode in enumerate(['numericmix','columnar']):
    cid=4*pi+2*mi;left=h['deck']['initial_deck'](lk,mode);decoded={};scores=dict(FI=0.,EN=0.);u=slots=valid=fullu=fullslots=fullvalid=badtotal=0
    for name,cipher in full.items():
     rec=ch['decrypt'](cipher,left,right);body=rec['text'][16:];reserved=[i-16 for i in rec['reserved_positions'] if i>=16]
     l,r=carried_state(cipher[:16],left,right,ch)
     assert ch['wire_encrypt'](body,set(reserved),l,r)==cipher[16:]
     if not reserved:assert ch['encrypt'](body,l,r)==cipher[16:]
     codes=lang['codes_from_text'](body);assert len(codes)==len(body)==len(cipher)-16
     sc,bad=lang['score_codes'](codes,models)
     decoded[name]=dict(text=body,slots=len(body),UNKNOWN=len(reserved),reserved_positions=reserved,header_text=rec['text'][:16],
      header_UNKNOWN=sum(i<16 for i in rec['reserved_positions']),full_wire_reencrypted=True,body_wire_reencrypted=True,
      ordinary_body_reencrypted=not reserved,all_valid=not reserved,language_penalized_slots=bad,language_scores=dict(zip(['FI','EN'],sc)))
     for la,score in zip(['FI','EN'],sc):scores[la]+=score/9
     u+=len(reserved);slots+=len(body);valid+=not reserved;fullu+=rec['UNKNOWN'];fullslots+=rec['slots'];fullvalid+=rec['all_valid'];badtotal+=bad
    old=old_full[cid];assert old['pair_id']==pair['id'] and old['setting']['left_construction']==mode
    assert (fullu,fullslots,fullvalid)==(old['UNKNOWN'],old['slots'],old['all_valid_messages'])
    c=dict(original_case_id=cid,pair_id=pair['id'],left_id=pair['left_id'],right_id=pair['right_id'],independent_keys=pair['independent_keys'],
     setting=dict(left_construction=mode,right_order='keywordmixed_Unicode82',source_frame='full',readout='carried_state_suffix16',direction='forward'),
     scores=scores,body_slots=slots,body_UNKNOWN=u,body_all_valid_messages=valid,body_nine_message_all_valid=valid==9,
     language_penalized_slots=badtotal,full_UNKNOWN=fullu,full_all_valid_messages=fullvalid,full_wire_reencrypted_frames=9,body_wire_reencrypted_frames=9,ordinary_body_reencrypted_frames=valid,
     original_case_count_matches=True,new_family_key_trial=False)
    stream.write((json.dumps(c,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
    selected=dict(c,normalized_left=lk,normalized_right=rk,decoded=decoded)
    for la in ['FI','EN']:keep(top[(pair['independent_keys'],la)],selected,la);b[la]=max(b[la],scores[la])
    if pi<8 and mode=='numericmix':fixed.append(selected)
    for k,v in [('existing_full_cases_rescored',1),('message_bodies',9),('body_slots',slots),('body_UNKNOWN',u),('body_all_valid_frames',valid),('body_all_nine_valid_cases',valid==9),('full_UNKNOWN',fullu),('full_wire_reencrypted_frames',9),('body_wire_reencrypted_frames',9),('ordinary_body_reencrypted_frames',valid)]:totals[k]+=v
    b['body_valid_frames']+=valid;b['body_UNKNOWN']+=u;b['body_slots']+=slots;case_count+=1
   if (pi+1)%600==0:print('Rescored existing pair '+pair['id'],flush=True)
 assert case_count==7052
 selected={}
 for (s,la),cases in top.items():
  for c in cases:
   if c['original_case_id'] not in selected:selected[c['original_case_id']]=dict(c,selection_reasons=[])
   selected[c['original_case_id']]['selection_reasons'].append(f'top6_{la}_independent_keys{s}')
 for c in fixed:
  if c['original_case_id'] not in selected:selected[c['original_case_id']]=dict(c,selection_reasons=[])
  selected[c['original_case_id']]['selection_reasons'].append('first8_diagonal_numericmix_full')
 sl=[selected[i] for i in sorted(selected)];assert len(sl)<=32
 write(gen/'SELECTED_TRANSCRIPTS.json',dict(UNKNOWN_glyph=UNKNOWN,selection=METHOD['selection'],all_retained_body_slots_preserved=True,cases=sl))
 write(gen/'PAIR_COUNTS.json',best,True);rows(packet,pairs,best,sl)
 previous=json.loads((PRIOR/'RESULT.json').read_bytes());prior_inspected=set(previous['manual_inspection']['selected_case_ids'])
 result=dict(status='UNCLEAR_PENDING_MANUAL_INSPECTION',hypothesis=METHOD['hypothesis'],tier=1,new_family_key_trials=0,
  existing_pairs=3526,one_key_pairs=1176,two_key_pairs=2350,existing_full_cases_rescored=7052,totals=dict(totals),
  selected_cases=len(sl),selected_bodies=9*len(sl),selected_distinct_pairs=len({c['pair_id'] for c in sl}),
  selected_cases_by_independent_keys=dict(Counter(str(c['independent_keys']) for c in sl)),
  selected_distinct_pairs_by_independent_keys={str(s):len({c['pair_id'] for c in sl if c['independent_keys']==s}) for s in [1,2]},
  selection_case_ids={f'{s}_{la}':[c['original_case_id'] for c in cases] for (s,la),cases in top.items()},
  prior_full_inspection_case_ids=sorted(prior_inspected),prior_full_inspection_pairs=previous['manual_inspection']['inspected_pairs'],
  manual_inspection=None,printable_validity_expected_NOT_SIGNAL=True,nulls=0,p_value=None,
  limitations=[METHOD['scope'],'Experimental unequal83/82 adaptation remains unverified as a Noita cipher.','Header-as-state and source-corpus selector are explicit assumptions; no fitting, heldout or broad exclusion.','Reserved wire events are not decoded plaintext proof.'],
  fixture_checks=checks,regeneration=command(),dependencies=['Python3.12 standard library'],elapsed_seconds=time.time()-started,
  artifacts=dict(script=receipt(Path(__file__)),inputs=receipt(OUT/'INPUTS.json'),rows=receipt(OUT/'KEY_TRIAL_ROWS.md'),generated=[receipt(p) for p in [gen/'PRE_EYE_FIXTURES.json',countpath,gen/'SELECTED_TRANSCRIPTS.json',gen/'PAIR_COUNTS.json']]))
 write(OUT/'RESULT.json',result)
 print(json.dumps({k:result[k] for k in ['status','new_family_key_trials','existing_full_cases_rescored','totals','selected_cases','selected_cases_by_independent_keys','selected_distinct_pairs_by_independent_keys','elapsed_seconds']},ensure_ascii=True),flush=True)

def finalize():
 result=json.loads((OUT/'RESULT.json').read_bytes());sl=json.loads((OUT/'generated/SELECTED_TRANSCRIPTS.json').read_bytes())['cases']
 packet=json.loads(PACKET.read_bytes());pairs=json.loads((PRIOR/'generated/KEY_PAIRS.json').read_bytes())['pairs'];best=json.loads((OUT/'generated/PAIR_COUNTS.json').read_bytes())
 inspected={c['pair_id'] for c in sl};prior=json.loads((PRIOR/'RESULT.json').read_bytes());previous_cases=prior['manual_inspection']['selected_case_ids']
 previous_pairs={f'P{cid//4+1:04d}' for cid in previous_cases};union=inspected|previous_pairs
 manual=dict(status='NOTHING',method='Every preselected complete nine-message carried-state suffix was read with exact case/punctuation/UNKNOWN retained.',
  coherent_substantial_passages=0,nine_message_plaintext_candidates=0,selected_cases=len(sl),selected_bodies=9*len(sl),inspected_pairs=len(inspected),
  inspected_pairs_by_independent_keys={str(s):len({c['pair_id'] for c in sl if c['independent_keys']==s}) for s in [1,2]},
  original_case_ids=[c['original_case_id'] for c in sl],body_transcript_receipt=receipt(OUT/'generated/SELECTED_TRANSCRIPTS.json'),
  previous_full_inspected_pairs=len(previous_pairs),newly_inspected_existing_pairs=len(inspected-previous_pairs),
  cumulative_distinct_pairs_with_any_bounded_inspection=len(union),existing_pairs_without_any_bounded_inspection=3526-len(union),
  selected_body_settings_only=True,unselected_readability='UNCLEAR',new_family_key_trials=0)
 write(OUT/'generated/INSPECTION.json',manual);rows(packet,pairs,best,sl,True)
 result.update(status='NOTHING',manual_inspection=manual,substantive_readable_passages=0)
 result['artifacts']['script']=receipt(Path(__file__));result['artifacts']['rows']=receipt(OUT/'KEY_TRIAL_ROWS.md')
 result['artifacts']['generated']=[r for r in result['artifacts']['generated'] if Path(r['path']).name!='INSPECTION.json']+[receipt(OUT/'generated/INSPECTION.json')]
 result['regeneration_with_inspection']=command()+'; read every selected nine-message suffix set, then run python scripts/tier1_chaocipher_header_state_body.py --finalize-no-readable only if no substantive passage.'
 write(OUT/'RESULT.json',result)
 for name in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']:assert (OUT/name).stat().st_size<1048576
 print(json.dumps(dict(status='NOTHING',new_family_key_trials=0,inspection=manual),ensure_ascii=True))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',action='store_true');parser.add_argument('--keys',type=Path,default=PACKET);parser.add_argument('--finalize-no-readable',action='store_true');args=parser.parse_args()
 if args.run:run(args.keys)
 if args.finalize_no_readable:finalize()
 if not(args.run or args.finalize_no_readable):print(json.dumps(METHOD,ensure_ascii=True,indent=2))
