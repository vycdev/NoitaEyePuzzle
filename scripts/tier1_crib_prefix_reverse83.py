#!/usr/bin/env python3
"""Direct83 LUMIKKI rank-prefix reversal: analytical complete-rho cribs.

prepare uses literal source packets and synthetic controls only. No old code
imports/execution, fetch, free deck fitting, solver/scorer/null or key menu.
run opens the already exposed canonical packet once after the control milestone.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import gzip
import io
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import time

N=83
WORD='LUMIKKI'
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
PACKETS={'SOC':'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'KOC':'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'CASE':'results/sentence_case_opening_cribs_20261011/GUESSES.json',
 'GRM':'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'}
CONTEXT=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md')
LEGACY_SOURCE='scripts/tier1_prefix_flip_hold_deck.py'
LEGACY_RESULT='results/tier1_prefix_flip_hold_deck_20261011/RESULT.json'
EYE='data/derived/messages.json'
EYE_PIN={'bytes':834847,'sha256':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G24':{'members':['east1','west1','east2'],'capacity':24},
 'G20':{'members':['east4','west4','east5'],'capacity':20}}
GEN=(('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA'))
FRAME='c0_metadata_c1_event0_header15_deckcarry_common_reset'
RULE={
 'cipher':'Direct83 fixed-plaintext-rank pure inclusive prefix reversal, existing operation/new declared tuple; no operation novelty claim',
 'alphabet':'Unchanged combined P83-001..030; exactly83 distinct symbols; unsupported source text/case/punctuation retained, no trim/pad/repair',
 'book':'Single C=stableunique(LUMIKKI+P), B[i]=index_P(C[i]); B is a full canonical-label permutation',
 'key':'Complete rho mod83; D0[i]=B[(i+rho)mod83]; no free entries, rotation enumeration or alternative book',
 'encoder':'r=index_P(p); emit current D[r], then reverse D[0..r] inclusive, leave later positions unchanged; rank0 no-op',
 'inverse':'Find r=current D.index(y), output P[r], then apply the same inclusive prefix reversal',
 'derivation':'Known-rank position map pi starts identity. Every event gives rho=(index_B(y)-pi[r])mod83 before reversing pi[0..r]. First symbol identifies complete rho/D0; whole crib must agree',
 'framing':FRAME,
 'header':'Forward canonical labels; c0 opaque retained metadata; c1 first text event; c1..c15 header text; c16 body carries the deck after15 flips, common complete-key reset for each original message',
 'cribs':'Exact unchanged598 group/text hypotheses: SOC76,GEN16,KOC288,CASE32,GRM186. Capacity24/20; G03 length22 and G04 length21 never shortened',
 'repeat_preclusion':'Every emitted card is at position0 after its flip; next output equals it iff next plaintext rank0. Any literal crib P[0] at index>=1 contradicts the historical no-adjacent fact, independently of book/rho. First-character P[0] invokes no claim about metadata c0',
 'repeat_accounting':'Source-only repeat preclusions are separate from unsupported/capacity dispositions; zero new Eye/key-derivation credit. Orthogonal flags/first offending literal index retained. All83 characters stay in P, rank0 is ordinary',
 'historical_scope':'Legacy pure flip used keyword-mixed P82 at physical ranks1..82, numeric_mixed83 initial decks, literal first8 words, decoded c0/header16; map prefix families add right rotation. Neither closes this exact fixed83/book/rho/frame/crib tuple',
 'structural_limits':'Common selector histories commute with arbitrary card relabeling, giving conditional substitution isomorphs; different P orders/plaintexts may differ. All83 labels reachable with full P; no universal no-repeat, mod101, flatness, author use or plaintext-equality claim',
 'evidence':'Shared identical openings repeat imposed constraints, not independent key confirmation. CRIB_HIT compatibility is distinct from readable uncribbed Finnish/English',
 'success':'Complete key, substantive coherent uncribbed text and all-nine ordinary from-text full/header/body reencryption; actual reading separate from computation',
 'controls':'Four fresh exact rho/D0/fulltexts, independent immutable position encoder/card-position inverse, all83 first-symbol ranks and all83 rotations, rank0/82/involution, repeated selector/ABA, repeat eligibility, reset/header15 carry and corruption before canonical access',
 'limits':'Tier1 deterministic exploratory work; all-nine previously exposed, no blindness or fitted recovery. No old module execution/import, fetch/login, private/truth/scratch/broad search, run_all, solver/scorer/stats/null, extra children/review/freeze/map edits',
 'ownership':['scripts/tier1_crib_prefix_reverse83.py','results/tier1_crib_prefix_reverse83_20261012/'],
 'budget_seconds':3600,'caps':'Unprocessed/capped work UNKNOWN; negative scope is only exact recorded tuples, not entire cipher family',
}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path,label=None):
 raw=path.read_bytes();return {'path':label or str(path.resolve()),'bytes':len(raw),'sha256':sha(raw)}
def save(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def unique(text):return ''.join(dict.fromkeys(text))
def book(P):
 assert len(P)==len(set(P))==N and set(WORD)<=set(P)
 C=unique(WORD+P);B=[P.index(c) for c in C]
 assert len(C)==N and sorted(B)==list(range(N))
 return C,B
def deck(B,rho):return B[rho:]+B[:rho]
def flip(D,r):D[:r+1]=D[:r+1][::-1]
def encode_ranks(ranks,D):
 D=D[:];wire=[]
 for r in ranks:
  assert type(r) is int and 0<=r<N
  wire.append(D[r]);flip(D,r)
 return wire,D
def encode(text,P,D):return encode_ranks([P.index(ch) for ch in text],D)
def decode(values,P,D):
 D=D[:];text=[]
 for y in values:
  assert type(y) is int and 0<=y<N
  r=D.index(y);text.append(P[r]);flip(D,r)
 return ''.join(text),D

def derive(ranks,values,B):
 assert ranks and len(ranks)==len(values)
 inverse={y:i for i,y in enumerate(B)};pi=list(range(N));rho=None;events=[];first=None
 for t,(r,y) in enumerate(zip(ranks,values)):
  source_slot=pi[r];implied=(inverse[y]-source_slot)%N
  if rho is None:rho=implied
  expected=B[(source_slot+rho)%N]
  event={'event':t,'canonical_index':t+1,'rank':r,'initial_position':source_slot,
   'observed_label':y,'index_B_observed':inverse[y],'implied_rho':implied,
   'expected_label':expected,'agrees':implied==rho}
  events.append(event)
  if implied!=rho and first is None:first=event
  flip(pi,r)
 return {'rho':rho,'D0':deck(B,rho),'complete_key':True,'free_entries':0,
  'compatible':first is None,'events':events,'first_contradiction':first,'final_position_map':pi}

# Independent immutable position-array oracle; no in-place prefix slicing.
def oracle_encode(ranks,B,rho):
 pi=tuple(range(N));wire=[]
 for r in ranks:
  wire.append(B[(pi[r]+rho)%N]);old=pi
  pi=tuple(old[r-i] if i<=r else old[i] for i in range(N))
 return wire,[B[(i+rho)%N] for i in pi]
# Independent card-to-position inverse, transformed simultaneously by old ranks.
def oracle_decode(values,P,D):
 positions={card:i for i,card in enumerate(D)};text=[]
 for y in values:
  r=positions[y];text.append(P[r])
  positions={card:r-i if i<=r else i for card,i in positions.items()}
 final=[None]*N
 for card,i in positions.items():final[i]=card
 return ''.join(text),final

def later_zero_indices(text,P):return [i for i,ch in enumerate(text) if i>=1 and ch==P[0]]
def source_row(a,h):
 P=a['characters'];missing=[{'index':i,'character':ch,'codepoint':'U+%04X'%ord(ch)} for i,ch in enumerate(h['text']) if ch not in P]
 over=h['length']>h['capacity'];zeros=later_zero_indices(h['text'],P)
 if missing or over:
  status='UNSUPPORTED_AND_OVERCAPACITY' if missing and over else 'UNSUPPORTED' if missing else 'OVERCAPACITY'
 elif zeros:status='SOURCE_ONLY_REPEAT_PRECLUSION'
 else:status='READY_NEW_WHOLE_CRIB_CHECK'
 return {'alphabet_id':a['id'],'hypothesis_id':h['id'],'origin':h['origin'],'group':h['group'],
  'status':status,'unsupported_positions':missing,'overcapacity':over,
  'P0':P[0],'later_P0_indices':zeros,'first_later_P0':zeros[0] if zeros else None,
  'source_only_preclusion_new_Eye_credit':0,'first_character_P0_not_precluded':h['text'][0]==P[0]}

def make_hypotheses(packets,note):
 matches=re.findall(r'^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$',note,re.M)
 assert [(gid,text) for gid,text,length in matches]==list(GEN)
 assert all(len(text)==int(length) for gid,text,length in matches)
 out=[]
 def add(f,row,g):
  text=row['text'];assert row.get('length_codepoints',len(text))==len(text)
  out.append({'id':f+'-'+row['id']+'-'+g,'origin':f,'origin_id':row['id'],'group':g,
   'members':GROUPS[g]['members'],'capacity':GROUPS[g]['capacity'],'text':text,'length':len(text),
   'UTF8_sha256':sha(text.encode('utf-8')),'source_instance_ids':row.get('source_instance_ids',[]),
   'provenance':'GENERATED GUESS' if f in ('GEN','CASE') else 'Unchanged source-prepared packet'})
 for row in packets['SOC']['cribs']:
  for g in GROUPS:add('SOC',row,g)
 for gid,text in GEN:
  for g in GROUPS:add('GEN',{'id':gid,'text':text},g)
 for f in ('KOC','GRM'):
  for row in packets[f]['cribs']:add(f,row,row['group'])
 for row in packets['CASE']['hypotheses']:add('CASE',row,row['group'])
 assert Counter(h['origin'] for h in out)==Counter(SOC=76,GEN=16,KOC=288,CASE=32,GRM=186)
 assert len(out)==598 and len({h['id'] for h in out})==598
 return out

def controls(alphabets):
 catalog={a['id']:a['characters'] for a in alphabets};positive=[]
 fixtures=(('P83-015',3,'A TRAVELLER READS A LETTER. THE SECOND LINE POINTS TOWARD THE OLD FOREST.','EN'),
 ('P83-016',22,'Tervetuloa metsään. Vanha kirje kertoo uuden tien ja näyttää paikan, jossa avain odottaa.','FI'),
 ('P83-025',43,'A traveller reads 7 lines. THEN the little box opens, and the forest becomes quiet.','mixed-case EN'),
 ('P83-011',81,'Hyvää päivää, etsijä. The traveller reads a second letter beside the old forest.','FI/EN'))
 for aid,rho,text,language in fixtures:
  P=catalog[aid];C,B=book(P);D=deck(B,rho);ranks=[P.index(ch) for ch in text]
  wire,final=encode_ranks(ranks,D);assert oracle_encode(ranks,B,rho)==(wire,final)
  got=derive(ranks[:24],wire[:24],B)
  assert got['compatible'] and got['rho']==rho and got['D0']==D
  plain,ds=decode(wire,P,got['D0']);ip,is_=oracle_decode(wire,P,D)
  assert plain==ip==text and ds==is_==final
  assert encode(plain,P,D)==(wire,final)
  header,hd=encode(text[:15],P,D);body,bd=encode(text[15:],P,hd)
  dh,dhd=decode(wire[:15],P,D);db,dbd=decode(wire[15:],P,dhd)
  assert header+body==wire and bd==final and dh+db==text and dbd==final
  assert encode(text,P,D)[0]==wire
  bad=wire[:24];bad[-1]=(bad[-1]+1)%N
  assert not derive(ranks[:24],bad,B)['compatible']
  zeros=later_zero_indices(text,P);adj=[i for i in range(1,len(wire)) if wire[i]==wire[i-1]]
  assert zeros==adj
  positive.append({'alphabet':aid,'rho':rho,'D0':D,'language':language,'plaintext':text,'wire':wire,
   'crib':text[:24],'exact_rho_and_deck':True,'exact_fulltext':True,'ordinary_reencryption':True,
   'independent_inverse':True,'reset_header15carry':True,'corruption_rejected':True,
   'later_P0_equals_adjacent_repeat_indices':zeros,
   'note':'Synthetic controls may emit repeats; historical no-adjacent eligibility applies only to actual-message hypotheses'})
 first_count=0;involutions=0;sequences=0;source_repeat_cases=0
 for a in alphabets:
  P=a['characters'];C,B=book(P)
  for rho in range(N):
   D=deck(B,rho)
   for r in range(N):
    y=D[r];got=derive([r],[y],B)
    assert got['compatible'] and got['rho']==rho and got['D0']==D
    assert decode([y],P,D)[0]==P[r]
    first_count+=1
  D=deck(B,17)
  for r in range(N):
   d=D[:];flip(d,r);flip(d,r);assert d==D;involutions+=1
  for ranks in ([],[0],[82],[0,0,0],[1,1,1],[82,82,82],[2,1,2],[7,11,7],[2,0,1,2],[82,0]):
   wire,final=encode_ranks(ranks,D);assert oracle_encode(ranks,B,17)==(wire,final)
   plain,ds=decode(wire,P,D);ip,is_=oracle_decode(wire,P,D)
   assert [P.index(ch) for ch in plain]==ranks and plain==ip and ds==is_==final;sequences+=1
  for length in range(4):
   for ranks in itertools.product((0,1,82),repeat=length):
    wire,_=encode_ranks(list(ranks),D);text=''.join(P[r] for r in ranks)
    actual=[i for i in range(1,len(wire)) if wire[i]==wire[i-1]]
    assert later_zero_indices(text,P)==actual
    assert bool(actual)==any(r==0 for r in ranks[1:]);source_repeat_cases+=1
  relabel=lambda x:(7*x+9)%N;ranks=[0,1,82,2,0,1,2,7,11,7,82,0]
  wire,final=encode_ranks(ranks,D);rw,rf=encode_ranks(ranks,[relabel(x) for x in D])
  assert rw==[relabel(x) for x in wire] and rf==[relabel(x) for x in final]
  # Source first-character rank0 alone cannot invoke a c0-metadata repeat claim.
  assert later_zero_indices(P[0],P)==[] and later_zero_indices(P[0]+P[1],P)==[]
  assert later_zero_indices(P[1]+P[0],P)==[1]
 identity=list(range(N))
 assert encode_ranks([2,0,1,2],identity)[0]==[2,2,1,0]
 assert encode_ranks([82,0],identity)[0]==[82,82]
 assert encode_ranks([2,2],identity)==([2,0],identity)
 pair_cases=0
 for left in range(N):
  for right in range(N):
   wire,_=encode_ranks([left,right],identity)
   assert (wire[0]==wire[1])==(right==0);pair_cases+=1
 # Unsupported and overcapacity take priority; preserve the orthogonal P0 flag.
 P=catalog['P83-015'];a={'id':'SYNTHETIC','characters':P}
 for text,cap,expected in ((P[1]+P[0],2,'SOURCE_ONLY_REPEAT_PRECLUSION'),
  (P[0]+P[1],2,'READY_NEW_WHOLE_CRIB_CHECK'),(P[1]+P[0],1,'OVERCAPACITY'),
  (P[1]+P[0]+chr(0x2603),3,'UNSUPPORTED')):
  h={'id':'SYNTHETIC','origin':'CONTROL','group':'G24','text':text,'length':len(text),'capacity':cap}
  assert source_row(a,h)['status']==expected
 return {'status':'PASS_BEFORE_CANONICAL','four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,
  'known_key_controls':positive,'all83_first_symbol_rank_rotation_cases':first_count,
  'fixed30_all83_involution_cases':involutions,'independent_repeated_ABA_empty_singleton_rank0_82_sequences':sequences,
  'source_repeat_eligibility_synthetic_sequences':source_repeat_cases,'all83x83_adjacent_repeat_equivalence_pairs':pair_cases,
  'conditional_card_relabeling_cases':30,'manual_vectors':'[2,0,1,2]->[2,2,1,0]; [82,0]->[82,82]; [2,2]->[2,0] and restored deck',
  'source_first_rank0_unsupported_capacity_priority':'PASS','header15_statecarry_reset_corruption':'PASS',
  'scope':'Fresh synthesized implementation controls, no fitted recovery, independent result review or blindness claim'}

def snapshot(root,out,rel,i):
 raw=(root/rel).read_bytes();p=out/'generated'/('INPUT_%02d_%s'%(i,Path(rel).name))
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 return {'source':rel,'snapshot':p.relative_to(out).as_posix(),'bytes':len(raw),'sha256':sha(raw)}
def source_format(raw):
 return {'UTF8_BOM':raw.startswith(b'\xef\xbb\xbf'),'CRLF_count':raw.count(b'\r\n'),
  'CR_count':raw.count(b'\r'),'LF_count':raw.count(b'\n'),'terminal_LF':raw.endswith(b'\n'),
  'terminal_blank_line':raw.endswith(b'\n\n')}

def prepare(root,out):
 assert not (out/'PREPARED.json').exists(),'Use a fresh --out'
 src=Path(__file__).resolve();rawsource=src.read_bytes();assert source_format(rawsource)['CR_count']==0
 pins=[snapshot(root,out,rel,i) for i,rel in enumerate(CONTEXT+(REG,SUP)+tuple(PACKETS.values())+(LEGACY_SOURCE,LEGACY_RESULT),1)]
 snaps={p['source']:out/p['snapshot'] for p in pins}
 alphabets=load(snaps[REG])['alphabets']+load(snaps[SUP])['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:
  assert sha(a['characters'].encode('utf-8'))==a['UTF8_sha256'];a['C'],a['B']=book(a['characters'])
 hs=make_hypotheses({f:load(snaps[rel]) for f,rel in PACKETS.items()},snaps['notes/CRIB_ATTACK_PLAN.md'].read_text(encoding='utf-8'))
 old=load(snaps[LEGACY_RESULT]);method=old['method']
 assert old['status']=='NOTHING' and old['source_counts']['literal_keys']==8
 assert 'P82' in method and 'c0 decoded' in method['frame'] and 'First16' in method['header_body']
 scope={'status':'NEW_EXACT_TUPLE_NOT_CLOSED_BY_READ_PRIORS','legacy_result':LEGACY_RESULT,
  'legacy_method':method,'new_frame':FRAME,'new_book':'indices_P(stableunique(LUMIKKI+P)) with analytical rho',
  'new_plaintext_ranks':'All83 P indices0..82 are ordinary; legacy used P82 ranks1..82',
  'historical_map_distinction':'Map prefix-right/prefix-pair nodes apply additional right rotation; not this update',
  'prior_result_reuses':0,'operation_novelty_claim':False,'old_source_imported_or_executed':False}
 rows=[];counts=Counter();origins=defaultdict(Counter);orders=defaultdict(Counter)
 for a in alphabets:
  for h in hs:
   row=source_row(a,h);rows.append(row);counts[row['status']]+=1
   origins[h['origin']][row['status']]+=1;orders[a['id']][row['status']]+=1
 source_only={'status':'SOURCE_ONLY_BEFORE_CANONICAL','nominal':30*598,'status_counts':dict(counts),
  'by_origin':{k:dict(v) for k,v in origins.items()},'by_alphabet':{k:dict(v) for k,v in orders.items()},
  'new_Eye_check_credit':0,'canonical_opened':False,'known_fact':'Historical all-nine no adjacent repeats already exposed; no fresh ninth-message prediction',
  'preclusion_rule':RULE['repeat_preclusion'],'all83_alphabet_characters_retained':True,
  'details':'generated/SOURCE_DISPOSITIONS.json; all literal P0 indices and orthogonal unsupported/capacity flags retained'}
 checked=controls(alphabets)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(rawsource)
 save(out/'ALPHABETS.json',{'alphabets':alphabets});save(out/'HYPOTHESES.json',{'hypotheses':hs})
 save(out/'generated/SOURCE_DISPOSITIONS.json',{'rows':rows})
 save(out/'SOURCE_ONLY_PRECLUSIONS.json',source_only);save(out/'SCOPE_NOTE.json',scope)
 save(out/'CONTROLS.json',checked);save(out/'ASSUMPTIONS.json',RULE)
 save(out/'INPUTS.json',{'inputs':pins,'canonical_expected_from_prior_exposure':EYE_PIN,
  'canonical_not_opened':True,'source_snapshot':'generated/EXECUTED_SOURCE.py','owned_paths':RULE['ownership']})
 save(out/'PREPARED.json',{'status':'CONTROLS_PASS_BEFORE_CANONICAL','source':pin(src),
  'source_sha256':sha(rawsource),'source_format':source_format(rawsource),'orders':30,'hypotheses':598,
  'source_only_counts':dict(counts),'canonical_opened':False,'controls':4})
 print(json.dumps({'stage':'prepare','status':'PASS','orders':30,'hypotheses':598,'controls':4,
  'source_only_counts':dict(counts),'source_sha256':sha(rawsource),'source_format':source_format(rawsource)}))

def write_manifest(out):
 files=[pin(p,p.relative_to(out).as_posix()) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
 save(out/'MANIFEST.json',{'files':files,'total_bytes':sum(p['bytes'] for p in files),
  'source_unchanged_after_controls_canonical':True,'generated_ignored':'All raw inputs, source, source-only dispositions, full trial rows, complete keys and plaintext handoff remain under generated/',
  'dependencies':'Python3 standard library only; no package install or PRNG seed',
  'fresh_output_commands':[
   'python scripts/tier1_crib_prefix_reverse83.py --root . --out results/tier1_crib_prefix_reverse83_REGEN --stage prepare',
   'python scripts/tier1_crib_prefix_reverse83.py --root . --out results/tier1_crib_prefix_reverse83_REGEN --stage run',
   'python scripts/tier1_crib_prefix_reverse83.py --out results/tier1_crib_prefix_reverse83_REGEN --stage verify']})

def run(root,out):
 started=time.monotonic();prepared=load(out/'PREPARED.json')
 assert prepared['status']=='CONTROLS_PASS_BEFORE_CANONICAL' and not (out/'RESULT.json').exists()
 assert sha(Path(__file__).read_bytes())==prepared['source_sha256']
 assert load(out/'CONTROLS.json')['status']=='PASS_BEFORE_CANONICAL'
 for p in load(out/'INPUTS.json')['inputs']:
  actual=pin(out/p['snapshot']);assert all(actual[k]==p[k] for k in ('bytes','sha256'))
 source_rows=load(out/'generated/SOURCE_DISPOSITIONS.json')['rows']
 # First canonical access after source-only and meaningful control milestones.
 raw=(root/EYE).read_bytes();assert {'bytes':len(raw),'sha256':sha(raw)}==EYE_PIN
 (out/'generated/INPUT_CANONICAL_messages.json').write_bytes(raw)
 records=json.loads(raw.decode('utf-8-sig'))['messages'];assert set(records)==set(NAMES)
 messages={name:records[name]['values'] for name in NAMES}
 for name,length in zip(NAMES,LENGTHS):
  assert len(messages[name])==length and all(type(y) is int and 0<=y<N for y in messages[name])
  assert all(left!=right for left,right in zip(messages[name],messages[name][1:]))
 for group in GROUPS.values():
  ref=messages[group['members'][0]][1:1+group['capacity']]
  assert all(messages[name][1:1+group['capacity']]==ref for name in group['members'])
  assert len({messages[name][1+group['capacity']] for name in group['members']})>1
 alphabets=load(out/'ALPHABETS.json')['alphabets'];hs=load(out/'HYPOTHESES.json')['hypotheses']
 index={(a['id'],h['id']):(a,h) for a in alphabets for h in hs}
 counts=Counter();origins=defaultdict(Counter);orders=defaultdict(Counter);cache={};keys=[]
 known_events=post_first=0
 target=(out/'generated/TRIAL_ROWS.jsonl.gz').open('wb');zipper=gzip.GzipFile(filename='',fileobj=target,mode='wb',mtime=0)
 stream=io.TextIOWrapper(zipper,encoding='utf-8',newline='\n')
 try:
  for source_row_ in source_rows:
   row=dict(source_row_);a,h=index[(row['alphabet_id'],row['hypothesis_id'])]
   status=row['status'];row['frame']=FRAME
   if status=='READY_NEW_WHOLE_CRIB_CHECK':
    if time.monotonic()-started>3600:status='UNKNOWN_CAPPED'
    else:
     ck=(a['id'],h['group'],h['text'])
     if ck in cache:status='EXACT_CURRENT_ALIAS';row['alias_of']=cache[ck]['hypothesis_id']
     else:
      P=a['characters'];ranks=[P.index(ch) for ch in h['text']]
      got=derive(ranks,messages[h['members'][0]][1:1+h['length']],a['B'])
      row['crib']=h['text'];row['derived_key']=got
      known_events+=len(got['events']);post_first+=len(got['events'])-1
      status='CRIB_HIT' if got['compatible'] else 'CONTRADICT';cache[ck]=row
      if got['compatible']:keys.append({'alphabet':a,'hypothesis':h,'key':got})
   row['status']=status;counts[status]+=1;origins[h['origin']][status]+=1;orders[a['id']][status]+=1
   stream.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
 finally:stream.close();target.close()
 outputs=[];reencryptions=0
 for hit in keys:
  a,h,key=hit['alphabet'],hit['hypothesis'],hit['key'];P=a['characters'];D=key['D0']
  for name,values in messages.items():
   full,fd=decode(values[1:],P,D);header,hd=decode(values[1:16],P,D);body,bd=decode(values[16:],P,hd)
   assert full==header+body and fd==bd
   wire,wd=encode(full,P,D);hw,hwd=encode(header,P,D);bw,bwd=encode(body,P,hwd)
   assert [values[0]]+wire==values and hw==values[1:16] and bw==values[16:] and wd==bwd==fd
   if name in h['members']:assert full.startswith(h['text'])
   reencryptionations=3
   reencryptions+=reencryptionations
   outputs.append({'alphabet_id':a['id'],'hypothesis_id':h['id'],'rho':key['rho'],'D0':D,
    'message':name,'metadata_c0':values[0],'full':full,'header15':header,'body':body,
    'header_end_deck':hd,'final_deck':fd,'uncribbed':full[h['length']:] if name in h['members'] else full,
    'ordinary_full_header_body_reencryption':True,'actual_reading':'PENDING_ACTUAL_READING'})
 save(out/'generated/COMPLETE_KEYS.json',[{'alphabet_id':x['alphabet']['id'],'hypothesis_id':x['hypothesis']['id'],
  'rho':x['key']['rho'],'D0':x['key']['D0'],'free_entries':0} for x in keys])
 save(out/'generated/READING_HANDOFF.json',{'status':'PENDING_ACTUAL_READING' if outputs else 'NO_OUTPUTS','outputs':outputs})
 account={'nominal':30*598,'status_counts':dict(counts),'by_origin':{k:dict(v) for k,v in origins.items()},
  'by_alphabet':{k:dict(v) for k,v in orders.items()},'source_only_repeat_preclusions':counts['SOURCE_ONLY_REPEAT_PRECLUSION'],
  'source_only_preclusion_new_Eye_check_credit':0,'prior_result_reuses':0,
  'new_eligible_whole_crib_checks':len(cache),'new_first_symbol_identification_constraints':len(cache),
  'new_post_first_constraints':post_first,'new_known_event_constraints':known_events,
  'current_aliases':counts['EXACT_CURRENT_ALIAS'],'unknown_capped':counts['UNKNOWN_CAPPED'],
  'free_deck_entries':0,'complete_crib_hits':len(keys),'full_outputs':len(outputs),
  'ordinary_full_header_body_reencryption_checks':reencryptions,'actually_read_outputs':0,'reading_credit':0}
 assert sum(counts.values())==account['nominal']
 assert len(cache)==counts['CONTRADICT']+counts['CRIB_HIT'] and known_events==len(cache)+post_first
 status='CRIB_HIT_READING_PENDING' if keys else 'UNCLEAR_CAPPED' if counts['UNKNOWN_CAPPED'] else 'NOTHING'
 save(out/'ACCOUNTING.json',account)
 source_bytes=Path(__file__).read_bytes();unchanged=sha(source_bytes)==prepared['source_sha256'];assert unchanged
 result={'schema':'tier1_prefix_reverse83_result_v1','date':'2026-10-12','status':status,
  'actual_runs':1,'source':prepared['source'],'source_sha256':prepared['source_sha256'],'source_format':source_format(source_bytes),
  'source_unchanged_after_controls_canonical':unchanged,'controls':'Four fresh exact rho/D0/fulltexts and independent controls PASS before first canonical access',
  'canonical':{'path':EYE,**EYE_PIN},'rule':RULE,'counts':account,
  'reading':'PENDING_ACTUAL_READING' if outputs else 'No complete hits/outputs; zero reading performed or credited',
  'scope':'Only exact alphabet/book/crib/rho/frame tuple dispositions; source-repeat preclusions use historical no-adjacent fact, not a fresh ninth test. Shared openings reuse constraints; no broad-family exclusion or solve',
  'runtime_seconds':round(time.monotonic()-started,6),'python_version':sys.version}
 save(out/'RESULT.json',result)
 save(out/'READING.json',{'status':'PENDING_ACTUAL_READING' if outputs else 'NO_OUTPUTS',
  'actually_read_outputs':0,'unread_full_outputs':len(outputs),'coherent_outputs':0,
  'ordinary_full_header_body_reencryption_checks':reencryptions,'original_computed_reading_status_immutable':True})
 (out/'KEY_TRIAL_ROWS.md').write_text('# Direct83 rank-prefix reversal\n\nStatus: '+status+'.\n\n'
  'All nominal tuples, full rho/D0 proposals, position equations, first contradiction, unsupported/capacity flags and literal P0 witnesses are retained in manifest-pinned ignored generated/TRIAL_ROWS.jsonl.gz. Source-only preparation receipts are separate and receive0 new Eye credit.\n\n'
  'Counts: '+json.dumps(dict(counts),sort_keys=True)+'. New whole-crib checks:'+str(len(cache))+'. Complete hits:'+str(len(keys))+'. Full outputs:'+str(len(outputs))+'. Actual reading credit:0.\n',encoding='utf-8',newline='\n')
 write_manifest(out)
 print(json.dumps({'stage':'run','status':status,'counts':dict(counts),'new_checks':len(cache),
  'known_event_constraints':known_events,'post_first_constraints':post_first,'keys':len(keys),'outputs':len(outputs),'reading_credit':0}))

def verify(out):
 obj=load(out/'MANIFEST.json')
 for row in obj['files']:
  actual=pin(out/row['path']);assert all(actual[k]==row[k] for k in ('bytes','sha256')),row['path']
 assert sum(p['bytes'] for p in obj['files'])==obj['total_bytes']
 print(json.dumps({'stage':'verify','status':'PASS','manifest':pin(out/'MANIFEST.json'),
  'verified_files':len(obj['files']),'total_bytes':obj['total_bytes'],'reran_experiment':False}))

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path('.'))
 parser.add_argument('--out',type=Path,required=True);parser.add_argument('--stage',choices=('prepare','run','verify'),required=True)
 args=parser.parse_args();root=args.root.resolve();out=args.out.resolve()
 if args.stage=='prepare':prepare(root,out)
 elif args.stage=='run':run(root,out)
 else:verify(out)
if __name__=='__main__':main()
