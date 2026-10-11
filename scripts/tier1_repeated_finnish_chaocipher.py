"""One Tier1 repeated-Finnish-right-book unequal Chaocipher trial; no old CLI."""
from __future__ import annotations
import argparse, ast, hashlib, json
from collections import Counter
from pathlib import Path

ROOT_DEFAULT = Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
OUT_DEFAULT = Path(__file__).resolve().parents[1] / 'results/tier1_repeated_finnish_chaocipher_20261011'
FI30 = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6'
UNKNOWN = '\ufffd'
MIDPOINT = 41
OLD = 'scripts/tier1_chaocipher_83_82.py'
OLD_SHA = '0ef2641313b5cd03b0816012c3471289b28a83224ff128c5555e9c2a7ea6f82f'
ALPHA = 'scripts/tier1_keyword_autokey.py'
ALPHA_SHA = '67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET = 'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA = '40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYES = 'data/derived/messages.json'
EYES_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DOCS = ['AGENTS.md', 'notes/SOLVE_GOAL.md', 'notes/IDEAS.md', 'data/research-map.json']
PRIORS = ['results/tier1_chaocipher_83_82_20261010/' + s for s in ('INPUTS.json', 'RESULT.json', 'KEY_TRIAL_ROWS.md')]
METHOD = dict(family='CHAO83_REPEATED_FI30_RIGHT',independent_keywords=1,
 left='numeric_mixed83(normalized starter keyword)',
 right='Deduplicate normalized keyword characters in FI30, append unused FI30 in base order; repeat this30-character book and truncate to82: two full copies plus first22.',
 FI30=FI30, midpoint=41,
 ordinary='First occurrence right.index(p)=r, j=r+1; emit left[j]. Reuse exact pinned unequal83/82 update.',
 update='Left rotate j to0 then move index1 to41. Right rotate r+1 to0 then move index2 to41.',
 reserved='Observed left j0 gives UNKNOWN, r0, and the old literal reserved-state update. It is not plaintext.',
 noncanonical='For j>0 actual r=j-1; candidate right[r]. Later-copy event if r != right.index(candidate). Retain actual r/update; never repair with another copy.',
 framing='ONE canonical full forward reset per original message; c0 is decoded. All16 header events update both books; BODY=FULL[16:] with carried state.',
 output='Candidate characters plus same-length invalid-marked display; reserved and noncanonical positions remain explicit.',
 validation='Explicit rank-trace replay is wire validation only. Ordinary character-only encryption independently uses .index first occurrence; full and carried-body checked separately.',
 success='Sustained coherent Finnish/English under one fixed supplied-key rule with ordinary character-only reencryption. Isolated fragments/validity not SIGNAL.',
 limits='Experimental repeated-book adaptation, not standard Chaocipher or an authored Noita rule. Changing books are not stationary homophone pools. Conditional left-label isomorphism requires same initial right book and same plaintext actions.',
 nulls=0,p_value=None,scorers=0,key_fitting=False)

def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes(); return dict(path=str(p).replace('\\','/'),bytes=len(b),sha256=sha(b),canonical_LF_sha256=sha(b.replace(b'\r\n',b'\n')))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def pure(root):
 ns={'MIDPOINT':MIDPOINT}; snapshots=[]; pins={}; ast_pins={}
 for rel,names,expected in [(OLD,{'update','direct_oracle','encrypt'},OLD_SHA),(ALPHA,{'alphabet','invert'},ALPHA_SHA)]:
  p=root/rel;b=p.read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==expected,(rel,'LF pin mismatch')
  text=b.decode('utf-8-sig');tree=ast.parse(text);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
  assert {n.name for n in nodes}==names
  for n in nodes:
   for sub in ast.walk(n):
    assert not isinstance(sub,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal))
    if isinstance(sub,ast.Call) and isinstance(sub.func,ast.Name): assert sub.func.id not in {'open','eval','exec','compile','__import__','globals','locals','getattr','setattr','Path'}
   ast_pins[rel+':'+n.name]=sha(ast.dump(n,include_attributes=False).encode())
   snapshots.append(ast.get_source_segment(text,n))
  exec(compile(ast.Module(body=nodes,type_ignores=[]),rel+' [selected pure definitions only]','exec'),ns)
  pins[rel]=pin(p)
 return ns,pins,ast_pins,'MIDPOINT = 41\n\n'+'\n\n'.join(snapshots)+'\n'

