"""Eight-key Tier1 identity-label multiplicative F83 autokey adaptation; pure pinned core reuse."""
from __future__ import annotations
import argparse, ast, hashlib, json, unicodedata
from collections import Counter, deque
from pathlib import Path

ROOT_DEFAULT=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
CORE_DEFAULT=Path(__file__).resolve().parents[1]/'scripts/tier1_multiplicative_plaintext_autokey.py'
CORE_SHA='6cbaf10b1df64cef622b929d4aa71b10c20614e3e4d4301ead095733e5736172'
CORE_NAMES=('transition','inverse_oracle','transition_oracle','encode_steps','encode_text','decode','fixtures')
CORE_CONSTANTS=('BASE','ZS','UNKNOWN','STATE_UNKNOWN')
PRIOR_FOLDER='results/tier1_multiplicative_plaintext_autokey_20261011'
PRIOR_PINS={'INPUTS.json':(8498,'c63b018c36a0ae9067c5f16e9d067f238e4171b9cc4b7fb39927d8f23af7deaa'),'RESULT.json':(29527,'0b9a3f793b81fc3d046ac9652a3f2cc8b08f2d081ade0126288a124400c1c57b')}
OUT_DEFAULT=Path(__file__).resolve().parents[1]/'results/tier1_multiplicative_canonical_labels_20261011'
BASE='ABCDEFGHIJKLMNOPQRSTUVWXYZ \u00c5\u00c4\u00d6'
ZS=list(range(1,16))+list(range(-15,0))
UNKNOWN='\ufffd'
STATE_UNKNOWN='\u25a1'
ALPHA='scripts/tier1_keyword_autokey.py'
ALPHA_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYES='data/derived/messages.json'
EYES_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
METHOD=dict(family='CANONICAL_LABEL_MULTIPLICATIVE_PLAINTEXT_F83',independent_keywords=1,settings_per_key=1,
 D='Identity D=R=list(range(83)); canonical public labels are the experimental F83 coordinates.',
 adaptive_interpretation='Chosen after the old numeric-mixed rule failed. This is one explicit adaptive D/R change; it is not an authored Noita clue or a fresh holdout.',
 P='Unique in-base normalized keyword prefix then unused ABCDEFGHIJKLMNOPQRSTUVWXYZ SPACE '+ '\u00c5\u00c4\u00d6'+ '; SPACE is after Z.',base=BASE,signed_steps=ZS,
 a0='1 + sum(Unicode ordinals of normalized keyword) mod82',
 metadata='c0 metadata supplies r0=R(c0); it is not a plaintext slot.',
 encoder="r_next=(r+a*z) mod83; emit D[r_next]; then r=r_next and a=a*2**z mod83, negative exponents interpreted with modular inverse.",
 decoder='v=(R(c)-r)*inverse(a) mod83. Accept only declared signed-step residues. Unsupported v emits INVALID, halts without state update, and every subsequent retained slot is STATE_UNKNOWN.',
 framing='Full canonical forward reset once per original message. c1..c15 are15 plaintext header events; body starts at c16, plaintext index15, with state carried. No alternate primers/frames.',
 success='Sustained coherent Finnish/English with ordinary full/carried-body character reencryption. Accepted prefix checks, including empty prefixes, are not full-message checks.',
 limits='Invented keyword rule, not an authenticated Noita mechanism. Conditional affine label isomorphism requires fixed P/actions and related initial states. No actual plaintext-equality, flatness/mod101 or general-family exclusion claim.',
 nulls=0,p_value=None,scorers=0,key_fit=False)

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return dict(path=str(p).replace('\\','/'),bytes=len(b),sha256=sha(b),canonical_LF_sha256=sha(b.replace(b'\r\n',b'\n')))
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def helpers(root):
 p=root/ALPHA;b=p.read_bytes();assert len(b)==21034 and sha(b)==sha(b.replace(b'\r\n',b'\n'))==ALPHA_SHA
 s=b.decode('utf-8-sig');tree=ast.parse(s);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'normalize','alphabet','invert'}]
 assert {n.name for n in nodes}=={'normalize','alphabet','invert'}
 for n in nodes:
  for sub in ast.walk(n):
   assert not isinstance(sub,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal))
   if isinstance(sub,ast.Call) and isinstance(sub.func,ast.Name):assert sub.func.id not in {'open','eval','exec','__import__','compile','globals','locals','getattr','setattr','Path'}
 ns={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),ALPHA+' [guarded pure normalize/alphabet/invert only]','exec'),ns)
 return ns,pin(p),{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes},'\n\n'.join(ast.get_source_segment(s,n) for n in nodes)+'\n'
