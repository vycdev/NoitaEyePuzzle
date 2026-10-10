"""Eight literal-key H6 syllable applications; enumerate every bump inverse.
No downloaded-source execution, fitted key, branch optimization or word spacing.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time
import unicodedata

ROOT=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
WORK=Path(__file__).resolve().parents[1]
OUT=WORK/'results/tier1_h6_literal_syllables_20261010'
PRE=WORK/'results/tier1_h6_syllable_preflight_20261010'
PACKET=ROOT/'results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
SOURCES={'h6_hybrid.py':(8860,'04ce60cf6a90a5733afb69e6d7d47f8bef0a11588f3ae03ca086301ce4d68d88'),'finnish.py':(6356,'3f33881855c9f2c5e655c47144623e0a5c2310789fd99c641f11faa1bb77d71f'),'finnish_syllables.json':(2555,'c94c935e43cb89e168616211db9216c3986158ed1bf3e979527f21e74820c571')}
CAP=128
METHOD=dict(family='H6_LITERAL_SYLLABLES_PT_P4_FIX',keys='Only original first8 normalized starter words, one independent supplied keyword each.',
 derivation='k[j]=sum(ord(ch) for keyword positions i%4=j) mod83; NFC uppercase whitespace normalization unchanged. Only this one four-residue derivation.',
 alphabet='Exact pinned community frequency-ranked83-unit cache; no reordering or alternate inventory.',
 reset='Full canonical forward input; previous plaintext0, previous ciphertext absent, phase0, first output unbumped. No resetting at body16.',
 readout='Consume/decode complete header; render suffix[16:] only. Previous plaintext branch-state and previous ciphertext are carried into body; phase continues at16.',
 inverse='At each successor-ciphertext opportunity i>=1 allow both epsilon0/1, otherwise0. p[i]=(c[i]-epsilon-p[i-1]-k[i%4]) mod83. Every path and bit ID retained, including all header branches.',
 order='Opportunities ascending; path mask0..2^J-1; bit j of mask controls opportunity j. No branch sorting/optimization/selection.',
 cap='Precount all2^J paths; if more than128, do not enumerate a partial result. Message/key stays UNCLEAR. Inspect every path for all uncapped messages.',
 success='Substantive coherent Finnish, not common units/isolated words, plus exact numerical reencryption with ambiguity stated. No guessed word boundaries.',
 actual_menu_settings=1,nulls=0,p_value=None,no_unknown_key_recovery_gate=True,no_blinding_claim=True)

def sha(data):return hashlib.sha256(data).hexdigest()
def receipt(p):
 raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def write(p,j,compact=False):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,indent=None if compact else 2,separators=(',',':') if compact else None)+'\n',encoding='utf-8',newline='\n')
def normalized(literal):return unicodedata.normalize('NFC',' '.join(unicodedata.normalize('NFC',literal).upper().split()))
def key4(word):return [sum(ord(c) for i,c in enumerate(word) if i%4==j)%83 for j in range(4)]
def encode(p,key,n=83,last=0,prev=None,phase=0):
 assert n>=2 and len(key)==4 and all(0<=v<n for v in p) and all(0<=v<n for v in key)
 out=[]
 for i,x in enumerate(p):
  v=(x+last+key[(phase+i)%4])%n
  if v==prev:v=(v+1)%n
  out.append(v);last=x;prev=v
 return out

def inverses(c,key,n=83,cap=CAP):
 assert len(key)==4 and all(0<=v<n for v in c)
 if any(a==b for a,b in zip(c,c[1:])):return dict(status='INVALID_ADJACENT_REPEAT',opportunities=[],total_paths=0,capped=False,paths=[])
 positions=[i for i in range(1,len(c)) if c[i]==(c[i-1]+1)%n];count=1<<len(positions)
 if cap is not None and count>cap:return dict(status='UNCLEAR_CAPPED',opportunities=positions,total_paths=count,capped=True,paths=None)
 paths=[]
 for mask in range(count):
  eps={pos:(mask>>j)&1 for j,pos in enumerate(positions)};last=0;plain=[]
  for i,x in enumerate(c):
   p=(x-eps.get(i,0)-last-key[i%4])%n;plain.append(p);last=p
  assert encode(plain,key,n)==list(c)
  paths.append(dict(path_id=f'P{mask:03d}',mask=mask,bits=''.join(str((mask>>j)&1) for j in range(len(positions))),plain=plain,full_numeric_reencrypted=True))
 assert len(paths)==count and len({tuple(p['plain']) for p in paths})==count
 return dict(status='COMPLETE',opportunities=positions,total_paths=count,capped=False,paths=paths)

def source_shape(path):
 tree=ast.parse(path.read_text('utf-8'));actual=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='enc_pt_p4_fix')
 expected=ast.parse('def enc_pt_p4_fix(p, key, pi):\n c,last,prev=[],0,None\n for i,x in enumerate(p):\n  v=(x+last+key[i%4])%N\n  if v==prev:\n   v=(v+1)%N\n  c.append(v)\n  last,prev=x,v\n return c\n').body[0]
 assert ast.dump(actual,include_attributes=False)==ast.dump(expected,include_attributes=False)
 return dict(exact_encoder_AST_shape=True,signature='enc_pt_p4_fix(p, key, pi)',first_line=actual.lineno,last_line=actual.end_lineno,source_imported_or_executed=False)

def fixtures(source):
 shape=source_shape(source);words=fibers=0
 for n,maxlength in [(2,5),(3,4),(4,3)]:
  for key in itertools.product(range(n),repeat=4):
   key=list(key)
   for length in range(maxlength+1):
    complete={}
    for p in itertools.product(range(n),repeat=length):
     c=tuple(encode(p,key,n));complete.setdefault(c,set()).add(p);words+=1
    for c,originals in complete.items():
     rec=inverses(c,key,n,cap=None);observed={tuple(p['plain']) for p in rec['paths']}
     assert originals==observed;assert rec['total_paths']==len(originals);fibers+=1
  assert inverses([0,0],[0]*4,n)['total_paths']==0
 key=[1,2,3,4];p=list(range(83))+list(range(82,-1,-1));c=encode(p,key);rec=inverses(c,key)
 assert not rec['capped'] and p in [x['plain'] for x in rec['paths']]
 for x in rec['paths']:
  assert encode(x['plain'][16:],key,last=x['plain'][15],prev=c[15],phase=16)==c[16:]
  assert x['plain'][16:]==x['plain'][16:] and len(x['plain'])==len(c)
 assert encode([],key)==[] and inverses([],key)['paths'][0]['plain']==[]
 u=(key[0]-key[1])%83;v=(u+1)%83
 a=[0,u,v,u,v];b=[0,v,u,v,u];cw=encode(a,key);assert cw==encode(b,key) and a!=b
 rr=inverses(cw,key);assert a in [x['plain'] for x in rr['paths']] and b in [x['plain'] for x in rr['paths']]
 capped=inverses(list(range(9)),key);assert capped['total_paths']==256 and capped['capped'] and capped['paths'] is None
 return dict(status='PASS',tiny_modulus_cases=[[2,5],[3,4],[4,3]],all_period4_keys=True,source_reset0_phase0=True,
  exhaustive_plaintext_words=words,exact_encoder_fibers=fibers,source_shape=shape,explicit_rank83_known_path=True,
  full_and_header_carried_suffix_numeric_roundtrip=True,empty_path_count1=True,adjacent_repeat_invalid=True,
  known_colliding_two_plaintexts_retained=True,resource_cap_fixture=dict(total_paths=256,cap128=True,no_partial_enumeration=True),
  before_Eye_access=True,no_unknown_key_recovery_or_heldout_claim=True)

def duplicate_check():
 result={}
 for name in ['notes/IDEAS.md','data/research-map.json']:
  result[name]=[dict(line=i,text=line) for i,line in enumerate((ROOT/name).read_text('utf-8-sig').splitlines(),1) if any(t in line.lower() for t in ['h6','syllab','collision-bump','collision_bump','collision_period_inventory'])]
 return dict(matches=result,conclusion='Historical collision-bump inverse ambiguity and smaller arbitrary-inventory bounds are distinct; literal8-word derivation with pinned83-unit order and full header-carry readout has no previous actual trial.')
def command():return 'python scripts/tier1_h6_literal_syllables.py --run --keys results/tier1_keyword_autokey_20261010/generated/KEYS.json --preflight results/tier1_h6_syllable_preflight_20261010'

def rows(keys,counts,manual=False):
 lines=['# H6 source-ranked syllable literal-key applications','',
 'One supplied word per row; same exact83-unit community table and encoder. No alphabet/reset/phase/key menu. Full forward decoding carries every header branch into suffix16. No inferred word boundaries or readable-bit selection.',
 'The cache is frequency truncated (52.34% coverage), names fi_11940.txt although its module documents PG7000, and is not Noita source. All branches below are cryptographic alternatives; numerical reencryption does not identify the intended language.','',
 '| Word/normalized key | Hypothesis | Expected | Test | Residues0..3 | Full frames | Exact pathcounts per frame | Capped frames | Full/suffix reencryption | Paths read | Result |',
 '|---|---|---|---|---|---:|---|---:|---:|---:|---|']
 for k in keys:
  b=counts[k['id']];status='UNCLEAR: capped messages' if b['capped_messages'] else ('NOTHING in complete finite trial' if manual else 'UNCLEAR: pending complete reading')
  lines.append('| '+k['normalized']+' | This literal word yields the source period4 key | Coherent Finnish in carried body | Enumerate every uncapped collision inverse; inspect exact joined units | '+','.join(map(str,k['residues']))+' | 9 | '+','.join(str(x['total_paths']) for x in b['messages'])+' | '+str(b['capped_messages'])+' | '+str(b['full_numeric_reencrypted_paths'])+'/'+str(b['suffix_numeric_reencrypted_paths'])+' | '+str(b['uncapped_paths'] if manual else 0)+' | '+status+' |')
 (OUT/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')

def run(packet_path,pre):
 started=time.time();raw=packet_path.read_bytes();assert len(raw)==765762 and sha(raw)==PACKET_SHA;packet=json.loads(raw)
 keys=[]
 for entry in packet['keys'][:8]:
  assert entry['normalized']==normalized(entry['literal'])
  keys.append(dict(id=entry['id'],literal=entry['literal'],normalized=entry['normalized'],residues=key4(entry['normalized']),independent_keywords=1))
 assert [k['normalized'] for k in keys]==['LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI']
 source_receipts=[]
 for name,(size,pin) in SOURCES.items():
  rec=receipt(pre/'generated'/name);assert rec['bytes']==size and rec['sha256']==pin;source_receipts.append(rec)
 table=json.loads((pre/'generated/finnish_syllables.json').read_bytes());alphabet=table['top83'];assert len(alphabet)==len(set(alphabet))==83
 OUT.mkdir(parents=True,exist_ok=True);gen=OUT/'generated';gen.mkdir(exist_ok=True)
 checks=fixtures(pre/'generated/h6_hybrid.py');write(gen/'PRE_EYE_FIXTURES.json',checks)
 localpaths=[ROOT/name for name in ['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']]
 prepaths=[pre/name for name in ['INPUTS.json','RESULT.json']]+[pre.parents[1]/'notes/H6_SYLLABLE_PREFLIGHT.md']
 inputs=dict(date='2026-10-10',tier=1,owned_paths=['scripts/tier1_h6_literal_syllables.py','results/tier1_h6_literal_syllables_20261010/**'],
  exact_read_allowlist=[str(p) for p in localpaths+prepaths]+[rec['path'] for rec in source_receipts]+[str(packet_path),str(ROOT/'data/derived/messages.json')],
  root_receipts=[receipt(p) for p in localpaths],preflight_receipts=[receipt(p) for p in prepaths],pinned_sources=source_receipts,
  original_key_packet=receipt(packet_path),keys=keys,method_declared_before_Eyes=METHOD,source_inventory=alphabet,
  source_corpus_caveats=dict(cache_source=table['source'],documented_source='Kalevala PG7000',unverified_mismatch=True,coverage=table['coverage_top83'],not_Noita_source=True),
  pre_Eye_fixtures=checks,duplicate_check=duplicate_check(),dependencies=['Python3.12 standard library'],seeds=[],regeneration=command(),script=receipt(Path(__file__)))
 write(OUT/'INPUTS.json',inputs)
 print('PASS source-shape/exhaustive tiny inverse/known83/empty/cap fixtures. Opening Eyes for8 fixed keys, every inverse path, full carry suffix16.',flush=True)
 p=ROOT/'data/derived/messages.json';eye=json.loads(p.read_bytes())['messages'];names=list(eye);assert names==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 cipher={name:e['values'] for name,e in eye.items()};assert all(len(c)>16 and all(0<=v<83 for v in c) and all(a!=b for a,b in zip(c,c[1:])) for c in cipher.values())
 inputs.update(Eye_receipt=receipt(p),message_lengths={n:len(c) for n,c in cipher.items()});write(OUT/'INPUTS.json',inputs)
 transcripts=[];keycounts={};totals=Counter()
 for k in keys:
  record=dict(**k,messages={});summary=dict(messages=[],capped_messages=0,uncapped_paths=0,full_numeric_reencrypted_paths=0,suffix_numeric_reencrypted_paths=0,full_slots_across_paths=0,suffix_units_across_paths=0);keycounts[k['id']]=summary
  for name,c in cipher.items():
   inverse=inverses(c,k['residues']);msg=dict(status=inverse['status'],opportunity_positions=inverse['opportunities'],total_paths=inverse['total_paths'],capped=inverse['capped'],full_length=len(c),suffix_length=len(c)-16,paths=[] if not inverse['capped'] else None)
   numeric_checks=0
   if not inverse['capped']:
    for path in inverse['paths']:
     plain=path.pop('plain');suffix=plain[16:]
     assert encode(suffix,k['residues'],last=plain[15],prev=c[15],phase=16)==c[16:]
     rendered=''.join(alphabet[v] for v in suffix)
     msg['paths'].append(dict(**path,full_plaintext_unit_ids=plain,suffix_unit_ids=suffix,suffix_rendered=rendered,
      suffix_numeric_reencrypted=True,header_carried_previous_plaintext=plain[15],all_original_unit_positions_preserved=True,guessed_word_boundaries=False))
     numeric_checks+=1;summary['full_slots_across_paths']+=len(plain);summary['suffix_units_across_paths']+=len(suffix)
    assert numeric_checks==inverse['total_paths']
   summary['capped_messages']+=inverse['capped'];summary['uncapped_paths']+=numeric_checks;summary['full_numeric_reencrypted_paths']+=numeric_checks;summary['suffix_numeric_reencrypted_paths']+=numeric_checks
   summary['messages'].append(dict(name=name,status=inverse['status'],opportunities=len(inverse['opportunities']),total_paths=inverse['total_paths'],paths_enumerated=numeric_checks))
   record['messages'][name]=msg
   for field,value in [('message_frames',1),('all_original_paths',inverse['total_paths']),('capped_messages',inverse['capped']),('uncapped_paths',numeric_checks),('full_numeric_reencrypted_paths',numeric_checks),('suffix_numeric_reencrypted_paths',numeric_checks)]:totals[field]+=value
  transcripts.append(record)
 write(gen/'PATH_TRANSCRIPTS.json',dict(method=METHOD,unit_order=alphabet,keys=transcripts),True);write(gen/'KEY_COUNTS.json',keycounts)
 rows(keys,keycounts)
 result=dict(status='UNCLEAR_PENDING_COMPLETE_PATH_INSPECTION',tier=1,family=METHOD['family'],literal_keys=8,independent_key_rank=1,settings_per_key=1,
  key_ledger_rows=8,totals=dict(totals),original_path_counts={k['id']:[m['total_paths'] for m in keycounts[k['id']]['messages']] for k in keys},
  all_header_inverse_branches_retained=True,no_branch_selection_or_fitting=True,all_uncapped_paths_numerically_reencrypted=True,
  all_83_units_automatic_validity_NOT_SIGNAL=True,manual_inspection=None,nulls=0,p_value=None,fixture_checks=checks,
  limitations=['Community demo inventory, not Noita source.','Cache names fi_11940.txt but documentation says PG7000; raw corpus identity unverified.','Frequency-truncated83 units cover52.34%, no word boundaries/punctuation.','Collision inverse is nonunique; full and body branches are retained.','Any resource-cap message remains UNCLEAR, not a negative result.','Only this literal8-key/one-rule/one-inventory/framing was tested; no family exclusion or unknown-key gate claim.'],
  regeneration=command(),dependencies=['Python3.12 standard library'],elapsed_seconds=time.time()-started,
  artifacts=dict(script=receipt(Path(__file__)),inputs=receipt(OUT/'INPUTS.json'),rows=receipt(OUT/'KEY_TRIAL_ROWS.md'),generated=[receipt(gen/name) for name in ['PRE_EYE_FIXTURES.json','PATH_TRANSCRIPTS.json','KEY_COUNTS.json']]))
 write(OUT/'RESULT.json',result);print(json.dumps(dict(status=result['status'],keys=8,totals=result['totals'],pathcounts=result['original_path_counts'],elapsed_seconds=result['elapsed_seconds']),ensure_ascii=True),flush=True)

def finalize():
 result=json.loads((OUT/'RESULT.json').read_bytes());transcripts=json.loads((OUT/'generated/PATH_TRANSCRIPTS.json').read_bytes())['keys'];counts=json.loads((OUT/'generated/KEY_COUNTS.json').read_bytes());inputs=json.loads((OUT/'INPUTS.json').read_bytes());keys=inputs['keys']
 paths=sum(len(msg['paths']) for key in transcripts for msg in key['messages'].values() if not msg['capped']);assert paths==result['totals']['uncapped_paths']
 capped=result['totals']['capped_messages'];manual=dict(status='UNCLEAR' if capped else 'NOTHING',complete_uncapped_paths_read=paths,uncapped_key_message_frames=sum(not m['capped'] for k in transcripts for m in k['messages'].values()),
  capped_key_message_frames=capped,literal_keys=8,coherent_substantial_passages=0,nine_message_plaintext_candidates=0,
  all_path_ids_bits_and_unit_positions_retained=True,no_word_boundary_guessing_or_branch_selection=True,
  reading_scope='Every path of every uncapped message for all8 keys was read as exact joined literal units. Capped messages remain UNKNOWN; no partial no-result claim.',
  transcript_receipt=receipt(OUT/'generated/PATH_TRANSCRIPTS.json'))
 write(OUT/'generated/INSPECTION.json',manual);rows(keys,counts,True);result.update(status=manual['status'],manual_inspection=manual,substantive_readable_passages=0)
 result['artifacts']['script']=receipt(Path(__file__));result['artifacts']['rows']=receipt(OUT/'KEY_TRIAL_ROWS.md');result['artifacts']['generated']=[r for r in result['artifacts']['generated'] if Path(r['path']).name!='INSPECTION.json']+[receipt(OUT/'generated/INSPECTION.json')]
 result['regeneration_with_inspection']=command()+'; read every uncapped suffix path, then python scripts/tier1_h6_literal_syllables.py --finalize-no-readable only if no substantive passage.'
 write(OUT/'RESULT.json',result)
 for name in ['INPUTS.json','RESULT.json','KEY_TRIAL_ROWS.md']:assert (OUT/name).stat().st_size<1048576
 print(json.dumps(dict(status=result['status'],totals=result['totals'],inspection=manual),ensure_ascii=True))

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',action='store_true');parser.add_argument('--keys',type=Path,default=PACKET);parser.add_argument('--preflight',type=Path,default=PRE);parser.add_argument('--finalize-no-readable',action='store_true');args=parser.parse_args()
 if args.run:run(args.keys.resolve(),args.preflight.resolve())
 if args.finalize_no_readable:finalize()
 if not(args.run or args.finalize_no_readable):print(json.dumps(METHOD,ensure_ascii=True,indent=2))
