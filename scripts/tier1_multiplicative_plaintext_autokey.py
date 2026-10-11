"""Eight-key, one-rule Tier1 multiplicative plaintext F83 autokey trial."""
from __future__ import annotations
import argparse, ast, hashlib, json
from collections import Counter, deque
from pathlib import Path

ROOT_DEFAULT=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
OUT_DEFAULT=Path(__file__).resolve().parents[1]/'results/tier1_multiplicative_plaintext_autokey_20261011'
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
METHOD=dict(family='KEYWORD_MULTIPLICATIVE_PLAINTEXT_F83',independent_keywords=1,settings_per_key=1,
 D='Pinned numeric_mixed83(normalized keyword); R=inverse(D).',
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
 s=b.decode('utf-8-sig');tree=ast.parse(s);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'alphabet','invert'}]
 assert {n.name for n in nodes}=={'alphabet','invert'}
 for n in nodes:
  for sub in ast.walk(n):
   assert not isinstance(sub,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal))
   if isinstance(sub,ast.Call) and isinstance(sub.func,ast.Name):assert sub.func.id not in {'open','eval','exec','__import__','compile','globals','locals','getattr','setattr','Path'}
 ns={};exec(compile(ast.Module(body=nodes,type_ignores=[]),ALPHA+' [guarded pure alphabet/invert only]','exec'),ns)
 return ns,pin(p),{n.name:sha(ast.dump(n,include_attributes=False).encode()) for n in nodes},'\n\n'.join(ast.get_source_segment(s,n) for n in nodes)+'\n'
def config(e,h):
 key=e['normalized'];assert key
 P=list(dict.fromkeys(c for c in key if c in BASE));P+=[c for c in BASE if c not in P]
 D=h['alphabet'](key,'numeric_mixed');R=h['invert'](D);a0=1+sum(map(ord,key))%82
 assert len(P)==30 and set(P)==set(BASE) and len(set(ZS))==len({z%83 for z in ZS})==30
 assert all(z%83 and 1<=a0<83 for z in ZS)
 fp=sha(json.dumps([D,P,a0],ensure_ascii=False,separators=(',',':')).encode())
 return dict(key_id=e['id'],literal=e['literal'],normalized=key,D=D,R=R,P=''.join(P),a0=a0,tuple_sha256=fp)
def transition(r,a,z):
 assert 0<=r<83 and 1<=a<83 and z in ZS
 return (r+a*z)%83,a*pow(2,z,83)%83

def inverse_oracle(a):return next(x for x in range(1,83) if a*x%83==1)
def transition_oracle(r,a,z):
 delta=0
 for _ in range(abs(z)):delta=(delta+(a if z>0 else -a))%83
 factor=1;base=2 if z>0 else inverse_oracle(2)
 for _ in range(abs(z)):factor=factor*base%83
 return (r+delta)%83,a*factor%83

def encode_steps(zs,D,r,a):
 out=[]
 for z in zs:
  r,a=transition(r,a,z);assert a;out.append(D[r])
 return out,(r,a)
def encode_text(text,cfg,r0=None,a0=None):
 if r0 is None:r0=0
 if a0 is None:a0=cfg['a0']
 zs=[ZS[cfg['P'].index(c)] for c in text];out,_=encode_steps(zs,cfg['D'],r0,a0)
 return [cfg['D'][r0]]+out

