"""One fixed Faro/interleave held-card shared-B adaptation; not historical/Noita.

python scripts/tier1_faro_hold_deck.py --repo . --stage prepare
python scripts/tier1_faro_hold_deck.py --repo . --stage run
Read ALL generated/TRANSCRIPTS.txt; record each case in generated/INSPECTION.json.
python scripts/tier1_faro_hold_deck.py --repo . --stage finalize
No Eye access in prepare, no scores/nulls or free settings.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import sys
import unicodedata

OUT='results/tier1_faro_hold_deck_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
SHARED='scripts/tier1_shared_swap_complete82.py'
PRIOR_DIRS=['results/tier1_shared_swap_complete82_20261011','results/tier1_shared_swap_localized_tablets_20261011']
STARTERS=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
ROOT_READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',HELPER,PACKET,SHARED]+[d+'/'+f for d in PRIOR_DIRS for f in ('INPUTS.json','RESULT.json')]
METHOD={
 'family':'Our fixed perfect-interleave shared-B hold/swap deck adaptation',
 'keys':'Exactly original first8 starter words, one independent literal word per key',
 'D':'Unchanged numeric_mixed83: dedup normalized keyword ordinals mod83 then remaining0..82',
 'P82':'Exact complete82 Unicode-sorted inventory from existing INPUTS receipt; unique normalized keyword characters first, then remaining inventory',
 'B':'Fixed gather [0,1,42,2,43,...,41,82]: alternate the two physical nonhold41-card halves; not keyword sorted',
 'encode_update':'Emit D[r] at ordinary physical rank1..82; swap D[0] with D[r], then gather newD[i]=swappedD[B[i]]',
 'decode':'Read literal label position r in current deck. r1..82 maps P82[r-1]. r0 None/[UNKNOWN], but its exact zero-swap plus fixedB gather is performed',
 'frame':'Full canonical forward, identical keyword deck reset per original message. c0 decoded as first card; no IV/seed metadata',
 'header_body':'All first16 cards update the deck; body is plaintext[16:] from the carried deck, no header reset',
 'noadj':'B fixes hold0, so previous emitted card remains there; ordinary read positions1..82 exclude it',
 'isomorphism':'Identical B, P82/read-action sequence and phase; any relabeling of the starting cipher deck gives the same relabeling of all emissions. Different keyword plaintext mappings need not share actions',
 'alias':'Same serialized exact[D,P82,B] SHA256 tuple fingerprint as pinned prior helper, validated against prior8 starter fingerprints; compare all40 distinct previous model pins (45 literal rows with5 prior aliases)',
 'inspection':'All new8x9 full/header/carried-body outputs, with UNKNOWN punctuation and case intact; no score selection',
 'success':'Sustained coherent Finnish/English plus exact ordinary text reencryption; printable output/isolated words not SIGNAL',
 'wire_ordinary':'Numerical rank wire replay includes invalid rank0; ordinary plaintext proof applies only to all-valid full strings/suffixes',
 'scope':'One invented fixed rule, not claimed published Faro cipher or Noita design; no mod101, flatness, general-family exclusion or blind-test inference',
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
 t=ast.parse(b.decode('utf-8-sig'));wanted={'normalize','alphabet','invert'}
 nodes=[n for n in t.body if isinstance(n,ast.FunctionDef) and n.name in wanted];assert {n.name for n in nodes}==wanted
 env={'unicodedata':unicodedata};exec(compile(ast.Module(body=nodes,type_ignores=[]),HELPER+'::guarded pure','exec'),env)
 return env,{'source':HELPER,'pin':pin(p),'definitions':sorted(wanted),'AST_sha256':{n.name:sha(ast.dump(n).encode()) for n in nodes},'whole_module_executed':False,'transitive_reads':False}
def faro(n):
 assert n>=3 and n%2==1
 m=(n-1)//2;B=[0]+[r for pair in zip(range(1,m+1),range(m+1,n)) for r in pair]
 assert B[0]==0 and sorted(B)==list(range(n));return B
B83=faro(83)
assert B83[:7]==[0,1,42,2,43,3,44] and B83[-2:]==[41,82]
def fingerprint(D,P,B):return sha(json.dumps([D,P,B],ensure_ascii=True,separators=(',',':')).encode())
def state(D):return {'D':D[:],'t':0}
def copy(s):return {'D':s['D'][:],'t':s['t']}
def step(s,r,B):
 D=s['D'][:];c=D[r];D[0],D[r]=D[r],D[0]
 return c,{'D':[D[i] for i in B],'t':s['t']+1}
def oracle_step(s,r,B):
 old={i:c for i,c in enumerate(s['D'])};c=old[r]
 swapped={i:old[r if i==0 else 0 if i==r else i] for i in old}
 return c,{'D':[swapped[B[i]] for i in range(len(B))],'t':s['t']+1}
def encode_ranks(ranks,start,B):
 s=copy(start);wire=[]
 for r in ranks:
  assert 0<=r<len(B);c,s=step(s,r,B);wire.append(c)
 return wire,s
def encode_text(text,start,P,B):return encode_ranks([P.index(c)+1 for c in text],start,B)
def decode(wire,start,P,B):
 s=copy(start);plain=[];ranks=[];boundary=copy(s) if s['t']==16 else None
 for c in wire:
  r=s['D'].index(c);ranks.append(r);plain.append(P[r-1] if r else None)
  emitted,s=step(s,r,B);assert emitted==c
  if s['t']==16:boundary=copy(s)
 return {'plain':plain,'ranks':ranks,'final':s,'after_header16':boundary}
def render(p):return ''.join(c if c is not None else '[UNKNOWN]' for c in p)

def models_and_prior(repo):
 helper,guard=guarded(repo);source_inputs=[load(repo/d/'INPUTS.json') for d in PRIOR_DIRS]
 base=source_inputs[0]['guarded_sources']['inventory']['exact_inventory']
 assert source_inputs[1]['guarded_sources']['inventory']['exact_inventory']==base and len(base)==len(set(base))==82
 assert ''.join(sorted(base))==base and sha(base.encode())==source_inputs[0]['guarded_sources']['inventory']['inventory_sha256']
 prior_rows=[]
 for d in PRIOR_DIRS:
  for r in load(repo/d/'RESULT.json')['rows']:
   prior_rows.append({'source':d+'/RESULT.json','key_id':r['key_id'],'fingerprint':r['fingerprint'],
                      'new_rules':r.get('new_rules',0),'status':r['status']})
 prior={}
 for r in prior_rows:prior.setdefault(r['fingerprint'],[]).append(r)
 assert len(prior_rows)==45 and len(prior)==40
 b=(repo/PACKET).read_bytes();assert sha(b)==PACKET_SHA
 first8=json.loads(b)['keys'][:8];assert [k['normalized'] for k in first8]==STARTERS
 first_prior={r['key_id']:r['fingerprint'] for r in prior_rows if r['source'].startswith(PRIOR_DIRS[0]+'/')}
 models=[];seen={}
 for k in first8:
  normal=helper['normalize'](k['literal']);assert normal==k['normalized']
  D=helper['alphabet'](normal,'numeric_mixed');front=''.join(dict.fromkeys(c for c in normal if c in base));P=front+''.join(c for c in base if c not in front)
  oldB=[0]+sorted(range(1,83),key=lambda i:(ord(normal[(i-1)%len(normal)]),i))
  assert fingerprint(D,P,oldB)==first_prior[k['id']]
  f=fingerprint(D,P,B83);rep=seen.setdefault(f,k['id'])
  models.append({'key_id':k['id'],'literal':k['literal'],'normalized':normal,'normalized_sha256':sha(normal.encode()),
                 'D':D,'P82':P,'B':B83,'fingerprint':f,'representative':rep,'within_packet_alias':rep!=k['id'],
                 'prior_tuple_alias':prior.get(f,[]),'new_execution_eligible':rep==k['id'] and f not in prior,'independent_keywords':1})
 comparison={'prior_literal_rows':45,'prior_distinct_model_tuple_pins':40,'first8_old_tuple_serialization_checks':8,
             'comparison':'Identical exact tuple serialization and SHA256 fingerprints from pinned receipts; full prior model payloads not opened',
             'prior_rows':prior_rows,'new_distinct_tuples':len(seen),'prior_aliases':sum(bool(m['prior_tuple_alias']) for m in models),
             'within_packet_aliases':sum(m['within_packet_alias'] for m in models)}
 return models,guard,base,comparison

def fixtures(models,base):
 counts=Counter()
 for n in (3,5):
  B=faro(n);P=base[:n-1]
  for D in itertools.permutations(range(n)):
   for length in range(4):
    for ranks in itertools.product(range(n),repeat=length):
     initial=state(list(D));s=copy(initial);slow=[]
     for rank in ranks:c,s=oracle_step(s,rank,B);slow.append(c)
     fast,end=encode_ranks(ranks,initial,B);assert (fast,end)==(slow,s)
     decoded=decode(fast,initial,P,B);assert decoded['ranks']==list(ranks) and decoded['final']==end
     assert len(decoded['plain'])==length and [i for i,c in enumerate(decoded['plain']) if c is None]==[i for i,r in enumerate(ranks) if r==0]
     counts['tiny_independent_permutation_oracle_inverse']+=1
 header='Header text! 01A';assert len(header)==16
 bodies=['This is a known word key. It gives an exact roundtrip.','Tämä on tunnettu avain. Salainen teksti jatkuu.']
 for m in models:
  D=m['D'];P=m['P82'];B=m['B'];initial=state(D)
  for body in bodies:
   text=header+body;wire,end=encode_text(text,initial,P,B);d=decode(wire,initial,P,B)
   assert ''.join(d['plain'])==text and d['final']==end and d['after_header16']['t']==16
   assert encode_text(body,d['after_header16'],P,B)==(wire[16:],end)
   carried=decode(wire[16:],d['after_header16'],P,B);assert carried['plain']==d['plain'][16:] and carried['final']==end
   assert decode(wire[16:],initial,P,B)['plain']!=carried['plain']
   assert all(a!=b for a,b in zip(wire,wire[1:]));counts['known_FI_EN_full_carried_header_roundtrips']+=1
   other,_=encode_text(header+body[::-1],initial,P,B);assert other[:16]==wire[:16];counts['same_reset_common_header']+=1
  sigma=lambda c:(3*c+11)%83;ranks=[1+(17*t+3)%82 for t in range(180)]
  left,la=encode_ranks(ranks,initial,B);right,ra=encode_ranks(ranks,state([sigma(c) for c in D]),B)
  assert right==[sigma(c) for c in left] and ra['D']==[sigma(c) for c in la['D']]
  counts['same_B_action_left_label_isomorph']+=1
  first=set()
  for r in range(1,83):
   one,after=encode_ranks([r],initial,B);first.add(one[0]);assert after['D'][0]==one[0]
   for r2 in range(1,83):
    two,_=encode_ranks([r2],after,B);assert two[0]!=one[0];counts['all82x82_nonhold_noadj_pairs']+=1
  assert first==set(range(83))-{D[0]}
  one,after=encode_ranks([1],initial,B);r=after['D'].index(D[0]);assert r>0
  back,_=encode_ranks([r],after,B);assert back==[D[0]] and first|set(back)==set(range(83))
  counts['all82_first_reads_and_all83_two_event_reach']+=1
  for ranks in ([],[0],[1],[0,1,0,82]):
   wire,end=encode_ranks(ranks,initial,B);d=decode(wire,initial,P,B)
   assert d['ranks']==ranks and d['final']==end and len(d['plain'])==len(ranks)
   assert encode_ranks(d['ranks'],initial,B)==(wire,end);counts['empty_singleton_RESERVED_zero_actual_update']+=1
 return {'passed':True,'counts':dict(counts),'scope':'Known supplied-key controls only, not unknown-key recovery or blinded plaintext validation; no Eye inputs'}

def row_table(out,models,rows):
 lines=['# Fixed Faro held-card keyword trial','','One invented perfect-interleave gather, one independently supplied word per row; c0 decoded and header16 carried. Complete82 validity is expected.',
 '', '| Key | Normalized word | Alias / new rule | Frames | Valid full / body | UNKNOWN full / body | Read full / header / body | Status |',
 '| --- | --- | --- | --- | --- | --- | --- | --- |']
 for m in models:
  r=rows[m['key_id']];c=r.get('counts',{})
  lines.append('| '+m['key_id']+' | '+m['normalized']+' | '+('prior' if m['prior_tuple_alias'] else 'within' if m['within_packet_alias'] else 'none')+' / '+str(r.get('new_rules',0))+' | '+str(c.get('frames',0))+' | '+str(c.get('valid_full',0))+' / '+str(c.get('valid_body',0))+' | '+str(c.get('UNKNOWN_full',0))+' / '+str(c.get('UNKNOWN_body',0))+' | '+str(r.get('read_full',0))+' / '+str(r.get('read_header',0))+' / '+str(r.get('read_body',0))+' | '+r['status']+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def prepare(repo,out):
 models,guard,base,comparison=models_and_prior(repo);controls=fixtures(models,base)
 sourcepins={rel:{'path':rel,**pin(repo/rel)} for rel in ROOT_READS}
 counts={'literal_keys':8,'new_eligible_models':sum(m['new_execution_eligible'] for m in models),'distinct_tuples':comparison['new_distinct_tuples'],
         'prior_model_count':40,'prior_aliases':comparison['prior_aliases'],'within_packet_aliases':comparison['within_packet_aliases'],'settings_per_key':1}
 save(out/'generated/MODELS.json',models);save(out/'generated/ALIAS_COMPARISON.json',comparison);save(out/'generated/FIXTURES.json',controls)
 (out/'generated/EXECUTED_SCRIPT.py').write_bytes(Path(__file__).read_bytes())
 rows={m['key_id']:{'status':'PREPARED_NOT_EXECUTED' if m['new_execution_eligible'] else 'PRIOR_OR_WITHIN_TUPLE_ALIAS_ZERO_NEW_EXECUTION','new_rules':0} for m in models}
 row_table(out,models,rows)
 inputs={'schema':'tier1-faro-hold-source-protocol-v1','date':'2026-10-11','phase':'PREPARED_BEFORE_EYE','Eye_input_accessed':False,
         'owned_paths':['scripts/tier1_faro_hold_deck.py',OUT+'/**'],'method':METHOD,'inventory82':base,'fixed_B':B83,
         'source_pins':sourcepins,'guarded_helper':guard,'original_execution_source':pin(Path(__file__)),
         'controls':controls,'counts_before_Eye':counts,'alias_comparison':comparison,
         'duplicate_preflight':'No exact prior Faro/perfect-interleave shared-B trial in IDEAS/map; map interleaving mentions concern unrelated opcode/deinterleave streams. Prior40 fixed keyword-sorted B models compared by verified exact-tuple serialization pins',
         'regenerate':['python scripts/tier1_faro_hold_deck.py --repo . --stage prepare','python scripts/tier1_faro_hold_deck.py --repo . --stage run','Manually read every generated/TRANSCRIPTS.txt output and write generated/INSPECTION.json for each case','python scripts/tier1_faro_hold_deck.py --repo . --stage finalize'],
         'dependencies':'Python3.12 standard library; exact already cached public key/helper/prior receipts and Eye messages','RNG_seeds':None,
         'input_safeguards':{'private_fixture_or_unlisted_input_accessed':False,'broad_source_search':False,'whole_helper_module_execution':False,'download_or_external_post':False,'game_Lua_native_execution':False},
         'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',inputs)
 print(json.dumps({'prepared':True,'Eye_inputs':0,'counts':counts,'controls':controls['counts']},ensure_ascii=False))

def actual_messages(repo):
 p=repo/EYE;b=p.read_bytes();assert sha(b)==EYE_SHA;x=json.loads(b);records=x['messages'] if isinstance(x,dict) else x
 if isinstance(records,dict):items=list(records.items())
 else:items=[(str(r.get('id',r.get('name','M%02d'%(i+1)))) if isinstance(r,dict) else 'M%02d'%(i+1),r) for i,r in enumerate(records)]
 messages=[(identifier,r['values'] if isinstance(r,dict) else r) for identifier,r in items]
 assert len(messages)==9 and sorted(len(v) for _,v in messages)==sorted([99,103,118,102,137,124,119,120,114])
 assert all(type(c)is int for _,v in messages for c in v) and {c for _,v in messages for c in v}==set(range(83))
 assert all(a!=b for _,v in messages for a,b in zip(v,v[1:]))
 return messages,{'path':EYE,**pin(p),'literal_support':[0,82,83],'identity_values_used':True,'lengths':{i:len(v) for i,v in messages},'all_nine_already_exposed':True}

def run(repo,out):
 inputs=load(out/'INPUTS.json');models=load(out/'generated/MODELS.json')
 assert inputs['phase']=='PREPARED_BEFORE_EYE' and inputs['controls']['passed']
 assert pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']
 eligible=[m for m in models if m['new_execution_eligible']]
 messages,eye_pin=actual_messages(repo) if eligible else ([],None)
 transcripts=[];rows={};totals=Counter()
 for m in models:
  if not m['new_execution_eligible']:
   rows[m['key_id']]={'new_rules':0,'status':'PRIOR_OR_WITHIN_TUPLE_ALIAS_ZERO_NEW_EXECUTION','counts':{},'alias_references':m['prior_tuple_alias']};continue
  P=m['P82'];B=m['B'];initial=state(m['D']);counts=Counter()
  for name,wire in messages:
   d=decode(wire,initial,P,B);plain=d['plain'];header=d['after_header16'];end=d['final'];case=m['key_id']+'-'+name
   assert header is not None and header['t']==16 and len(plain)==len(wire)
   assert encode_ranks(d['ranks'],initial,B)==(wire,end)
   assert encode_ranks(d['ranks'][16:],header,B)==(wire[16:],end)
   carried=decode(wire[16:],header,P,B);assert carried['plain']==plain[16:] and carried['final']==end
   full_ok=None not in plain;body_ok=None not in plain[16:]
   if full_ok:assert encode_text(''.join(plain),initial,P,B)==(wire,end)
   if body_ok:assert encode_text(''.join(plain[16:]),header,P,B)==(wire[16:],end)
   unknown=[i for i,c in enumerate(plain) if c is None];assert all(i==0 for i in unknown)
   c={'frames':1,'full_slots':len(plain),'header_slots':16,'body_slots':len(plain)-16,
      'UNKNOWN_full':len(unknown),'UNKNOWN_header':sum(i<16 for i in unknown),'UNKNOWN_body':sum(i>=16 for i in unknown),
      'valid_full':int(full_ok),'valid_body':int(body_ok),'numerical_wire_full_replays':1,'numerical_wire_carried_body_replays':1,
      'ordinary_full_reencryptions':int(full_ok),'ordinary_carried_body_reencryptions':int(body_ok),'carried_decode_suffix_matches':1}
   counts.update(c);totals.update(c)
   transcripts.append({'case_id':case,'key_id':m['key_id'],'normalized':m['normalized'],'message_id':name,
       'plaintext_slots':plain,'ranks':d['ranks'],'FULL':render(plain),'HEADER16':render(plain[:16]),'BODY':render(plain[16:]),
       'UNKNOWN_indices':unknown,'after_header16_state':header,'final_state':end,'counts':c,
       'ordinary_full_text_reencrypted':full_ok,'numeric_wire_replay_includes_reserved_rank0':True})
  rows[m['key_id']]={'new_rules':1,'status':'UNCLEAR_PENDING_COMPLETE_INSPECTION','counts':dict(counts)}
 save(out/'generated/TRANSCRIPTS.json',transcripts);save(out/'generated/KEY_COUNTS.json',rows)
 save(out/'generated/CASE_COUNTS.json',[{'case_id':x['case_id'],**x['counts']} for x in transcripts])
 lines=['ALL new fixed-rule FULL/header/body outputs. [UNKNOWN] is one explicit heldrank0 slot, distinct from ordinary printable punctuation.',
        'Body carries the deck through all16 header updates; c0 decoded, no resetting or scoring.','']
 for x in transcripts:lines.extend(['=== '+x['case_id']+' | '+x['normalized']+' ===','HEADER16: '+x['HEADER16'],'FULL: '+x['FULL'],'BODY: '+x['BODY'],''])
 (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 row_table(out,models,rows)
 inputs.update({'phase':'EXECUTED_PENDING_MANUAL_INSPECTION','Eye_input_accessed':bool(eligible),'Eye':eye_pin,'generated_manifest':manifest(out)})
 result={'schema':'tier1-faro-hold-result-v1','date':'2026-10-11','status':'UNCLEAR_PENDING_COMPLETE_INSPECTION','method':METHOD,
    'source_counts':inputs['counts_before_Eye'],'counts':{'literal_candidate_keys':8,'new_actual_family_key_pairs':len(eligible),
    'fixed_settings_per_key':1,'distinct_tuples':inputs['counts_before_Eye']['distinct_tuples'],
    'prior_tuple_aliases':inputs['counts_before_Eye']['prior_aliases'],'within_packet_aliases':inputs['counts_before_Eye']['within_packet_aliases'],**dict(totals)},
    'per_key':rows,'alias_comparison':inputs['alias_comparison'],'controls':inputs['controls'],'Eye':eye_pin,'source_pins':inputs['source_pins'],
    'inspection':'Read ALL new outputs including full/header/carried-body with UNKNOWN and exact punctuation/case; no score selection',
    'limits':[METHOD['scope'],METHOD['isomorphism'],'Complete82 validity is expected, not evidence','Only these eight supplied literal words, not an exclusion of all deck/keyword models',
              'Numerical reserved rank replay is not ordinary plaintext reencryption; all9 inputs already exposed'],
    'regenerate':inputs['regenerate'],'original_execution_source':inputs['original_execution_source'],'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result);print(json.dumps(result['counts'],ensure_ascii=False))

def finalize(repo,out):
 inputs=load(out/'INPUTS.json');result=load(out/'RESULT.json');models=load(out/'generated/MODELS.json');transcripts=load(out/'generated/TRANSCRIPTS.json')
 inspection=load(out/'generated/INSPECTION.json');cases=inspection['cases'];byid={e['case_id']:e for e in cases}
 assert len(cases)==len(byid)==len(transcripts) and set(byid)=={x['case_id'] for x in transcripts}
 for x in transcripts:
  e=byid[x['case_id']];assert e['full_read'] and e['header_read'] and e['body_read'] and type(e['coherent_passage'])is bool
 for m in models:
  if not m['new_execution_eligible']:continue
  selected=[x for x in transcripts if x['key_id']==m['key_id']];assert len(selected)==9
  result['per_key'][m['key_id']].update({'read_full':9,'read_header':9,'read_body':9,
   'status':'SIGNAL' if any(byid[x['case_id']]['coherent_passage'] for x in selected) else 'NOTHING_ALL9_FULL_HEADER_BODY_READ'})
 coherent=sum(e['coherent_passage'] for e in cases)
 result['status']='SIGNAL' if coherent else 'NOTHING' if transcripts else 'IMPORTED_ALIASES_ZERO_NEW_TRIAL'
 result['inspection']={'full_outputs_read':len(cases),'headers_read':len(cases),'carried_bodies_read':len(cases),'coherent_passages':coherent,
   'full_slots_read':result['counts'].get('full_slots',0),'body_slots_read':result['counts'].get('body_slots',0),'unread_new_outputs':0,
   'method':'Manual every-output inspection, no scorer or selection; isolated short words insufficient','receipt':'generated/INSPECTION.json'}
 result['numerical_line']=result['counts']|{'outputs_read':len(cases),'coherent_passages':coherent}
 row_table(out,models,result['per_key'])
 inputs['phase']='FINAL_COMPLETE_MANUAL_INSPECTION';inputs['final_script']=pin(Path(__file__));inputs['generated_manifest']=manifest(out)
 result['final_script']=pin(Path(__file__));result['generated_manifest']=manifest(out)
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result)
 print(json.dumps({'status':result['status'],'inspection':result['inspection'],'counts':result['counts']},ensure_ascii=False))

def main():
 sys.stdout.reconfigure(encoding='utf-8');parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--output',type=Path)
 parser.add_argument('--stage',required=True,choices=('prepare','run','finalize'))
 args=parser.parse_args();repo=args.repo.resolve();out=(args.output or repo/OUT).resolve();out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
 {'prepare':prepare,'run':run,'finalize':finalize}[args.stage](repo,out)

if __name__=='__main__':main()