def config(e,h):
 key=e['normalized'];assert key and h['normalize'](e['literal'])==key
 P=list(dict.fromkeys(c for c in key if c in BASE));P+=[c for c in BASE if c not in P]
 D=list(range(83));R=h['invert'](D);assert D==R
 a0=1+sum(map(ord,key))%82
 assert len(P)==30 and set(P)==set(BASE) and len(set(ZS))==len({z%83 for z in ZS})==30
 assert all(z%83 and 1<=a0<83 for z in ZS)
 fp=sha(json.dumps([D,P,a0],ensure_ascii=False,separators=(',',':')).encode())
 return dict(key_id=e['id'],literal=e['literal'],normalized=key,D=D,R=R,P=''.join(P),a0=a0,tuple_sha256=fp)

def core(source):
 b=source.read_bytes();assert len(b)==25646 and sha(b)==sha(b.replace(b'\r\n',b'\n'))==CORE_SHA
 assert b.endswith(b'\n') and not b.endswith(b'\n\n')
 text=b.decode('utf-8-sig');tree=ast.parse(text);nodes=[]
 for n in tree.body:
  if isinstance(n,ast.FunctionDef) and n.name in CORE_NAMES:nodes.append(n)
  elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id in CORE_CONSTANTS:nodes.append(n)
 assert {n.name for n in nodes if isinstance(n,ast.FunctionDef)}==set(CORE_NAMES)
 assert {n.targets[0].id for n in nodes if isinstance(n,ast.Assign)}==set(CORE_CONSTANTS)
 for n in nodes:
  for sub in ast.walk(n):
   assert not isinstance(sub,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal))
   if isinstance(sub,ast.Call) and isinstance(sub.func,ast.Name):assert sub.func.id not in {'open','eval','exec','__import__','compile','globals','locals','getattr','setattr','Path','input'}
 ns={'Counter':Counter,'deque':deque};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(source)+' [pure constants/core only]','exec'),ns)
 assert ns['BASE']==BASE and ns['ZS']==ZS and ns['UNKNOWN']==UNKNOWN and ns['STATE_UNKNOWN']==STATE_UNKNOWN
 apins={(n.name if isinstance(n,ast.FunctionDef) else n.targets[0].id):sha(ast.dump(n,include_attributes=False).encode()) for n in nodes}
 snapshot='\n\n'.join(ast.get_source_segment(text,n) for n in nodes)+'\n'
 return ns,pin(source),apins,snapshot

def regeneration():
 base='python -X utf8 scripts/tier1_multiplicative_canonical_labels.py --root <root-repository> --core <pinned-multiplicative-source.py> --out <geometry-worktree>/results/tier1_multiplicative_canonical_labels_20261011'
 return [base+' --stage prepare',base+' --stage run',base+' --stage read --start <a> --stop <b>; ranges [0,2),[2,4),[4,6),[6,8).',
  'Only after reading each range: '+base+' --stage mark --start <a> --stop <b>',base+' --stage finalize']