def decode(cipher,cfg):
 if not cipher:raise ValueError('A metadata c0 is required; empty plaintext is represented by metadata only.')
 D,R,P=cfg['D'],cfg['R'],cfg['P'];r0=R[cipher[0]];r,a=r0,cfg['a0'];by_residue={z%83:(z,P[i]) for i,z in enumerate(ZS)}
 slots=[];prefix=[];first_invalid=None;halted=False;body_state=None
 for t,c in enumerate(cipher[1:]):
  if t==15 and not halted:body_state=(r,a)
  if halted:
   slots.append(dict(wire_index=t+1,plaintext_index=t,status='STATE_UNKNOWN',display=STATE_UNKNOWN,observed_label=c));continue
  now=R[c];v=(now-r)*pow(a,-1,83)%83
  assert v==(now-r)*inverse_oracle(a)%83
  if v not in by_residue:
   first_invalid=dict(wire_index=t+1,plaintext_index=t,header_or_body='header15' if t<15 else 'body',observed_label=c,observed_rank=now,r_before=r,a_before=a,unsupported_residue=v)
   slots.append(dict(**first_invalid,status='INVALID',display=UNKNOWN));halted=True;continue
  z,char=by_residue[v];rn,an=transition(r,a,z);assert (rn,an)==transition_oracle(r,a,z) and rn==now and an
  slots.append(dict(wire_index=t+1,plaintext_index=t,status='ACCEPTED',display=char,z=z,residue=v,r_before=r,a_before=a,r_after=rn,a_after=an));prefix.append(z);r,a=rn,an
 shown=''.join(s['display'] for s in slots);assert len(shown)==len(cipher)-1
 prefix_cipher,_=encode_steps(prefix,D,r0,cfg['a0']);assert [cipher[0]]+prefix_cipher==cipher[:len(prefix)+1]
 full_valid=not halted and bool(slots);full_check=None
 if full_valid:full_check=encode_text(shown,cfg,r0)==cipher;assert full_check
 body_slots=slots[15:];body_available=body_state is not None;body_valid=body_available and bool(body_slots) and all(s['status']=='ACCEPTED' for s in body_slots)
 body_check=None;body_prefix_check=None;body_prefix_count=0
 if body_available:
  body_prefix=[]
  for s in body_slots:
   if s['status']!='ACCEPTED':break
   body_prefix.append(s['z'])
  bwire,_=encode_steps(body_prefix,D,*body_state);body_prefix_check=bwire==cipher[16:16+len(body_prefix)];assert body_prefix_check;body_prefix_count=len(body_prefix)
  if body_valid:
   bzs=[ZS[P.index(c)] for c in shown[15:]];bwire,_=encode_steps(bzs,D,*body_state);body_check=bwire==cipher[16:];assert body_check
 return dict(metadata_c0=cipher[0],metadata_r0=r0,a0=cfg['a0'],FULL=shown,HEADER15=shown[:15],BODY=shown[15:],plaintext_slots=len(slots),body_slots=max(0,len(slots)-15),
  accepted_prefix=''.join(s['display'] for s in slots if s['status']=='ACCEPTED'),accepted_prefix_slots=len(prefix),accepted_prefix_numeric_reencrypted=True,
  empty_accepted_prefix=len(prefix)==0,first_invalid=first_invalid,state_halted=halted,invalid_events=int(halted),state_unknown_slots=sum(s['status']=='STATE_UNKNOWN' for s in slots),
  accepted_slots=sum(s['status']=='ACCEPTED' for s in slots),body_accepted_slots=sum(s['status']=='ACCEPTED' for s in body_slots),body_invalid_events=sum(s['status']=='INVALID' for s in body_slots),
  body_state_unknown_slots=sum(s['status']=='STATE_UNKNOWN' for s in body_slots),body_available=body_available,body_entry_state=body_state,
  ordinary_full_valid=full_valid,ordinary_full_reencrypted=full_check,ordinary_body_valid=body_valid,ordinary_carried_body_reencrypted=body_check,
  body_accepted_prefix_numeric_check=body_prefix_check,body_accepted_prefix_slots=body_prefix_count,slots=slots)