def config(entry,h):
 key=entry['normalized'];assert key
 order=list(dict.fromkeys(c for c in key if c in FI30));order += [c for c in FI30 if c not in order]
 assert len(order)==30 and set(order)==set(FI30)
 right=(order*3)[:82];left=h['alphabet'](key,'numeric_mixed');assert h['invert'](left)
 assert len(right)==82 and Counter(Counter(right).values())==Counter({3:22,2:8})
 fp=sha(json.dumps([left,right],ensure_ascii=False,separators=(',',':')).encode())
 return dict(key_id=entry['id'],literal=entry['literal'],normalized=key,base_order=''.join(order),left=left,right=''.join(right),tuple_sha256=fp,distinct_right_characters=30,right_multiplicities=dict(Counter(right)))

def oracle_encrypt(text,left,right,h):
 left=list(left);right=list(right);out=[]
 for char in text:
  r=next(i for i,v in enumerate(right) if v==char);j=r+1;out.append(left[j]);left,right=h['direct_oracle'](left,right,j,r)
 return out

def trace_replay(events,left,right,h):
 left=list(left);right=list(right);out=[]
 for e in events:
  j=e['j'];r=e['r'];assert r==(j-1 if j else 0)
  assert e['candidate']==(right[r] if j else UNKNOWN)
  out.append(left[j]);left,right=h['update'](left,right,j,r)
 return out

def decode(cipher,left0,right0,h):
 left=list(left0);right=list(right0);events=[];reserved=[];noncanonical=[];body_state=None
 for i,c in enumerate(cipher):
  if i==16:body_state=(list(left),list(right))
  j=left.index(c);r=j-1 if j else 0;char=right[r] if j else UNKNOWN;first=right.index(char) if j else None
  invalid=not j or r!=first
  if not j: reserved.append(i)
  elif r!=first: noncanonical.append(i)
  events.append(dict(position=i,j=j,r=r,first_occurrence_r=first,candidate=char,reserved=not j,noncanonical=bool(j and r!=first)))
  updated=h['update'](left,right,j,r);assert updated==h['direct_oracle'](left,right,j,r);left,right=updated
 if body_state is None: body_state=(list(left),list(right))
 candidate=''.join(e['candidate'] for e in events);marked=''.join(UNKNOWN if e['reserved'] or e['noncanonical'] else e['candidate'] for e in events)
 assert len(candidate)==len(marked)==len(cipher)
 assert trace_replay(events,left0,right0,h)==cipher
 body_events=events[16:];assert trace_replay(body_events,*body_state,h)==cipher[16:]
 full_attempt=None if reserved else h['encrypt'](candidate,left0,right0)==cipher
 body_reserved=[x-16 for x in reserved if x>=16];body_noncanonical=[x-16 for x in noncanonical if x>=16]
 body_attempt=None if body_reserved else h['encrypt'](candidate[16:],*body_state)==cipher[16:]
 full_valid=not reserved and not noncanonical;body_valid=not body_reserved and not body_noncanonical
 if full_valid:assert full_attempt is True
 if body_valid:assert body_attempt is True
 return dict(candidate_FULL=candidate,candidate_HEADER16=candidate[:16],candidate_BODY=candidate[16:],
  marked_FULL=marked,marked_HEADER16=marked[:16],marked_BODY=marked[16:],slots=len(cipher),body_slots=max(0,len(cipher)-16),
  reserved_positions=reserved,noncanonical_positions=noncanonical,body_reserved_positions=body_reserved,body_noncanonical_positions=body_noncanonical,
  rank_events=events,full_rank_trace_wire_replay=True,carried_body_rank_trace_wire_replay=True,
  full_candidate_character_only_reencrypt=full_attempt,body_candidate_character_only_reencrypt=body_attempt,
  ordinary_full_valid=full_valid,ordinary_carried_body_valid=body_valid,
  ordinary_full_reencrypted=True if full_valid else None,ordinary_carried_body_reencrypted=True if body_valid else None)

