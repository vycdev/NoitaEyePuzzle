"""One supplied-word RC4-style83-card held-output adaptation, not RC4 decryption.

python scripts/tier1_rc4_hold_deck.py --repo . --stage prepare
python scripts/tier1_rc4_hold_deck.py --repo . --stage run
python scripts/tier1_rc4_hold_deck.py --repo . --stage finalize
Prepare checks controls before Eye access. Finalize requires the manual inspection
record for every full/header/body output; no scoring, key fitting or nulls.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import unicodedata

OUT='results/tier1_rc4_hold_deck_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
SHARED='scripts/tier1_shared_swap_complete82.py'
SHARED_DIR='results/tier1_shared_swap_complete82_20261011'
BASE=''.join(sorted(' '+'ABCDEFGHIJKLMNOPQRSTUVWXYZ'+'abcdefghijklmnopqrstuvwxyz'+'0123456789'+'ÅÄÖåäö'+'. ,:;!?\'-"()/='.replace('. ','.')))
assert len(BASE)==len(set(BASE))==82
STARTERS=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
ROOT_READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',HELPER,PACKET,SHARED,
            SHARED_DIR+'/INPUTS.json',SHARED_DIR+'/RESULT.json',SHARED_DIR+'/IMPORT_NOTE.md']
SOURCE={'url':'https://www.rfc-editor.org/rfc/rfc6229.html','title':'RFC6229: Test Vectors for the Stream Cipher RC4',
        'publication':'May2011','access_date':'2026-10-11','section':'2, 40-bit key0102030405, byte offsets0 and16',
        'control_key_hex':'0102030405','expected_first32_hex':'b2396305f03dc027ccc3524a0a1118a86982944f18fc82d589c403a47a0d0919',
        'scope':'Primary published vector validates our own ordinary256-card KSA+PRGA control. RFC text is not an authored83-card or Noita algorithm; no fetched code executed.'}
METHOD={
 'family':'Our83-card RC4-style KSA plus index-only progressive nonhold swaps and held plaintext-rank emission',
 'independent_keys':1,'keys':'Exactly first8 normalized original lore words, one fixed rule each',
 'K':'Unchanged NFC uppercase NFC whitespace normalization, then UTF8 bytes, byte clock including multibyte characters',
 'initial_D':'Own ordinary RC4 KSA recurrence over83 identity cards: j=0; i=0..82; j=(j+D[i]+K[i%L])%83; swap D[i],D[j]',
 'P82':'Dedup normalized keyword characters belonging to existing Unicode-sorted complete82 BASE, then remaining BASE; all82 characters retained',
 'event':'t begins0. i=1+(t%82). j_residue=(j_residue+i+K[t%L])%82 from initial0. Swap nonhold D[i],D[1+j_residue]. Observe/emit D[r], then swap D[0],D[r]; t increments1',
 'j_indexing':'j stored zero-based0..81, physical index1+j; no double +1 and no card values in any per-event j update',
 'decode':'r=current shuffled position of observed literal label. r1..82 maps P82[r-1]. r0 is None/[UNKNOWN] and performs literal swap0/0; advance same clock',
 'frame':'Full canonical forward only; c0 decoded as first card, not metadata seed; reset same D,j0,t0 at each original message',
 'header':'All first16 events decoded. Body plaintext[16:] and all D/j/t state carry, no header reset',
 'noadj':'Ordinary emission holds previous card at0; next index-only shuffle affects1..82 and ordinary ranks exclude0',
 'isomorphism':'Same key bytes, P82, i/j/t clock and plaintext action sequence; different post-KSA starting left labelings induce corresponding label substitution. Different words/clock states or KSA relabeling not generally covered',
 'success':'Substantive sustained coherent Finnish/English, with ordinary plaintext reencryption; printable output or isolated words not SIGNAL',
 'inspection':'Read ALL8x9 full outputs including headers and UNKNOWN, with explicit carried bodies; no score selection',
 'wire_vs_ordinary':'Exact decoded-rank wire replay includes reserved rank0. Ordinary text proof applies only to all-valid frames/suffixes',
 'scope':'Experimental adaptation only, all nine already exposed; no inferred Noita design, mod101, output flatness, key family exclusion or blind validation',
}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':sha(b),'canonical_LF_sha256':sha(b.replace(b'\r\n',b'\n'))}
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def manifest(out):return [{'path':p.relative_to(out).as_posix(),**pin(p)} for p in sorted((out/'generated').rglob('*')) if p.is_file()]
def guarded(repo):
 p=repo/HELPER;b=p.read_bytes();assert sha(b.replace(b'\r\n',b'\n'))==HELPER_SHA
 tree=ast.parse(b.decode('utf-8-sig'));wanted={'normalize','alphabet','invert'}
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in wanted]
 assert {n.name for n in nodes}==wanted
 env={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+'::pure guarded','exec'),env)
 return env,{'source':HELPER,'pin':pin(p),'definitions':sorted(wanted),'AST_sha256':{n.name:sha(ast.dump(n).encode()) for n in nodes},'whole_module_executed':False,'transitive_reads':False}
def ksa(key,n=83):
 assert key and n>=2
 D=list(range(n));j=0
 for i in range(n):j=(j+D[i]+key[i%len(key)])%n;D[i],D[j]=D[j],D[i]
 return D

def rc4_control(key,count):
 D=ksa(key,256);i=j=0;out=[]
 for _ in range(count):
  i=(i+1)%256;j=(j+D[i])%256;D[i],D[j]=D[j],D[i];out.append(D[(D[i]+D[j])%256])
 return bytes(out)
def state(D):return {'D':D[:],'j':0,'t':0}
def copy(s):return {'D':s['D'][:],'j':s['j'],'t':s['t']}
def shuffle(s,key):
 n=len(s['D']);i=1+s['t']%(n-1);s['j']=(s['j']+i+key[s['t']%len(key)])%(n-1);m=1+s['j']
 s['D'][i],s['D'][m]=s['D'][m],s['D'][i]
def encode_ranks(ranks,start,key):
 s=copy(start);wire=[]
 for r in ranks:
  assert 0<=r<len(s['D']);shuffle(s,key);wire.append(s['D'][r]);s['D'][0],s['D'][r]=s['D'][r],s['D'][0];s['t']+=1
 return wire,s
def encode_text(text,start,key,P):return encode_ranks([P.index(c)+1 for c in text],start,key)
def decode(wire,start,key,P):
 s=copy(start);ranks=[];plain=[];boundary=copy(s) if s['t']==16 else None
 for c in wire:
  shuffle(s,key);r=s['D'].index(c);ranks.append(r);plain.append(P[r-1] if r else None)
  s['D'][0],s['D'][r]=s['D'][r],s['D'][0];s['t']+=1
  if s['t']==16:boundary=copy(s)
 return {'plain':plain,'ranks':ranks,'final':s,'after_header16':boundary}
def render(plain):return ''.join(c if c is not None else '[UNKNOWN]' for c in plain)
def oracle(ranks,start,key):
 cards={i:c for i,c in enumerate(start['D'])};j=start['j'];t=start['t'];n=len(cards);wire=[]
 for r in ranks:
  i=1+t%(n-1);j=(j+i+key[t%len(key)])%(n-1);m=1+j
  cards={p:cards[m if p==i else i if p==m else p] for p in range(n)}
  wire.append(cards[r]);cards={p:cards[r if p==0 else 0 if p==r else p] for p in range(n)};t+=1
 return wire,{'D':[cards[p] for p in range(n)],'j':j,'t':t}
def derive(normal):
 key=list(normal.encode('utf-8'));P=''.join(dict.fromkeys(c for c in normal if c in BASE));P+=''.join(c for c in BASE if c not in P)
 D=ksa(key);assert len(P)==len(set(P))==82 and sorted(D)==list(range(83))
 return {'keyword':normal,'key_bytes':key,'key_hex':bytes(key).hex(),'P82':P,'initial_D':D}

def fixtures(models):
 counts=Counter();expected=bytes.fromhex(SOURCE['expected_first32_hex'])
 got=rc4_control(bytes.fromhex(SOURCE['control_key_hex']),32);assert got==expected
 counts['RFC6229_standard_RC4_256_first32_matches']+=1
 for n in (2,3,4):
  P=BASE[:n-1];key=[3,7]
  for D in itertools.permutations(range(n)):
   initial=state(list(D))
   for length in range(5):
    for ranks in itertools.product(range(n),repeat=length):
     fast=encode_ranks(ranks,initial,key);slow=oracle(ranks,initial,key);assert fast==slow
     d=decode(fast[0],initial,key,P);assert d['ranks']==list(ranks) and d['final']==fast[1]
     assert len(d['plain'])==length and [i for i,c in enumerate(d['plain']) if c is None]==[i for i,r in enumerate(ranks) if r==0]
     counts['tiny_literal_permutation_oracle_and_inverse']+=1
 header='Header text! 01A';assert len(header)==16
 bodies=['This is a supplied key control. The same deck resets.','Tämä on tunnettu avain. Salainen teksti jatkuu.']
 for model in models:
  D=model['initial_D'];key=model['key_bytes'];P=model['P82'];initial=state(D)
  for body in bodies:
   text=header+body;wire,end=encode_text(text,initial,key,P);d=decode(wire,initial,key,P)
   assert ''.join(d['plain'])==text and d['final']==end and d['after_header16'] is not None
   assert encode_text(body,d['after_header16'],key,P)==(wire[16:],end)
   tail=decode(wire[16:],d['after_header16'],key,P)
   assert tail['plain']==d['plain'][16:] and tail['final']==end
   assert encode_ranks(d['ranks'],initial,key)==oracle(d['ranks'],initial,key)
   assert all(a!=b for a,b in zip(wire,wire[1:]));counts['full83_known_FI_EN_full_and_carried_body']+=1
   reset_tail=decode(wire[16:],initial,key,P)
   assert reset_tail['plain']!=tail['plain'];counts['header_carry_differs_from_reset']+=1
   other,_=encode_text(header+body[::-1],initial,key,P);assert other[:16]==wire[:16]
   counts['shared_reset_common_header']+=1
  sigma=lambda c:(7*c+11)%83
  altered=state([sigma(c) for c in D]);ranks=[1+(17*t+3)%82 for t in range(180)]
  first,fa=encode_ranks(ranks,initial,key);second,fb=encode_ranks(ranks,altered,key)
  assert second==[sigma(c) for c in first] and fb['D']==[sigma(c) for c in fa['D']]
  assert fb['j']==fa['j'] and fb['t']==fa['t'];counts['same_clock_key_action_label_isomorphism']+=1
  start_emission=set();all_reached=set()
  for r in range(1,83):
   one,after=encode_ranks([r],initial,key);start_emission.add(one[0]);all_reached.add(one[0])
   before=copy(after);shuffle(before,key);held=after['D'][0]
   assert before['D'][0]==held
   for next_r in range(1,83):
    two,_=encode_ranks([next_r],after,key);assert two[0]!=one[0];counts['nonrepeat_all_rank_pairs']+=1
  assert start_emission==set(range(83))-{D[0]}
  one,after=encode_ranks([1],initial,key);before=copy(after);shuffle(before,key)
  r=before['D'].index(D[0]);assert r>0
  back,_=encode_ranks([r],after,key);assert back==[D[0]];all_reached.update(back)
  assert all_reached==set(range(83));counts['all83_card_reachability']+=1
  for ranks in ([],[0],[1],[0,1,0,82]):
   wire,end=encode_ranks(ranks,initial,key);d=decode(wire,initial,key,P)
   assert d['ranks']==ranks and d['final']==end and len(d['plain'])==len(ranks)
   assert encode_ranks(d['ranks'],initial,key)==(wire,end)
   counts['empty_singleton_reserved_actual_update']+=1
 return {'passed':True,'counts':dict(counts),'RFC_control':{**SOURCE,'expected_vector_bytes_sha256':sha(expected),'actual_hex':got.hex()},
         'scope':'Known supplied-key algorithm implementation controls only; no unknown key recovery, private fixture, game or Eye input used'}

def source_models(repo):
 helpers,guard=guarded(repo)
 b=(repo/PACKET).read_bytes();assert sha(b)==PACKET_SHA
 packet=json.loads(b);first8=packet['keys'][:8]
 assert len(first8)==8 and [k['normalized'] for k in first8]==STARTERS
 models=[]
 for k in first8:
  normal=helpers['normalize'](k['literal']);assert normal==k['normalized']
  d=derive(normal);d.update({'key_id':k['id'],'literal':k['literal'],'normalization_sha256':sha(normal.encode()),
     'independent_keywords':1,'source_scope':'original packet first8 only; later1176-pool entries not trial keys'})
  models.append(d)
 identities=[(tuple(m['initial_D']),m['P82'],tuple(m['key_bytes'])) for m in models]
 assert len(set(identities))==8
 return models,guard

def row_table(out,models,rows):
 lines=['# RC4-style83-card held-output literal-key trial','','Experimental adaptation; one rule and one independently supplied word per row. c0 decoded; all16 header events carry. Printable validity is expected.',
        '', '| Key | Normalized word | New rule / frames | Valid full / body | UNKNOWN full / body | Read full / header / body | Status |',
        '| --- | --- | --- | --- | --- | --- | --- |']
 for model in models:
  r=rows.get(model['key_id'],{});c=r.get('counts',{})
  lines.append('| '+model['key_id']+' | '+model['keyword']+' | '+str(r.get('new_rules',0))+' / '+str(c.get('frames',0))+' | '+str(c.get('valid_full',0))+' / '+str(c.get('valid_body',0))+' | '+str(c.get('UNKNOWN_full',0))+' / '+str(c.get('UNKNOWN_body',0))+' | '+str(r.get('read_full',0))+' / '+str(r.get('read_header',0))+' / '+str(r.get('read_body',0))+' | '+r.get('status','PREPARED_BEFORE_EYE')+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def prepare(repo,out):
 models,guard=source_models(repo);checks=fixtures(models)
 for relative in ROOT_READS:assert (repo/relative).is_file()
 pins={r:{'path':r,**pin(repo/r)} for r in ROOT_READS}
 own=pin(Path(__file__))
 save(out/'generated/MODELS.json',models);save(out/'generated/FIXTURES.json',checks)
 (out/'generated/EXECUTED_SCRIPT.py').write_bytes(Path(__file__).read_bytes())
 rows={m['key_id']:{'status':'PREPARED_BEFORE_EYE','new_rules':0} for m in models};row_table(out,models,rows)
 source={'schema':'tier1-RC4-hold-source-protocol-v1','date':'2026-10-11','phase':'PREPARED_BEFORE_EYE','Eye_input_accessed':False,
         'owned_paths':['scripts/tier1_rc4_hold_deck.py',OUT+'/**'],'method':METHOD,'inventory82_Unicode_sorted':BASE,
         'primary_source':SOURCE,'source_pins':pins,'guarded_helper':guard,'original_execution_source':own,
         'key_scope':'exact first8 normalized starter entries only; no later literal source words tried',
         'counts_before_Eye':{'literal_keys':8,'distinct_derived_D_P_byte_tuples':8,'derived_aliases':0,'rule_per_key':1,'proposed_message_frames':72},
         'controls':checks,'duplicate_preflight':'Root IDEAS/map: prior shared-B fixed gather, XGAK position-specific tables and Chaocipher progressive disks differ; no prior RC4-style index-only nonhold clocked swap trial found',
         'preparation_correction':'Initial read-only console printing failed on Unicode cp1252 before completing preflight; UTF8 stdout fixed. No Eye input accessed by failed process.',
         'regenerate':['python scripts/tier1_rc4_hold_deck.py --repo . --stage prepare','python scripts/tier1_rc4_hold_deck.py --repo . --stage run','Inspect all generated/TRANSCRIPTS.txt and write generated/INSPECTION.json for every case (no scoring)','python scripts/tier1_rc4_hold_deck.py --repo . --stage finalize'],
         'dependencies':'Python3.12 standard library only; exact public packet/helper and derived messages already cached','RNG_seeds':None,
         'input_safeguards':{'private_fixture_or_unlisted_inputs':False,'broad_source_search':False,'whole_helper_or_downloaded_source_executed':False,'native_game_or_Lua_executed':False},
         'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',source)
 print(json.dumps({'prepared':True,'distinct_keys':8,'Eye_access':False,'controls':checks['counts']},ensure_ascii=False))

def actual_messages(repo):
 p=repo/EYE;b=p.read_bytes();assert sha(b)==EYE_SHA
 x=json.loads(b)
 records=x['messages'] if isinstance(x,dict) else x
 if isinstance(records,dict):items=list(records.items())
 else:items=[(str(k.get('id',k.get('name','M%02d'%(i+1)))) if isinstance(k,dict) else 'M%02d'%(i+1),k) for i,k in enumerate(records)]
 messages=[]
 for identifier,r in items:
  values=r['values'] if isinstance(r,dict) else r
  assert isinstance(values,list) and all(type(v) is int for v in values)
  messages.append((identifier,values))
 assert len(messages)==9 and sorted(len(v) for _,v in messages)==sorted([99,103,118,102,137,124,119,120,114])
 observed={v for _,values in messages for v in values};assert observed==set(range(83))
 assert all(a!=b for _,v in messages for a,b in zip(v,v[1:]))
 return messages,{'path':EYE,**pin(p),'literal_support_min':0,'literal_support_max':82,'distinct_literal_values':83,'identity_labels_used':True,
                  'lengths':{name:len(v) for name,v in messages},'already_all_nine_exposed':True}

def run(repo,out):
 inputs=load(out/'INPUTS.json');models=load(out/'generated/MODELS.json')
 assert inputs['controls']['passed'] and inputs['phase']=='PREPARED_BEFORE_EYE'
 assert pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']
 # The only Eye-file access is after the stored algorithm controls pass.
 messages,eye_pin=actual_messages(repo)
 transcripts=[];rows={};totals=Counter()
 for model in models:
  P=model['P82'];key=model['key_bytes'];initial=state(model['initial_D']);counts=Counter()
  for name,wire in messages:
   case=model['key_id']+'-'+name;d=decode(wire,initial,key,P);plain=d['plain'];boundary=d['after_header16'];end=d['final']
   assert boundary is not None and boundary['t']==16 and len(plain)==len(wire)
   assert encode_ranks(d['ranks'],initial,key)==(wire,end)
   assert encode_ranks(d['ranks'][16:],boundary,key)==(wire[16:],end)
   carried=decode(wire[16:],boundary,key,P);assert carried['plain']==plain[16:] and carried['final']==end
   full_ok=None not in plain;body_ok=None not in plain[16:]
   if full_ok:assert encode_text(''.join(plain),initial,key,P)==(wire,end)
   if body_ok:assert encode_text(''.join(plain[16:]),boundary,key,P)==(wire[16:],end)
   unknown=[i for i,c in enumerate(plain) if c is None]
   # All observed messages lack adjacent repeats, so only their initial held card can be reserved.
   assert all(i==0 for i in unknown)
   c={'frames':1,'full_slots':len(plain),'header_slots':16,'body_slots':len(plain)-16,
      'UNKNOWN_full':len(unknown),'UNKNOWN_header':sum(i<16 for i in unknown),'UNKNOWN_body':sum(i>=16 for i in unknown),
      'valid_full':int(full_ok),'valid_body':int(body_ok),'wire_full_reencryptions':1,'wire_carried_body_reencryptions':1,
      'ordinary_full_reencryptions':int(full_ok),'ordinary_carried_body_reencryptions':int(body_ok),'carried_decode_suffix_matches':1}
   counts.update(c);totals.update(c)
   transcripts.append({'case_id':case,'key_id':model['key_id'],'normalized_keyword':model['keyword'],'message_id':name,
        'plaintext_slots':plain,'ranks':d['ranks'],'FULL':render(plain),'HEADER16':render(plain[:16]),'BODY':render(plain[16:]),
        'UNKNOWN_indices':unknown,'after_header16_state':boundary,'final_state':end,'counts':c,
        'ordinary_text_claim':full_ok,'wire_replay_includes_reserved_rank0':True})
  rows[model['key_id']]={'new_rules':1,'independent_keywords':1,'status':'UNCLEAR_PENDING_ALL_OUTPUT_INSPECTION','counts':dict(counts)}
 save(out/'generated/TRANSCRIPTS.json',transcripts)
 lines=['ALL72 FULL/header/body outputs. [UNKNOWN] marks retained rank0; ordinary punctuation/question marks remain literal.',
        'Our83-card adaptation is not RC4 decryption, a Noita algorithm or an output-validity signal. No score selection.','']
 for item in transcripts:
  lines.extend(['=== '+item['case_id']+' | '+item['normalized_keyword']+' ===','HEADER16: '+item['HEADER16'],'FULL: '+item['FULL'],'BODY: '+item['BODY'],''])
 (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 save(out/'generated/CASE_COUNTS.json',[{'case_id':item['case_id'],**item['counts']} for item in transcripts])
 save(out/'generated/KEY_COUNTS.json',rows)
 row_table(out,models,rows)
 inputs.update({'phase':'EXECUTED_PENDING_INSPECTION','Eye_input_accessed':True,'Eye':eye_pin,'generated_manifest':manifest(out)})
 result={'schema':'tier1-RC4-hold-deck-result-v1','date':'2026-10-11','status':'UNCLEAR_PENDING_ALL_OUTPUT_INSPECTION','method':METHOD,
         'counts':{'candidate_literal_keys':8,'distinct_derived_D_P_byte_tuples':8,'derived_aliases':0,'new_executed_family_key_pairs':8,
                   'fixed_rules_per_key':1,'source_capacity_skips':0,**dict(totals)},
         'per_key':rows,'controls':inputs['controls'],'Eye':eye_pin,'source_pins':inputs['source_pins'],
         'inspection_requirement':'ALL72 full outputs including16-slot headers and carried bodies; no score selection',
         'scope_limits':[METHOD['scope'],METHOD['isomorphism'],'Complete82 validity is expected; no null/p-value or linguistic optimization',
                         'Rank0 wire replay is not ordinary decoded-text proof','Only the eight supplied words and this fixed construction'],
         'original_execution_source':inputs['original_execution_source'],'regenerate':inputs['regenerate'],
         'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result)
 print(json.dumps(result['counts'],ensure_ascii=False))

def finalize(repo,out):
 inputs=load(out/'INPUTS.json');result=load(out/'RESULT.json');models=load(out/'generated/MODELS.json')
 transcripts=load(out/'generated/TRANSCRIPTS.json');inspection=load(out/'generated/INSPECTION.json')
 entries=inspection['cases'];byid={e['case_id']:e for e in entries}
 assert len(entries)==len(byid)==len(transcripts)==72 and set(byid)=={x['case_id'] for x in transcripts}
 for x in transcripts:
  e=byid[x['case_id']];assert e['full_read'] and e['header_read'] and e['body_read']
  assert isinstance(e['coherent_passage'],bool)
 signal=any(e['coherent_passage'] for e in entries)
 rows=result['per_key']
 for m in models:
  chosen=[x for x in transcripts if x['key_id']==m['key_id']]
  assert len(chosen)==9
  rows[m['key_id']].update({'read_full':9,'read_header':9,'read_body':9,
       'status':'SIGNAL_REQUIRES_PROMOTION' if any(byid[x['case_id']]['coherent_passage'] for x in chosen) else 'NOTHING_ALL9_FULL_HEADER_BODY_READ'})
 result['status']='SIGNAL' if signal else 'NOTHING'
 result['inspection']={'full_outputs_read':72,'headers_read':72,'carried_bodies_read':72,'coherent_passages':sum(e['coherent_passage'] for e in entries),
                       'full_slots_read':result['counts']['full_slots'],'body_slots_read':result['counts']['body_slots'],
                       'method':'Manual complete-output inspection, no score/rank selection. Isolated short chance strings not accepted.',
                       'receipt':'generated/INSPECTION.json','unread_executed_outputs':0}
 result['numerical_line']=result['counts']|{'full_outputs_read':72,'coherent_passages':result['inspection']['coherent_passages']}
 row_table(out,models,rows)
 inputs['phase']='FINAL_MANUALLY_INSPECTED';inputs['generated_manifest']=manifest(out);inputs['final_script']=pin(Path(__file__))
 result['generated_manifest']=manifest(out);result['final_script']=pin(Path(__file__))
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result)
 print(json.dumps({'status':result['status'],'read':72,'coherent':result['inspection']['coherent_passages'],'counts':result['counts']},ensure_ascii=False))

def main():
 sys.stdout.reconfigure(encoding='utf-8')
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1])
 parser.add_argument('--output',type=Path);parser.add_argument('--stage',required=True,choices=['prepare','run','finalize'])
 args=parser.parse_args();repo=args.repo.resolve();out=(args.output or repo/OUT).resolve();out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
 {'prepare':prepare,'run':run,'finalize':finalize}[args.stage](repo,out)

if __name__=='__main__':main()