def fixtures(configs):
 counts=Counter();assert len(BASE)==len(set(BASE))==30 and BASE[26]==' ' and len(ZS)==30
 assert [z%83 for z in ZS]==list(range(1,16))+list(range(68,83))
 texts=['NOITA JA SAMPO \u00c5\u00c4\u00d6 RETURN HOME','THE EYES RETURN TO THE NORTH',BASE,'AAAA   \u00c4\u00d6\u00c5\u00c4\u00d6\u00c5 HOME AND SPACE','']
 for a in range(1,83):
  assert pow(a,-1,83)==inverse_oracle(a)
  for z in ZS:
   for r in (0,1,82):
    rn,an=transition(r,a,z);assert (rn,an)==transition_oracle(r,a,z) and rn!=r and an
    assert (rn-r)*inverse_oracle(a)%83==z%83;counts['independent_transition_inverse_oracles']+=1
  for r in range(83):
   r1,a1=transition(r,a,3);r2,a2=transition(r1,a1,10)
   assert r2==r and r1!=r and r2!=r1 and a2;counts['ABA_plus3_plus10_all_states']+=1
 for cfg in configs:
  for r0 in (0,17,82):
   for text in texts:
    c=encode_text(text,cfg,r0);d=decode(c,cfg);assert d['FULL']==text and d['first_invalid'] is None and d['state_unknown_slots']==0
    assert all(x!=y for x,y in zip(c,c[1:]));assert encode_text(text,cfg,r0)==c
    if text:assert d['ordinary_full_reencrypted']
    else:assert d['ordinary_full_reencrypted'] is None and d['accepted_prefix_numeric_reencrypted'] and d['empty_accepted_prefix']
    if len(text)>15:assert d['ordinary_carried_body_reencrypted'];counts['known_carried_body_roundtrips']+=1
    counts['known_full_or_empty_roundtrips']+=1
  sample='NOITA JA SAMPO RETURN HOME';assert encode_text(sample,cfg)==encode_text(sample,cfg)
  assert encode_text('NOITA JA SAMPO',cfg)[:9]==encode_text('NOITA JA LOUHI',cfg)[:9];counts['shared_prefix_reset']+=1
  action=[1,3,10,-15,15,-1,2,8,-9,4]
  for alpha in range(1,83):
   for seed_r,seed_a,beta in ((0,cfg['a0'],19),(17,1,0),(82,82,82)):
    c1,_=encode_steps(action,cfg['D'],seed_r,seed_a);c2,_=encode_steps(action,cfg['D'],(alpha*seed_r+beta)%83,alpha*seed_a%83)
    assert [cfg['D'][(alpha*cfg['R'][c]+beta)%83] for c in c1]==c2;counts['conditional_affine_isomorph_controls']+=1
  # Unsupported events halt; none advances the state or supplies an invented letter.
  for bad in (0,16,67):
   r0=17;a=cfg['a0'];badlabel=cfg['D'][(r0+a*bad)%83];wire=[cfg['D'][r0],badlabel,cfg['D'][(r0+a*(bad+1))%83]]
   d=decode(wire,cfg);assert d['first_invalid']['unsupported_residue']==bad and d['FULL']==UNKNOWN+STATE_UNKNOWN
   assert d['accepted_prefix_slots']==0 and d['invalid_events']==1 and d['state_unknown_slots']==1 and d['body_available'] is False and d['ordinary_full_reencrypted'] is None
   assert d['first_invalid']['r_before']==r0 and d['first_invalid']['a_before']==a;counts['unsupported_halt_controls']+=1
  # Known15 accepted header events carry state; illegal body event is not a full/body check.
  prefix='NOITA JA SAMPO ABCDE'[:15];wire=encode_text(prefix,cfg);zs=[ZS[cfg['P'].index(c)] for c in prefix];_,(r,a)=encode_steps(zs,cfg['D'],0,cfg['a0'])
  wire += [cfg['D'][(r+a*16)%83],cfg['D'][(r+a*17)%83]];d=decode(wire,cfg)
  assert d['body_available'] and d['BODY']==UNKNOWN+STATE_UNKNOWN and d['body_invalid_events']==1 and d['ordinary_carried_body_reencrypted'] is None;counts['body_halt_controls']+=1
  # Failure at final header event makes the body unavailable without resetting.
  prefix=prefix[:14];wire=encode_text(prefix,cfg);zs=[ZS[cfg['P'].index(c)] for c in prefix];_,(r,a)=encode_steps(zs,cfg['D'],0,cfg['a0'])
  wire += [cfg['D'][(r+a*67)%83],cfg['D'][(r+a*68)%83]];d=decode(wire,cfg)
  assert not d['body_available'] and d['HEADER15'][-1]==UNKNOWN and d['BODY']==STATE_UNKNOWN;counts['header_halt_body_unavailable_controls']+=1
 # Optional tiny supplied-action reachability fixture, without Eye input or a statistical claim.
 seen={(0,1)};q=deque(seen)
 while q:
  r,a=q.popleft()
  for z in (1,2):
   nxt=transition(r,a,z)
   if nxt not in seen:seen.add(nxt);q.append(nxt)
 assert {r for r,a in seen}==set(range(83))
 return dict(status='PASS',before_Eye_access=True,counts=dict(counts),tiny_synthetic_reachability=dict(initial_state=[0,1],actions=[1,2],reachable_states=len(seen),reachable_label_ranks=83),
  no_adjacent_repeat_proof='a is nonzero and every permitted z is nonzero in F83, so a*z is nonzero. Multiplication by2**z preserves nonzero a.',
  ABA_scope='For any r in F83 and a in F83*, z=+3 then+10 gives rank changes3*a and10*8*a, summing83*a=0. Initial/final ranks agree, middle differs; multiplier need not return.',
  isomorph_scope='With common P/actions, r2=alpha*r1+beta and a2=alpha*a1 for nonzero alpha persist under every transition; D2 o affine o inverse(D1) is a fixed label bijection. Not actual plaintext equality or unrelated-state universality.',
  empty_prefix_is_not_full_validation=True,known_key_controls_not_unknown_key_recovery=True,no_blinding_claim=True)