def fixtures(configs,h):
 counts=Counter();assert len(FI30)==30 and len(set(FI30))==30
 texts=['NOITA JA SAMPO \u00c5\u00c4\u00d6 RETURN HOME','THE EYES RETURN TO THE NORTH','   AAAA \u00d6\u00d6\u00d6\u00d6 SPACE AND LETTERS',FI30*2,'']
 for cfg in configs:
  left=cfg['left'];right=list(cfg['right'])
  for j in range(83):assert h['update'](left,right,j,j-1 if j else 0)==h['direct_oracle'](left,right,j,j-1 if j else 0);counts['all_position_update_oracles']+=1
  for text in texts:
   c=h['encrypt'](text,left,right);assert c==oracle_encrypt(text,left,right,h);d=decode(c,left,right,h)
   assert d['candidate_FULL']==d['marked_FULL']==text and not d['reserved_positions'] and not d['noncanonical_positions']
   assert d['ordinary_full_reencrypted'] and d['ordinary_carried_body_reencrypted']
   assert all(a!=b for a,b in zip(c,c[1:]));assert h['encrypt'](text,left,right)==c
   counts['known_literal_full_body_roundtrips']+=1
  assert h['encrypt']('NOITA JA SAMPO',left,right)[:8]==h['encrypt']('NOITA JA LOUHI',left,right)[:8];counts['shared_prefix_reset']+=1
  other=list(reversed(left));bijection=dict(zip(left,other));sample=FI30*2+'NOITA'
  c1=h['encrypt'](sample,left,right);c2=h['encrypt'](sample,other,right);assert [bijection[c] for c in c1]==c2;counts['common_right_state_label_isomorphs']+=1
  # The later copy produces a plausible candidate letter but is not first-copy plaintext.
  char=right[0];later=next(i for i in range(1,82) if right[i]==char)
  d=decode([left[later+1]],left,right,h);assert d['candidate_FULL']==char and d['marked_FULL']==UNKNOWN
  assert d['noncanonical_positions']==[0] and d['full_candidate_character_only_reencrypt'] is False and d['ordinary_full_reencrypted'] is None;counts['later_copy_negative']+=1
  # Reserved j0 remains UNKNOWN, but following canonical state is retained literally.
  l,r=h['update'](left,right,0,0);tail='NOITA JA SAMPO RETURN \u00c5\u00c4\u00d6 HOME';wire=[left[0]]+h['encrypt'](tail,l,r)
  d=decode(wire,left,right,h);assert d['reserved_positions']==[0] and d['candidate_FULL']==UNKNOWN+tail
  assert d['ordinary_full_reencrypted'] is None and d['ordinary_carried_body_reencrypted'] is True;counts['reserved_header_valid_carried_body']+=1
  # A noncanonical header uses the observed rank, not a repaired first-copy state.
  l,r=h['update'](left,right,later+1,later);wire=[left[later+1]]+h['encrypt'](tail,l,r)
  d=decode(wire,left,right,h);assert d['noncanonical_positions']==[0] and d['candidate_FULL']==char+tail
  assert d['full_candidate_character_only_reencrypt'] is False and d['ordinary_carried_body_reencrypted'] is True;counts['noncanonical_header_valid_carried_body']+=1
  # Deliberately illegal later-copy event in the body must fail body character reencryption.
  prefix='NOITA JA SAMPO A';assert len(prefix)==16;l=list(left);r=list(right);wire=h['encrypt'](prefix,l,r)
  for p in prefix:
   pos=r.index(p);l,r=h['update'](l,r,pos+1,pos)
  bodychar=r[0];laterbody=next(i for i in range(1,82) if r[i]==bodychar);wire.append(l[laterbody+1])
  d=decode(wire,left,right,h);assert d['noncanonical_positions']==[16] and d['body_candidate_character_only_reencrypt'] is False and d['ordinary_carried_body_reencrypted'] is None;counts['body_later_copy_negative']+=1
 return dict(status='PASS',before_Eye_access=True,counts=dict(counts),first_copy_encoder=True,
  no_adjacent_repeat_proof='An ordinary emitted left[j] rotates to held left0 and stays there because the update moves index1 only. Next ordinary j=r+1>=1 cannot emit it.',
  isomorph_scope='Same initial right book and same plaintext action sequence; fixed bijection of initial left labels commutes with every position update. No arbitrary right-state guarantee.',
  controls_are_known_supplied_key_implementation_fixtures=True,no_hidden_key_recovery_or_blinding_claim=True)