def prepare(root,out,source):
 c,cpin,capins,csnapshot=core(source);h,hpin,apins,snapshot=helpers(root);raw=(root/PACKET).read_bytes();assert len(raw)==765762 and sha(raw)==PACKET_SHA
 entries=json.loads(raw)['keys'][:8];assert [e['id'] for e in entries]==[f'K{i:04d}' for i in range(1,9)]
 cfgs=[config(e,h) for e in entries];assert len({c['tuple_sha256'] for c in cfgs})==8
 docs={r:pin(root/r) for r in DOCS};ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig');research=load(root/'data/research-map.json')
 assert 'multiplicative' in ledger.lower() and 'canonical' in ledger.lower()
 prior={}
 for name,(size,digest) in PRIOR_PINS.items():
  path=source.parents[1]/PRIOR_FOLDER/name;assert path.exists();b=path.read_bytes();assert len(b)==size and sha(b)==digest;prior[name]=pin(path)
 old_result=load(source.parents[1]/PRIOR_FOLDER/'RESULT.json');assert old_result['coherent_passages']==0 and old_result['message_executions']==72 and old_result['manually_read_keys']==8
 checks=c['fixtures'](cfgs);gen=out/'generated';write(gen/'SOURCE_PREFLIGHT.json',dict(entries=entries,initial_configs=cfgs,distinct_tuples=8,aliases=0,capacity_skips=0,fixtures=checks,
  duplicate_check='Ledger/map exact scope checked: prior completed multiplicative trial used numeric_mixed D/R. This queued adaptation changes only D/R to identity. Chosen after its failure; no novelty/family exclusion claim.',prior_result_status=old_result['status']))
 (gen/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes());(gen/'HELPER_AST_SNAPSHOT.py').write_text(snapshot,encoding='utf-8',newline='\n')
 (gen/'CORE_AST_SNAPSHOT.py').write_text(csnapshot,encoding='utf-8',newline='\n');(gen/'PINNED_CORE_SOURCE.py').write_bytes(source.read_bytes())
 write(gen/'INSPECTION.json',dict(read_key_ids=[],coherent_passages=0,assessment='Not read yet.'))
 write(out/'INPUTS.json',dict(date='2026-10-11',tier=1,owned_paths=['scripts/tier1_multiplicative_canonical_labels.py','results/tier1_multiplicative_canonical_labels_20261011/**'],
  exact_read_allowlist=DOCS+[ALPHA,PACKET,EYES,str(source)]+[v['path'] for v in prior.values()],docs=docs,helper_pin=hpin,guarded_AST_sha256=apins,core_pin=cpin,core_AST_sha256=capins,core_functions_used=list(CORE_NAMES),core_constants_used=list(CORE_CONSTANTS),prior_receipts=prior,packet=pin(root/PACKET),execution_source=pin(Path(__file__)),
  initial_tuple_manifest=pin(gen/'SOURCE_PREFLIGHT.json'),method_declared_before_Eyes=METHOD,pre_Eye_fixtures=checks,Eye_input_opened=False,
  pre_Eye_source_corrections=[],post_Eye_source_corrections=[],dependencies=['Python3 standard library; modular inverse pow supported'],random_seeds=[],regeneration=regeneration()))
 print(json.dumps(dict(pre_Eye_fixtures=checks,keys=8,rules_per_key=1,distinct_tuples=8,Eye_input_opened=False),ensure_ascii=False))
