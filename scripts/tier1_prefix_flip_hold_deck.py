"""Pure prefix-flip held83-card direct-key trial, with NO rotation/shuffle/cut.

python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage prepare
python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage run
Read ALL generated/TRANSCRIPTS.txt; write per-case generated/INSPECTION.json.
python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage finalize
Known-key implementation controls precede the sole Eye input access.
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

OUT='results/tier1_prefix_flip_hold_deck_20261011'
HELPER='scripts/tier1_keyword_autokey.py'
HELPER_SHA='67d838c37ec81dbc1e86c01e87e97c9c311d3eaa3131d3b908954d20768e5817'
PACKET='results/tier1_keyword_autokey_20261010/generated/KEYS.json'
PACKET_SHA='40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835'
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PRIOR='results/tier1_shared_swap_complete82_20261011'
ROOT_READS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',HELPER,PACKET,PRIOR+'/INPUTS.json',PRIOR+'/RESULT.json']
STARTERS=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
RULE_ID='pure_reverse_D_prefix_0_through_read_rank_inclusive_NO_rotation_shuffle_cut'
METHOD={
 'family':'Pure prefix-flip held83-card direct-key adaptation',
 'keys':'Only first8 original starter words, one fixed rule/one independently supplied literal word per row',
 'D':'Existing guarded numeric_mixed83: dedup normalized keyword ordinals mod83, then remaining0..82',
 'P82':'Exact prior complete82 Unicode-sorted inventory, unique normalized keyword characters first then remaining inventory',
 'encode':'Emit D[r] at physical ordinary rank1..82, then reverse D[0:r+1] inclusive; leave all remaining positions unchanged',
 'update':'Pure selected prefix reversal ONLY. NO right rotation, extra swap, fixed/per-key shuffle, cut, phase or offset',
 'decode':'r=current position of literal observed label; ordinary character=P82[r-1]. r0 is None/[UNKNOWN] and its literal length1 prefix reversal is identity',
 'frame':'Full canonical forward; c0 decoded, same initial deck reset per original message; no observed seed/IV',
 'header_body':'First16 observed cards decoded and flipped; body plaintext[16:] carries the resulting deck, no header reset',
 'noadj':'Emission moves the observed card to index0. Ordinary ranks1..82 exclude the previous held card',
 'isomorphism':'Same plaintext rank actions/mapping and phase; prefix flips commute with arbitrary left-label substitution. Differing keyword P82 mappings need not induce identical actions',
 'inverse':'Every specified rank prefix reversal is its own permutation inverse; decode finds observed card before the same flip',
 'prior_distinction':'Historical map node and children use prefix reversal PLUS right rotation. The action rule differs; no old CSP solver/rule execution or new unknown-key recovery',
 'alias':'Compare exact initial[D,P82,rule_id] tuples within8, preserve literal rows and zero new trials for any derived alias',
 'success':'Substantive sustained coherent Finnish/English, exact ordinary text reencryption; printable validity or isolated words not SIGNAL',
 'inspection':'Read all new full/header/carried-body outputs, preserving UNKNOWN, punctuation and case. No scoring, filtering, null or setting menu',
 'wire_ordinary':'Rank0 numerical wire replay is explicit invalid-event accounting, distinct from an ordinary decoded-plaintext proof',
 'scope':'One invented supplied-key construction, all9 previously exposed; no Noita/historical-author claim, mod101/flatness explanation or broad family exclusion',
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
def state(D):return {'D':D[:],'t':0}
def copy(s):return {'D':s['D'][:],'t':s['t']}
def step(s,r):
 D=s['D'];return D[r],{'D':D[:r+1][::-1]+D[r+1:],'t':s['t']+1}
def oracle_step(s,r):
 D={i:c for i,c in enumerate(s['D'])};return D[r],{'D':[D[r-i if i<=r else i] for i in range(len(D))],'t':s['t']+1}
def encode_ranks(ranks,start):
 s=copy(start);wire=[]
 for r in ranks:
  assert 0<=r<len(s['D']);c,s=step(s,r);wire.append(c)
 return wire,s
def encode_text(text,start,P):return encode_ranks([P.index(c)+1 for c in text],start)
def decode(wire,start,P):
 s=copy(start);ranks=[];plain=[];boundary=copy(s) if s['t']==16 else None
 for c in wire:
  r=s['D'].index(c);ranks.append(r);plain.append(P[r-1] if r else None);out,s=step(s,r);assert out==c
  if s['t']==16:boundary=copy(s)
 return {'plain':plain,'ranks':ranks,'final':s,'after_header16':boundary}
def render(p):return ''.join(c if c is not None else '[UNKNOWN]' for c in p)

def duplicate_context(repo):
 tree=load(repo/'data/research-map.json');found=[]
 def walk(x):
  if isinstance(x,dict):
   title=x.get('title','');rule=x.get('rule','')
   if isinstance(title,str) and isinstance(rule,str) and ('prefix reversal plus right rotation' in title.lower() or 'prefix-reversal/right-rotation' in rule.lower()):
    found.append({k:x[k] for k in ('id','title','status','rule','entryCondition') if k in x})
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 walk(tree)
 assert any(r.get('title')=='Prefix reversal plus right rotation, higher returns' for r in found)
 assert any('right-rotation' in r.get('rule','') for r in found)
 return {'old_nodes':found,'new_rule':RULE_ID,'distinction':'Old exact source metadata always retains right rotation; this rule has only an inclusive selected prefix reversal. No old solver/source payload executed.',
         'exact_prior_pure_prefix_flip_literal_key_trial_found':False,'ledger_map_only':True}

def models(repo):
 helper,guard=guarded(repo);old=load(repo/PRIOR/'INPUTS.json');base=old['guarded_sources']['inventory']['exact_inventory']
 assert len(base)==len(set(base))==82 and base==''.join(sorted(base)) and sha(base.encode())==old['guarded_sources']['inventory']['inventory_sha256']
 b=(repo/PACKET).read_bytes();assert sha(b)==PACKET_SHA
 first8=json.loads(b)['keys'][:8];assert [k['normalized'] for k in first8]==STARTERS
 rows=[];seen={}
 for k in first8:
  normal=helper['normalize'](k['literal']);assert normal==k['normalized'];D=helper['alphabet'](normal,'numeric_mixed')
  front=''.join(dict.fromkeys(c for c in normal if c in base));P=front+''.join(c for c in base if c not in front)
  assert sorted(D)==list(range(83)) and len(P)==len(set(P))==82
  identity=(tuple(D),P,RULE_ID);rep=seen.setdefault(identity,k['id']);f=sha(json.dumps([D,P,RULE_ID],ensure_ascii=True,separators=(',',':')).encode())
  rows.append({'key_id':k['id'],'literal':k['literal'],'normalized':normal,'normalized_sha256':sha(normal.encode()),'D':D,'P82':P,
               'rule_id':RULE_ID,'fingerprint':f,'representative':rep,'derived_alias':rep!=k['id'],'new_execution_eligible':rep==k['id'],'independent_keywords':1})
 return rows,guard,base,{'literal_keys':8,'distinct_initial_D_P_rule_tuples':len(seen),'derived_aliases':sum(m['derived_alias'] for m in rows),'new_eligible_models':sum(m['new_execution_eligible'] for m in rows),'settings_per_key':1}

def fixtures(ms,base):
 counts=Counter()
 for n in (2,3,4):
  P=base[:n-1]
  for D in itertools.permutations(range(n)):
   initial=state(list(D))
   for r in range(n):
    _,one=step(initial,r);_,back=step(one,r);assert back['D']==list(D);counts['tiny_prefix_is_own_inverse']+=1
   for length in range(5):
    for ranks in itertools.product(range(n),repeat=length):
     slow=[];s=copy(initial)
     for r in ranks:c,s=oracle_step(s,r);slow.append(c)
     wire,end=encode_ranks(ranks,initial);assert (wire,end)==(slow,s)
     d=decode(wire,initial,P);assert d['ranks']==list(ranks) and d['final']==end
     assert len(d['plain'])==length and [i for i,c in enumerate(d['plain']) if c is None]==[i for i,r in enumerate(ranks) if r==0]
     counts['tiny_oracle_inverse_sequences']+=1
 header='Header text! 01A';assert len(header)==16
 bodies=['This is a known word key. Every supplied word resets.','Tämä on tunnettu avain. Salainen teksti jatkuu.']
 for m in ms:
  D=m['D'];P=m['P82'];initial=state(D)
  for body in bodies:
   text=header+body;wire,end=encode_text(text,initial,P);d=decode(wire,initial,P)
   assert ''.join(d['plain'])==text and d['final']==end and d['after_header16']['t']==16
   assert encode_text(body,d['after_header16'],P)==(wire[16:],end)
   carried=decode(wire[16:],d['after_header16'],P);assert carried['plain']==d['plain'][16:] and carried['final']==end
   assert decode(wire[16:],initial,P)['plain']!=carried['plain']
   assert all(a!=b for a,b in zip(wire,wire[1:]));counts['known_FI_EN_full_carried_roundtrips']+=1
   other,_=encode_text(header+body[::-1],initial,P);assert other[:16]==wire[:16];counts['shared_reset_common_header']+=1
  for r in range(83):
   _,one=step(initial,r);_,back=step(one,r);assert back['D']==D;counts['full83_prefix_is_own_inverse']+=1
  sigma=lambda c:(3*c+11)%83;ranks=[1+(17*t+3)%82 for t in range(180)]
  left,le=encode_ranks(ranks,initial);right,re=encode_ranks(ranks,state([sigma(c) for c in D]))
  assert right==[sigma(c) for c in left] and re['D']==[sigma(c) for c in le['D']]
  counts['same_action_label_substitution_isomorph']+=1
  first=set()
  for r in range(1,83):
   one,after=encode_ranks([r],initial);first.add(one[0]);assert after['D'][0]==one[0]
   for r2 in range(1,83):
    two,_=encode_ranks([r2],after);assert two[0]!=one[0];counts['all82x82_nonhold_noadj_pairs']+=1
  assert first==set(range(83))-{D[0]}
  one,after=encode_ranks([1],initial);r=after['D'].index(D[0]);assert r>0
  back,_=encode_ranks([r],after);assert back==[D[0]] and first|set(back)==set(range(83));counts['all83_source_reachability']+=1
  for ranks in ([],[0],[1],[0,1,0,82]):
   wire,end=encode_ranks(ranks,initial);d=decode(wire,initial,P)
   assert d['ranks']==ranks and d['final']==end and len(d['plain'])==len(ranks)
   assert encode_ranks(d['ranks'],initial)==(wire,end);counts['empty_singleton_reserved_length1_identity_update']+=1
 return {'passed':True,'counts':dict(counts),'scope':'Independent literal permutation and known supplied-key implementation controls only; no Eye/old solver/private fixture or unknown-key recovery'}

def row_table(out,ms,rows):
 lines=['# Pure prefix-flip held83-card keyword trial','','One fixed pure prefix reversal, no rotation/shuffle/cut. c0 decoded; header16 carried. Complete82 validity is expected, not SIGNAL.',
 '', '| Key | Normalized word | Alias / new rule | Frames | Valid full / body | UNKNOWN full / body | Read full / header / body | Status |',
 '| --- | --- | --- | --- | --- | --- | --- | --- |']
 for m in ms:
  r=rows[m['key_id']];c=r.get('counts',{})
  lines.append('| '+m['key_id']+' | '+m['normalized']+' | '+str(m['derived_alias'])+' / '+str(r.get('new_rules',0))+' | '+str(c.get('frames',0))+' | '+str(c.get('valid_full',0))+' / '+str(c.get('valid_body',0))+' | '+str(c.get('UNKNOWN_full',0))+' / '+str(c.get('UNKNOWN_body',0))+' | '+str(r.get('read_full',0))+' / '+str(r.get('read_header',0))+' / '+str(r.get('read_body',0))+' | '+r['status']+' |')
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def prepare(repo,out):
 ms,guard,base,counts=models(repo);context=duplicate_context(repo);controls=fixtures(ms,base)
 save(out/'generated/MODELS.json',ms);save(out/'generated/DUPLICATE_PREFLIGHT.json',context);save(out/'generated/FIXTURES.json',controls)
 (out/'generated/EXECUTED_SCRIPT.py').write_bytes(Path(__file__).read_bytes())
 rows={m['key_id']:{'status':'PREPARED_NOT_EXECUTED' if m['new_execution_eligible'] else 'DERIVED_ALIAS_ZERO_NEW_EXECUTION','new_rules':0} for m in ms};row_table(out,ms,rows)
 inputs={'schema':'tier1-prefix-flip-source-protocol-v1','date':'2026-10-11','phase':'PREPARED_BEFORE_EYE','Eye_input_accessed':False,
   'owned_paths':['scripts/tier1_prefix_flip_hold_deck.py',OUT+'/**'],'method':METHOD,'inventory82':base,
   'source_pins':{r:{'path':r,**pin(repo/r)} for r in ROOT_READS},'guarded_helper':guard,'original_execution_source':pin(Path(__file__)),
   'counts_before_Eye':counts,'duplicate_preflight':context,'controls':controls,
   'regenerate':['python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage prepare','python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage run','Read every generated/TRANSCRIPTS.txt output and record generated/INSPECTION.json per case','python scripts/tier1_prefix_flip_hold_deck.py --repo . --stage finalize'],
   'dependencies':'Python3.12 standard library; exact cached public keyword packet/helper/complete82 receipts and derived messages','RNG_seeds':None,
   'safeguards':{'private_or_unlisted_input_accessed':False,'broad_recursive_search':False,'old_solver_or_rule_execution':False,'downloaded_or_whole_helper_source_execution':False,'network_download_game_native_Lua_external_post':False},
   'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',inputs);print(json.dumps({'prepared':True,'Eye_inputs':0,'counts':counts,'controls':controls['counts']},ensure_ascii=False))

def actual_messages(repo):
 p=repo/EYE;b=p.read_bytes();assert sha(b)==EYE_SHA;x=json.loads(b);records=x['messages'] if isinstance(x,dict) else x
 if isinstance(records,dict):items=list(records.items())
 else:items=[(str(r.get('id',r.get('name','M%02d'%(i+1)))) if isinstance(r,dict) else 'M%02d'%(i+1),r) for i,r in enumerate(records)]
 msgs=[(identifier,r['values'] if isinstance(r,dict) else r) for identifier,r in items]
 assert len(msgs)==9 and sorted(len(v) for _,v in msgs)==sorted([99,103,118,102,137,124,119,120,114])
 assert all(type(c)is int for _,v in msgs for c in v) and {c for _,v in msgs for c in v}==set(range(83))
 assert all(a!=b for _,v in msgs for a,b in zip(v,v[1:]))
 return msgs,{'path':EYE,**pin(p),'literal_support':[0,82,83],'identity_values_used':True,'lengths':{i:len(v) for i,v in msgs},'all9_already_exposed':True}

def run(repo,out):
 inputs=load(out/'INPUTS.json');ms=load(out/'generated/MODELS.json')
 assert inputs['phase']=='PREPARED_BEFORE_EYE' and inputs['controls']['passed']
 assert pin(Path(__file__))['sha256']==inputs['original_execution_source']['sha256']
 eligible=[m for m in ms if m['new_execution_eligible']];msgs,eye=actual_messages(repo) if eligible else ([],None)
 outputs=[];rows={};totals=Counter()
 for m in ms:
  if not m['new_execution_eligible']:rows[m['key_id']]={'new_rules':0,'status':'DERIVED_ALIAS_ZERO_NEW_EXECUTION','counts':{}};continue
  P=m['P82'];initial=state(m['D']);counts=Counter()
  for name,wire in msgs:
   d=decode(wire,initial,P);plain=d['plain'];header=d['after_header16'];end=d['final'];case=m['key_id']+'-'+name
   assert header is not None and header['t']==16 and len(plain)==len(wire)
   assert encode_ranks(d['ranks'],initial)==(wire,end)
   assert encode_ranks(d['ranks'][16:],header)==(wire[16:],end)
   carried=decode(wire[16:],header,P);assert carried['plain']==plain[16:] and carried['final']==end
   full_ok=None not in plain;body_ok=None not in plain[16:]
   if full_ok:assert encode_text(''.join(plain),initial,P)==(wire,end)
   if body_ok:assert encode_text(''.join(plain[16:]),header,P)==(wire[16:],end)
   unknown=[i for i,c in enumerate(plain) if c is None];assert all(i==0 for i in unknown)
   c={'frames':1,'full_slots':len(plain),'header_slots':16,'body_slots':len(plain)-16,'UNKNOWN_full':len(unknown),
      'UNKNOWN_header':sum(i<16 for i in unknown),'UNKNOWN_body':sum(i>=16 for i in unknown),'valid_full':int(full_ok),'valid_body':int(body_ok),
      'numeric_wire_full_replays':1,'numeric_wire_carried_body_replays':1,'ordinary_full_reencryptions':int(full_ok),
      'ordinary_carried_body_reencryptions':int(body_ok),'carried_decode_suffix_matches':1}
   counts.update(c);totals.update(c)
   outputs.append({'case_id':case,'key_id':m['key_id'],'normalized':m['normalized'],'message_id':name,'plaintext_slots':plain,'ranks':d['ranks'],
      'FULL':render(plain),'HEADER16':render(plain[:16]),'BODY':render(plain[16:]),'UNKNOWN_indices':unknown,'after_header16_state':header,
      'final_state':end,'counts':c,'ordinary_full_text_reencrypted':full_ok,'reserved_rank0_wire_replay_distinct':True})
  rows[m['key_id']]={'new_rules':1,'status':'UNCLEAR_PENDING_ALL_OUTPUT_INSPECTION','counts':dict(counts)}
 save(out/'generated/TRANSCRIPTS.json',outputs);save(out/'generated/KEY_COUNTS.json',rows)
 save(out/'generated/CASE_COUNTS.json',[{'case_id':x['case_id'],**x['counts']} for x in outputs])
 lines=['ALL fixed pure-prefix-flip FULL/header/carried-body outputs. [UNKNOWN] is explicit rank0, not printable punctuation.',
        'No right rotation, shuffle, cut, offset or body reset. Every literal slot retained.','']
 for x in outputs:lines.extend(['=== '+x['case_id']+' | '+x['normalized']+' ===','HEADER16: '+x['HEADER16'],'FULL: '+x['FULL'],'BODY: '+x['BODY'],''])
 (out/'generated/TRANSCRIPTS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8');row_table(out,ms,rows)
 inputs.update({'phase':'EXECUTED_PENDING_MANUAL_INSPECTION','Eye_input_accessed':bool(eligible),'Eye':eye,'generated_manifest':manifest(out)})
 result={'schema':'tier1-prefix-flip-result-v1','date':'2026-10-11','status':'UNCLEAR_PENDING_ALL_OUTPUT_INSPECTION','method':METHOD,
   'source_counts':inputs['counts_before_Eye'],'counts':{'literal_candidate_keys':8,'new_actual_family_key_pairs':len(eligible),'settings_per_key':1,
   'distinct_initial_D_P_rule_tuples':inputs['counts_before_Eye']['distinct_initial_D_P_rule_tuples'],'derived_aliases':inputs['counts_before_Eye']['derived_aliases'],**dict(totals)},
   'per_key':rows,'duplicate_preflight':inputs['duplicate_preflight'],'controls':inputs['controls'],'Eye':eye,'source_pins':inputs['source_pins'],
   'inspection':'All eligible full/header/carried-body outputs must be read; no scoring or selection',
   'limits':[METHOD['scope'],METHOD['isomorphism'],'Historical prefix reversal plus right rotation differs, and its solver was not rerun',
    'Only8 literal-key rules, not a general pure-flip/keyword family exclusion','All9 inputs exposed; complete82 validity automatic and not evidence',
    'Reserved-rank numerical wire replay is not ordinary plaintext proof'],
   'original_execution_source':inputs['original_execution_source'],'regenerate':inputs['regenerate'],'generated_manifest':manifest(out)}
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result);print(json.dumps(result['counts'],ensure_ascii=False))

def finalize(repo,out):
 inputs=load(out/'INPUTS.json');result=load(out/'RESULT.json');ms=load(out/'generated/MODELS.json');outputs=load(out/'generated/TRANSCRIPTS.json')
 inspection=load(out/'generated/INSPECTION.json');cases=inspection['cases'];byid={e['case_id']:e for e in cases}
 assert len(cases)==len(byid)==len(outputs) and set(byid)=={x['case_id'] for x in outputs}
 for x in outputs:
  e=byid[x['case_id']];assert e['full_read'] and e['header_read'] and e['body_read'] and type(e['coherent_passage'])is bool
 for m in ms:
  if not m['new_execution_eligible']:continue
  chosen=[x for x in outputs if x['key_id']==m['key_id']];assert len(chosen)==9
  result['per_key'][m['key_id']].update({'read_full':9,'read_header':9,'read_body':9,
   'status':'SIGNAL' if any(byid[x['case_id']]['coherent_passage'] for x in chosen) else 'NOTHING_ALL9_FULL_HEADER_BODY_READ'})
 coherent=sum(e['coherent_passage'] for e in cases)
 result['status']='SIGNAL' if coherent else 'NOTHING' if outputs else 'IMPORTED_ALIAS_ZERO_NEW_TRIAL'
 result['inspection']={'full_outputs_read':len(cases),'headers_read':len(cases),'carried_bodies_read':len(cases),'coherent_passages':coherent,
  'full_slots_read':result['counts'].get('full_slots',0),'body_slots_read':result['counts'].get('body_slots',0),'unread_outputs':0,
  'method':'Complete manual all-output inspection, no score or selection. Isolated tiny words insufficient.','receipt':'generated/INSPECTION.json'}
 result['numerical_line']=result['counts']|{'outputs_read':len(cases),'coherent_passages':coherent};row_table(out,ms,result['per_key'])
 inputs['phase']='FINAL_COMPLETE_MANUAL_INSPECTION';inputs['final_script']=pin(Path(__file__));inputs['generated_manifest']=manifest(out)
 result['final_script']=pin(Path(__file__));result['generated_manifest']=manifest(out)
 save(out/'INPUTS.json',inputs);save(out/'RESULT.json',result)
 print(json.dumps({'status':result['status'],'counts':result['counts'],'inspection':result['inspection']},ensure_ascii=False))

def main():
 sys.stdout.reconfigure(encoding='utf-8');parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--repo',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--output',type=Path)
 parser.add_argument('--stage',required=True,choices=('prepare','run','finalize'));args=parser.parse_args()
 repo=args.repo.resolve();out=(args.output or repo/OUT).resolve();out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
 {'prepare':prepare,'run':run,'finalize':finalize}[args.stage](repo,out)

if __name__=='__main__':main()