def commands():
 base='python -X utf8 scripts/tier1_repeated_finnish_chaocipher.py --root <root-repository> --out <geometry-worktree>/results/tier1_repeated_finnish_chaocipher_20261011'
 return [base+' --stage prepare',base+' --stage run',base+' --stage read --start <key-index> --stop <exclusive-key-index>; read ranges [0,2),[2,4),[4,6),[6,8).',
  'Only after reading each range: '+base+' --stage mark --start <key-index> --stop <exclusive-key-index>',base+' --stage finalize']
def prepare(root,out):
 h,hpins,apins,snapshot=pure(root);raw=(root/PACKET).read_bytes();assert len(raw)==765762 and sha(raw)==PACKET_SHA
 packet=json.loads(raw);entries=packet['keys'][:8];assert [e['id'] for e in entries]==[f'K{i:04d}' for i in range(1,9)]
 configs=[config(e,h) for e in entries];assert len({c['tuple_sha256'] for c in configs})==8
 docs={r:pin(root/r) for r in DOCS};priors={r:pin(root/r) for r in PRIORS}
 ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig');research=load(root/'data/research-map.json')
 assert 'repeated Finnish' in ledger or 'repeated Finnish-letter' in ledger
 old=load(root/PRIORS[0]);assert '82 distinct' in old['method_declared_before_Eyes']['right']
 checks=fixtures(configs,h)
 gen=out/'generated';write(gen/'SOURCE_PREFLIGHT.json',dict(entries=entries,initial_configs=configs,distinct_derived_constructions=8,aliases=0,capacity_skips=0,
  duplicate_check='Queued repeated moving FI30 book differs from prior unique82 right-character books. Stationary homophone pool bounds do not apply to changing right states.',
  pre_Eye_fixtures=checks))
 (gen/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes());(gen/'HELPER_AST_SNAPSHOT.py').write_text(snapshot,encoding='utf-8',newline='\n')
 inp=dict(date='2026-10-11',tier=1,owned_paths=['scripts/tier1_repeated_finnish_chaocipher.py','results/tier1_repeated_finnish_chaocipher_20261011/**'],
  exact_read_allowlist=DOCS+[OLD,ALPHA,PACKET]+PRIORS+[EYES],docs=docs,prior_receipts=priors,helper_pins=hpins,guarded_AST_sha256=apins,
  packet=pin(root/PACKET),execution_source=pin(Path(__file__)),method_declared_before_Eyes=METHOD,initial_tuple_manifest=pin(gen/'SOURCE_PREFLIGHT.json'),
  fixtures=checks,Eye_input_opened=False,pre_Eye_source_corrections=['First prepare failed before Eye access because PowerShell stdin changed literal accented code points to question marks. Replaced all three affected source literals with explicit Unicode escapes.', 'Corrected synthetic16-header prefix from a17-character literal to NOITA JA SAMPO A before rerunning controls. No decoder or experimental rule changes.'],dependencies=['Python3 standard library'],regeneration=commands())
 write(out/'INPUTS.json',inp);write(gen/'INSPECTION.json',dict(read_key_ids=[],coherent_passages=0,assessment='Not read yet.'))
 print(json.dumps(dict(pre_Eye_fixtures=checks,keys=8,rules_per_key=1,distinct_tuples=8,Eye_input_opened=False),ensure_ascii=False))