def regeneration():
 base='python -X utf8 scripts/tier1_multiplicative_plaintext_autokey.py --root <root-repository> --out <geometry-worktree>/results/tier1_multiplicative_plaintext_autokey_20261011'
 return [base+' --stage prepare',base+' --stage run',base+' --stage read --start <a> --stop <b>; ranges [0,2),[2,4),[4,6),[6,8).',
  'Only after reading each range: '+base+' --stage mark --start <a> --stop <b>',base+' --stage finalize']
def prepare(root,out):
 h,hpin,apins,snapshot=helpers(root);raw=(root/PACKET).read_bytes();assert len(raw)==765762 and sha(raw)==PACKET_SHA
 entries=json.loads(raw)['keys'][:8];assert [e['id'] for e in entries]==[f'K{i:04d}' for i in range(1,9)]
 cfgs=[config(e,h) for e in entries];assert len({c['tuple_sha256'] for c in cfgs})==8
 docs={r:pin(root/r) for r in DOCS};ledger=(root/'notes/IDEAS.md').read_text(encoding='utf-8-sig');research=load(root/'data/research-map.json')
 assert 'multiplicative plaintext autokey' in ledger.lower()
 checks=fixtures(cfgs);gen=out/'generated';write(gen/'SOURCE_PREFLIGHT.json',dict(entries=entries,initial_configs=cfgs,distinct_tuples=8,aliases=0,capacity_skips=0,fixtures=checks,
  duplicate_check='No exact completed multiplicative plaintext-driven multiplier rule in ledger/map. The queued entry is the task; old stationary two-coordinate/additive or lagged-mask models have different transitions.'))
 (gen/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes());(gen/'HELPER_AST_SNAPSHOT.py').write_text(snapshot,encoding='utf-8',newline='\n')
 write(gen/'INSPECTION.json',dict(read_key_ids=[],coherent_passages=0,assessment='Not read yet.'))
 write(out/'INPUTS.json',dict(date='2026-10-11',tier=1,owned_paths=['scripts/tier1_multiplicative_plaintext_autokey.py','results/tier1_multiplicative_plaintext_autokey_20261011/**'],
  exact_read_allowlist=DOCS+[ALPHA,PACKET,EYES],docs=docs,helper_pin=hpin,guarded_AST_sha256=apins,packet=pin(root/PACKET),execution_source=pin(Path(__file__)),
  initial_tuple_manifest=pin(gen/'SOURCE_PREFLIGHT.json'),method_declared_before_Eyes=METHOD,pre_Eye_fixtures=checks,Eye_input_opened=False,
  pre_Eye_source_corrections=[],post_Eye_source_corrections=[],dependencies=['Python3 standard library; modular inverse pow supported'],random_seeds=[],regeneration=regeneration()))
 print(json.dumps(dict(pre_Eye_fixtures=checks,keys=8,rules_per_key=1,distinct_tuples=8,Eye_input_opened=False),ensure_ascii=False))
def prepared(root,out):
 inp=load(out/'INPUTS.json');assert pin(Path(__file__))['sha256']==inp['execution_source']['sha256'] and (out/'generated/EXECUTED_SOURCE.py').read_bytes()==Path(__file__).read_bytes()
 assert pin(root/ALPHA)['sha256']==inp['helper_pin']['sha256'];assert pin(root/PACKET)['sha256']==inp['packet']['sha256'];assert pin(out/'generated/SOURCE_PREFLIGHT.json')['sha256']==inp['initial_tuple_manifest']['sha256']
 return inp,load(out/'generated/SOURCE_PREFLIGHT.json')