def prepared(root,out,source):
 inp=load(out/'INPUTS.json');assert pin(Path(__file__))['sha256']==inp['execution_source']['sha256'] and (out/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
 assert pin(root/ALPHA)['sha256']==inp['helper_pin']['sha256'];assert pin(root/PACKET)['sha256']==inp['packet']['sha256'];assert pin(out/'generated/SOURCE_PREFLIGHT.json')['sha256']==inp['initial_tuple_manifest']['sha256']
 assert pin(source)['sha256']==inp['core_pin']['sha256'] and source.read_bytes()==(out/'generated/PINNED_CORE_SOURCE.py').read_bytes()
 return inp,load(out/'generated/SOURCE_PREFLIGHT.json')
def rows(out,ts,read_ids):
 lines=['# Canonical-label multiplicative plaintext F83 autokey:8 literal starter rows','',
  'One independently supplied word and ONE fixed rule. c0 is metadata;15 accepted header events carry state. Unsupported residue halts; prefix checks are not full ordinary re-encryption.','',
  '| ID | Literal word | Expected / test | Accepted / invalid / STATE_UNKNOWN slots | Full/body ordinary checks | FULL/header/body diagnostics read | Result |',
  '| --- | --- | --- | ---: | ---: | ---: | --- |']
 for t in ts:
  ms=t['messages'];accepted=sum(m['accepted_slots'] for m in ms);invalid=sum(m['invalid_events'] for m in ms);unknown=sum(m['state_unknown_slots'] for m in ms)
  full=sum(bool(m['ordinary_full_reencrypted']) for m in ms);body=sum(bool(m['ordinary_carried_body_reencrypted']) for m in ms);read=t['key_id'] in read_ids
  lines.append(f'| {t["key_id"]} | {t["literal"]} | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | {accepted}/{invalid}/{unknown} | {full}/{body} | '+('9/9/9' if read else '0/0/0')+' | '+('NOTHING: inspected,0 coherent' if read else 'UNCLEAR: unread')+' |')
 lines+=['','8 distinct new supplied-key adaptation pairs;0 aliases/capacity skips. D/R identity was chosen after the old numeric-mixed trial failed. No other transition, initial state, sign, P alphabet, frame, score, null or fitted keyword tested.','',
  'U+FFFD is the unsupported event; U+25A1 is every subsequent STATE_UNKNOWN slot. Candidate accepted prefixes, first invalid wire indices and exact status vectors remain in ignored generated/TRANSCRIPTS.json. Full/header15/body boundaries preserve all events, excluding metadata only.','',
  'Negative result only for the8 declared supplied keys/rule; no family exclusion, fresh holdout, actual plaintext-equality, authored-Noita, flatness or mod101 claim.']
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def manifest(out):
 return {'generated/'+n:pin(out/'generated'/n) for n in ['SOURCE_PREFLIGHT.json','EXECUTED_SOURCE.py','HELPER_AST_SNAPSHOT.py','CORE_AST_SNAPSHOT.py','PINNED_CORE_SOURCE.py','TRANSCRIPTS.json','COUNTS.json','INSPECTION.json']}
def run(root,out,source):
 inp,pre=prepared(root,out,source);c,cpin,capins,csnapshot=core(source);assert capins==inp['core_AST_sha256'] and c['fixtures'](pre['initial_configs'])['status']=='PASS'
 raw=(root/EYES).read_bytes();assert len(raw)==834847 and sha(raw)==EYES_SHA;messages=json.loads(raw)['messages'];assert len(messages)==9
 names=list(messages);ciphers=[messages[n]['values'] for n in names]
 assert set(c for cs in ciphers for c in cs)==set(range(83)) and all(all(isinstance(c,int) and 0<=c<83 for c in cs) for cs in ciphers)
 assert all(all(x!=y for x,y in zip(cs,cs[1:])) for cs in ciphers)
 ts=[];counts=[]
 for cfg in pre['initial_configs']:
  ms=[dict(message=n,**c['decode'](cs,cfg)) for n,cs in zip(names,ciphers)]
  ts.append(dict(key_id=cfg['key_id'],literal=cfg['literal'],normalized=cfg['normalized'],tuple_sha256=cfg['tuple_sha256'],messages=ms))
  counts.append(dict(key_id=cfg['key_id'],messages=[{k:m[k] for k in ('message','plaintext_slots','accepted_prefix_slots','first_invalid','invalid_events','state_unknown_slots','body_slots','body_available','body_invalid_events','body_state_unknown_slots','ordinary_full_reencrypted','ordinary_carried_body_reencrypted')} for m in ms]))
 gen=out/'generated';write(gen/'TRANSCRIPTS.json',ts);write(gen/'COUNTS.json',counts);rows(out,ts,set())
 ms=[m for t in ts for m in t['messages']]
 result=dict(date='2026-10-11',tier=1,family=METHOD['family'],status='UNCLEAR - computed; awaiting full diagnostic reading',new_literal_family_key_pairs=8,rules_per_key=1,derived_aliases=0,capacity_skips=0,message_executions=72,
  metadata_events=72,plaintext_slots=sum(m['plaintext_slots'] for m in ms),accepted_plaintext_slots=sum(m['accepted_slots'] for m in ms),
  unsupported_invalid_events=sum(m['invalid_events'] for m in ms),state_unknown_slots=sum(m['state_unknown_slots'] for m in ms),
  body_slots=sum(m['body_slots'] for m in ms),body_accepted_slots=sum(m['body_accepted_slots'] for m in ms),body_invalid_events=sum(m['body_invalid_events'] for m in ms),body_state_unknown_slots=sum(m['body_state_unknown_slots'] for m in ms),
  accepted_prefix_numeric_checks=72,empty_accepted_prefix_checks=sum(m['empty_accepted_prefix'] for m in ms),
  ordinary_full_reencryptions=sum(bool(m['ordinary_full_reencrypted']) for m in ms),ordinary_carried_body_reencryptions=sum(bool(m['ordinary_carried_body_reencrypted']) for m in ms),
  body_state_available_outputs=sum(m['body_available'] for m in ms),body_state_unavailable_outputs=sum(not m['body_available'] for m in ms),
  carried_body_prefix_numeric_checks=sum(m['body_accepted_prefix_numeric_check'] is True for m in ms),
  first_invalid_locations=[dict(key_id=t['key_id'],message=m['message'],**m['first_invalid']) for t in ts for m in t['messages'] if m['first_invalid']],
  manually_read_keys=0,manually_read_full_diagnostics=0,manually_read_header15_diagnostics=0,manually_read_carried_body_diagnostics=0,manually_read_accepted_prefix_diagnostics=0,
  coherent_passages=0,uninspected_key_ids=[t['key_id'] for t in ts],execution_source=inp['execution_source'],core_pin=inp['core_pin'],core_AST_sha256=inp['core_AST_sha256'],prior_receipts=inp['prior_receipts'],pre_Eye_source_corrections=inp['pre_Eye_source_corrections'],post_Eye_source_corrections=inp['post_Eye_source_corrections'],Eye_receipt=pin(root/EYES),method=METHOD,fixtures=inp['pre_Eye_fixtures'],
  generated_manifest=manifest(out),regeneration=regeneration(),limitations=['All nine public messages exposed; no fresh holdout or blinding.',
   'Unsupported residue halts without a transition. Later state is unavailable, not guessed or reset.',
   'Accepted-prefix checks including empty prefixes are not ordinary complete-message or body validation.',
   'Conditional affine-isomorphism premises only; no actual equal-plaintext, flatness, mod101 or Noita-authorship proof.',
   'Single finite8-key identity-label adaptation; chosen after numeric-mixed failed, not a broader multiplicative/autokey family exclusion.'])
 assert result['accepted_plaintext_slots']+result['unsupported_invalid_events']+result['state_unknown_slots']==result['plaintext_slots']
 write(out/'RESULT.json',result);inp.update(Eye_input_opened=True,Eye_receipt=result['Eye_receipt'],message_lengths=dict(zip(names,map(len,ciphers))))
 write(out/'INPUTS.json',inp);print(json.dumps({k:result[k] for k in ('message_executions','plaintext_slots','accepted_plaintext_slots','unsupported_invalid_events','state_unknown_slots','ordinary_full_reencryptions','ordinary_carried_body_reencryptions','body_state_available_outputs')},ensure_ascii=False))
def read(out,start,stop):
 ts=load(out/'generated/TRANSCRIPTS.json');assert 0<=start<stop<=8
 for t in ts[start:stop]:
  print('\nKEY',t['key_id'],repr(t['normalized']))
  for m in t['messages']:
   print(m['message'],'metadata c0=',m['metadata_c0'],'r0=',m['metadata_r0'],'a0=',m['a0'])
   print('H15|BODY (together exact retained FULL plaintext diagnostics):\n'+m['HEADER15']+'|'+m['BODY'])
   print('ACCEPTED_PREFIX',repr(m['accepted_prefix']),'FIRST_INVALID',json.dumps(m['first_invalid'],ensure_ascii=False),'STATE_UNKNOWN',m['state_unknown_slots'],'BODY_AVAILABLE',m['body_available'])
 print('END COMPLETE KEYS',start,stop)
def mark(out,start,stop):
 ts=load(out/'generated/TRANSCRIPTS.json');assert 0<=start<stop<=8;p=out/'generated/INSPECTION.json';v=load(p)
 v['read_key_ids']=sorted(set(v['read_key_ids'])|{t['key_id'] for t in ts[start:stop]});v['assessment']='All FULL/header15/carried-body/prefix diagnostics for listed keys reached context and were manually read;0 sustained coherent FI/EN. Invalid and STATE_UNKNOWN retained.'
 write(p,v);print('READ_KEYS',len(v['read_key_ids']))
def finalize(out):
 ts=load(out/'generated/TRANSCRIPTS.json');v=load(out/'generated/INSPECTION.json');read_ids=set(v['read_key_ids']);assert read_ids=={t['key_id'] for t in ts}
 rows(out,ts,read_ids);result=load(out/'RESULT.json');result.update(status='NOTHING - all72 halted-prefix diagnostics read;0 coherent',manually_read_keys=8,manually_read_full_diagnostics=72,
  manually_read_header15_diagnostics=72,manually_read_carried_body_diagnostics=72,manually_read_accepted_prefix_diagnostics=72,coherent_passages=0,uninspected_key_ids=[],generated_manifest=manifest(out))
 write(out/'RESULT.json',result)
 note=['# Import and regeneration','',
  'Owned script/INPUTS/RESULT/KEY_TRIAL_ROWS only; generated bulk ignored and pinned by RESULT. Source snapshot exactly equals executed script; raw/LF pins are retained. Root owns integration/docs/Git.','',
  'ONE identity-label83/signed30 multiplicative rule on first8 established starters. c0 metadata;15 header events carry into body. Unsupported residue halts; prefixes (including empty) are not full ordinary reencryption.','',
  'Portable commands:', '']+['- '+s for s in regeneration()]+['','Only mark a reading range after its actual outputs were read; do not auto-credit regeneration.','',
  'Pinned old core is loaded only as seven guarded pure functions and four constants, never its main/CLI. No post-Eye source changes; experiment snapshot remains exact. ASCII source strings use Unicode escapes. Script has exactly one EOF newline. No scorer/null/fitting or private input.']
 (out/'IMPORT_NOTE.md').write_text('\n'.join(note)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({k:result[k] for k in ('status','new_literal_family_key_pairs','manually_read_keys','manually_read_full_diagnostics','coherent_passages')},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT_DEFAULT);ap.add_argument('--core',type=Path,default=CORE_DEFAULT);ap.add_argument('--out',type=Path,default=OUT_DEFAULT)
 ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=8);args=ap.parse_args()
 if args.stage=='prepare':prepare(args.root,args.out,args.core)
 elif args.stage=='run':run(args.root,args.out,args.core)
 elif args.stage=='read':read(args.out,args.start,args.stop)
 elif args.stage=='mark':mark(args.out,args.start,args.stop)
 else:finalize(args.out)