def guard_prepared(root,out):
 inp=load(out/'INPUTS.json');assert pin(Path(__file__))['sha256']==inp['execution_source']['sha256']
 assert (out/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
 for rel,p in inp['helper_pins'].items():assert pin(root/rel)['canonical_LF_sha256']==p['canonical_LF_sha256']
 assert pin(root/PACKET)['sha256']==inp['packet']['sha256'];assert pin(out/'generated/SOURCE_PREFLIGHT.json')['sha256']==inp['initial_tuple_manifest']['sha256']
 h,_,_,_=pure(root);return inp,h,load(out/'generated/SOURCE_PREFLIGHT.json')
def rows(out,transcripts,read_ids):
 lines=['# Repeated Finnish-right-book Chaocipher:8 supplied-key rows','',
  'One independent keyword and ONE unchanged rule per literal key. FULL c0 decoded; header16 carried into body. Later-copy events are noncanonical; rank-trace wire replay is not ordinary plaintext reencryption.','',
  '| ID | Literal word | Expected / test | Full/body ordinary-valid | Reserved / noncanonical slots | Full/header/body read | Result |',
  '| --- | --- | --- | ---: | ---: | ---: | --- |']
 for t in transcripts:
  msgs=t['messages'];reserved=sum(len(m['reserved_positions']) for m in msgs);noncanon=sum(len(m['noncanonical_positions']) for m in msgs)
  full=sum(m['ordinary_full_valid'] for m in msgs);body=sum(m['ordinary_carried_body_valid'] for m in msgs);read=t['key_id'] in read_ids
  lines.append(f'| {t["key_id"]} | {t["literal"]} | Sustained FI/EN and exact first-copy encryption; repeated30-character right book | {full}/{body} | {reserved}/{noncanon} | '+('9/9/9' if read else '0/0/0')+' | '+('NOTHING: inspected,0 coherent' if read else 'UNCLEAR: not yet read')+' |')
 lines += ['', 'Exactly8 new literal family/key pairs; aliases0 and capacity skips0. No scorer, null, p-value, fitting or generic cipher-family exclusion. All nine public messages already exposed.', '', 'Source/initial tuple/control pins: INPUTS.json; full candidate/invalid-marked text and explicit rank events: ignored generated/TRANSCRIPTS.json, pinned by RESULT.json.']
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def manifest(out):
 names=['SOURCE_PREFLIGHT.json','EXECUTED_SOURCE.py','HELPER_AST_SNAPSHOT.py','TRANSCRIPTS.json','COUNTS.json','INSPECTION.json']
 return {'generated/'+n:pin(out/'generated'/n) for n in names}
def run(root,out):
 inp,h,pre=guard_prepared(root,out);assert fixtures(pre['initial_configs'],h)['status']=='PASS'
 raw=(root/EYES).read_bytes();assert sha(raw)==EYES_SHA;data=json.loads(raw);messages=data['messages'];assert len(messages)==9
 names=list(messages);ciphers=[messages[n]['values'] for n in names];assert all(all(isinstance(c,int) and 0<=c<83 for c in cs) for cs in ciphers)
 assert set(c for cs in ciphers for c in cs)==set(range(83));assert all(all(a!=b for a,b in zip(cs,cs[1:])) for cs in ciphers)
 transcripts=[];counts=[]
 for cfg in pre['initial_configs']:
  outputs=[]
  for name,cs in zip(names,ciphers):
   d=decode(cs,cfg['left'],list(cfg['right']),h);outputs.append(dict(message=name,**d))
  transcripts.append(dict(key_id=cfg['key_id'],literal=cfg['literal'],normalized=cfg['normalized'],tuple_sha256=cfg['tuple_sha256'],messages=outputs))
  counts.append(dict(key_id=cfg['key_id'],messages=[{k:m[k] for k in ('message','slots','body_slots','reserved_positions','noncanonical_positions','body_reserved_positions','body_noncanonical_positions','ordinary_full_valid','ordinary_carried_body_valid','full_candidate_character_only_reencrypt','body_candidate_character_only_reencrypt')} for m in outputs]))
 gen=out/'generated';write(gen/'TRANSCRIPTS.json',transcripts);write(gen/'COUNTS.json',counts);rows(out,transcripts,set())
 allmsgs=[m for t in transcripts for m in t['messages']]
 result=dict(date='2026-10-11',tier=1,status='UNCLEAR - computed, awaiting full reading',family=METHOD['family'],new_literal_family_key_pairs=8,independent_keywords_per_rule=1,
  rules_per_key=1,message_outputs=72,derived_aliases=0,capacity_skips=0,source_recipe=METHOD,Eye_receipt=pin(root/EYES),
  full_slots=sum(m['slots'] for m in allmsgs),body_slots=sum(m['body_slots'] for m in allmsgs),
  reserved_slots=sum(len(m['reserved_positions']) for m in allmsgs),noncanonical_slots=sum(len(m['noncanonical_positions']) for m in allmsgs),
  body_reserved_slots=sum(len(m['body_reserved_positions']) for m in allmsgs),body_noncanonical_slots=sum(len(m['body_noncanonical_positions']) for m in allmsgs),
  rank_trace_wire_full_checks=72,rank_trace_wire_carried_body_checks=72,
  ordinary_valid_full_reencryptions=sum(bool(m['ordinary_full_reencrypted']) for m in allmsgs),ordinary_valid_carried_body_reencryptions=sum(bool(m['ordinary_carried_body_reencrypted']) for m in allmsgs),
  candidate_full_character_reencrypt_matches=sum(m['full_candidate_character_only_reencrypt'] is True for m in allmsgs),candidate_body_character_reencrypt_matches=sum(m['body_candidate_character_only_reencrypt'] is True for m in allmsgs),
  manually_read_keys=0,manually_read_full_outputs=0,manually_read_header16_outputs=0,manually_read_carried_body_outputs=0,coherent_passages=0,
  unknown_display=UNKNOWN,invalid_marked_display_same_length=True,uninspected_key_ids=[t['key_id'] for t in transcripts],
  execution_source=inp['execution_source'],fixtures=inp['fixtures'],regeneration=commands(),generated_manifest=manifest(out),
  limitations=['This single supplied-key repeated moving-book convention only; not an exclusion of progressive/homophonic families.',
   'All9 public messages exposed; no blind/fresh holdout claim.', 'Rank-trace replay of later copies/reserved events is not character-only plaintext validation.',
   'No stationary-pool exclusion applies to this moving character assignment. No authenticated Noita rule or universal arbitrary-right-state isomorph claim.'])
 write(out/'RESULT.json',result);inp.update(Eye_input_opened=True,Eye_receipt=result['Eye_receipt'],message_lengths=dict(zip(names,map(len,ciphers))))
 write(out/'INPUTS.json',inp)
 print(json.dumps({k:result[k] for k in ('new_literal_family_key_pairs','message_outputs','full_slots','reserved_slots','noncanonical_slots','body_noncanonical_slots','ordinary_valid_full_reencryptions','ordinary_valid_carried_body_reencryptions')},ensure_ascii=False))
def read(out,start,stop):
 ts=load(out/'generated/TRANSCRIPTS.json');assert 0<=start<stop<=8
 for t in ts[start:stop]:
  print('\nKEY',t['key_id'],repr(t['normalized']))
  for m in t['messages']:
   print(m['message'],'candidate H16|BODY (exact FULL):\n'+m['candidate_HEADER16']+'|'+m['candidate_BODY'])
   print('marked invalid H16|BODY (same-length FULL):\n'+m['marked_HEADER16']+'|'+m['marked_BODY'])
   print('reserved',m['reserved_positions'],'NONCANONICAL',m['noncanonical_positions'])
 print('END COMPLETE KEYS',start,stop)
def mark(out,start,stop):
 assert 0<=start<stop<=8;ts=load(out/'generated/TRANSCRIPTS.json');p=out/'generated/INSPECTION.json';v=load(p)
 v['read_key_ids']=sorted(set(v['read_key_ids'])|{t['key_id'] for t in ts[start:stop]});v['assessment']='All candidate and invalid-marked FULL/header16/carried-body outputs for these IDs manually read;0 sustained coherent FI/EN.'
 write(p,v);print('READ_KEYS',len(v['read_key_ids']))
def finalize(out):
 ts=load(out/'generated/TRANSCRIPTS.json');v=load(out/'generated/INSPECTION.json');read_ids=set(v['read_key_ids']);assert read_ids=={t['key_id'] for t in ts}
 result=load(out/'RESULT.json');result.update(status='NOTHING - all72 outputs inspected;0 coherent',manually_read_keys=8,manually_read_full_outputs=72,
  manually_read_header16_outputs=72,manually_read_carried_body_outputs=72,coherent_passages=0,uninspected_key_ids=[],generated_manifest=manifest(out))
 rows(out,ts,read_ids);write(out/'RESULT.json',result);print(json.dumps({k:result[k] for k in ('status','new_literal_family_key_pairs','manually_read_keys','manually_read_full_outputs','coherent_passages')},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT_DEFAULT);ap.add_argument('--out',type=Path,default=OUT_DEFAULT)
 ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=8);a=ap.parse_args()
 if a.stage=='prepare':prepare(a.root,a.out)
 elif a.stage=='run':run(a.root,a.out)
 elif a.stage=='read':read(a.out,a.start,a.stop)
 elif a.stage=='mark':mark(a.out,a.start,a.stop)
 else:finalize(a.out)