def rows(out,ts,read_ids):
 lines=['# Multiplicative plaintext F83 autokey:8 literal starter rows','',
  'One independently supplied word and ONE fixed rule. c0 is metadata;15 accepted header events carry state. Unsupported residue halts; prefix checks are not full ordinary re-encryption.','',
  '| ID | Literal word | Expected / test | Accepted / invalid / STATE_UNKNOWN slots | Full/body ordinary checks | FULL/header/body diagnostics read | Result |',
  '| --- | --- | --- | ---: | ---: | ---: | --- |']
 for t in ts:
  ms=t['messages'];accepted=sum(m['accepted_slots'] for m in ms);invalid=sum(m['invalid_events'] for m in ms);unknown=sum(m['state_unknown_slots'] for m in ms)
  full=sum(bool(m['ordinary_full_reencrypted']) for m in ms);body=sum(bool(m['ordinary_carried_body_reencrypted']) for m in ms);read=t['key_id'] in read_ids
  lines.append(f'| {t["key_id"]} | {t["literal"]} | Coherent FI/EN and exact ordinary reencryption; fixed signed30 multiplicative update | {accepted}/{invalid}/{unknown} | {full}/{body} | '+('9/9/9' if read else '0/0/0')+' | '+('NOTHING: inspected,0 coherent' if read else 'UNCLEAR: unread')+' |')
 lines+=['','8 distinct new literal family/key pairs;0 aliases/capacity skips. No other cipher, initial state, sign, alphabet, frame, score, null or fitted keyword tested.','',
  'U+FFFD is the unsupported event; U+25A1 is every subsequent STATE_UNKNOWN slot. Candidate accepted prefixes, first invalid wire indices and exact status vectors remain in ignored generated/TRANSCRIPTS.json. Full/header15/body boundaries preserve all events, excluding metadata only.','',
  'Negative result only for the8 declared supplied keys/rule; no family exclusion, fresh holdout, actual plaintext-equality, authored-Noita, flatness or mod101 claim.']
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
def manifest(out):
 return {'generated/'+n:pin(out/'generated'/n) for n in ['SOURCE_PREFLIGHT.json','EXECUTED_SOURCE.py','HELPER_AST_SNAPSHOT.py','TRANSCRIPTS.json','COUNTS.json','INSPECTION.json']}
def run(root,out):
 inp,pre=prepared(root,out);assert fixtures(pre['initial_configs'])['status']=='PASS'
 raw=(root/EYES).read_bytes();assert len(raw)==834847 and sha(raw)==EYES_SHA;messages=json.loads(raw)['messages'];assert len(messages)==9
 names=list(messages);ciphers=[messages[n]['values'] for n in names]
 assert set(c for cs in ciphers for c in cs)==set(range(83)) and all(all(isinstance(c,int) and 0<=c<83 for c in cs) for cs in ciphers)
 assert all(all(x!=y for x,y in zip(cs,cs[1:])) for cs in ciphers)
 ts=[];counts=[]
 for cfg in pre['initial_configs']:
  ms=[dict(message=n,**decode(cs,cfg)) for n,cs in zip(names,ciphers)]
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
  coherent_passages=0,uninspected_key_ids=[t['key_id'] for t in ts],execution_source=inp['execution_source'],Eye_receipt=pin(root/EYES),method=METHOD,fixtures=inp['pre_Eye_fixtures'],
  generated_manifest=manifest(out),regeneration=regeneration(),limitations=['All nine public messages exposed; no fresh holdout or blinding.',
   'Unsupported residue halts without a transition. Later state is unavailable, not guessed or reset.',
   'Accepted-prefix checks including empty prefixes are not ordinary complete-message or body validation.',
   'Conditional affine-isomorphism premises only; no actual equal-plaintext, flatness, mod101 or Noita-authorship proof.',
   'Single finite8-key rule test only; not a broader multiplicative/autokey family exclusion.'])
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
  'ONE numeric-mixed83/signed30 multiplicative rule on first8 established starters. c0 metadata;15 header events carry into body. Unsupported residue halts; prefixes (including empty) are not full ordinary reencryption.','',
  'Portable commands:', '']+['- '+s for s in regeneration()]+['','Only mark a reading range after its actual outputs were read; do not auto-credit regeneration.','',
  'No post-Eye source changes; experiment snapshot remains exact. ASCII source strings use Unicode escapes. Script has exactly one EOF newline. No scorer/null/fitting or private input.']
 (out/'IMPORT_NOTE.md').write_text('\n'.join(note)+'\n',encoding='utf-8',newline='\n')
 print(json.dumps({k:result[k] for k in ('status','new_literal_family_key_pairs','manually_read_keys','manually_read_full_diagnostics','coherent_passages')},ensure_ascii=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--root',type=Path,default=ROOT_DEFAULT);ap.add_argument('--out',type=Path,default=OUT_DEFAULT)
 ap.add_argument('--stage',choices=['prepare','run','read','mark','finalize'],required=True);ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=8);args=ap.parse_args()
 if args.stage=='prepare':prepare(args.root,args.out)
 elif args.stage=='run':run(args.root,args.out)
 elif args.stage=='read':read(args.out,args.start,args.stop)
 elif args.stage=='mark':mark(args.out,args.start,args.stop)
 else:finalize(args.out)
