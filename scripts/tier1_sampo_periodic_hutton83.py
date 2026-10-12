#!/usr/bin/env python3
"""Sampo source-only prefix construction + one fixed K4 body-reset Hutton2 trial.

Fixed83 direct ranks, initial book exactly P, four-period key, c16 event0.
No old module execution, fitted solver, scoring/statistics/null or trial menu.
prepare runs offline controls before raw selected-field/canonical access.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
import unicodedata

N=83
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
CONTEXT=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md',
 'notes/SAMPO_DESCRIPTION_CRIBS_20261012.md','notes/HUTTON_BODY_PREFLIGHT_20261012.md')
OLD_SOURCE='scripts/tier1_sourced_crib_hutton_periodic.py'
OLD_INPUTS='results/tier1_sourced_crib_hutton_periodic_20261011/INPUTS.json'
OLD_RESULT='results/tier1_sourced_crib_hutton_periodic_20261011/RESULT.json'
SOURCE_BASE='results/sampo_description_cribs_20261012/'
SOURCE_META=tuple(SOURCE_BASE+x for x in ('MANIFEST.json','INPUTS.json','RESULT.json','IMPORT_RECEIPT.json'))
SELECTED=SOURCE_BASE+'generated/SELECTED_FIELDS.json.gz'
SELECTED_PIN={'bytes':1866,'sha256':'3be24f11c7e3314d421ff300a1d44113b1c091d763cfcb043502d26092e64165'}
EYE='data/derived/messages.json'
EYE_PIN={'bytes':834847,'sha256':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G9':{'capacity':9,'members':['east1','west1','east2']},
 'G5':{'capacity':5,'members':['east4','west4','east5']}}
FRAME='c0..15_opaque_metadata_fresh_exactP_book_keyphase0_c16_bodyevent0_common_K4_reset'
RULE={
 'cipher':'Existing Hutton2-style direct83 shift-and-swap; new exact source/body-reset/key tuple, no historical/Noita-use claim',
 'alphabet':'Unchanged original29/P030 fixed30 orders. All83 ranks retained, current numeric book D initially0..82 corresponding to exact P characters; no book mixing/rotation/unknown entries',
 'key':'Unknown four-residue K, phase0 at c16. Work motivates length4 only; no literal spelling, dictionary filter or other period/menu',
 'encoder':'At bodyt, x=D.index(index_P(p)), s=(2+K[t mod4]+D[0])mod83, y=(x+s)mod83; emit D[y], then swap D[x],D[y]',
 'inverse':'Before swap, s from current D[0] and clock; y=D.index(observed), x=y-s mod83; output P[D[x]], then same swap',
 'derivation':'Known p/c pair fixes x,y and residual k=y-x-2-D[0] mod83 before swapping. Full trajectory is independent of unknown K; firstfour identify complete key, all remaining events must repeat at period4',
 'gaps':'Fewer than4 source characters leaves exact unknown key positions and stays UNIDENTIFIED; no free-slot fill, truncation, repair or decode',
 'primitive':'Canonical identity only reduces complete repeated four-slot streams at divisors1/2/4, preserving original K4/phase/origins. No key rotations or finite-prefix equivalence; shorter primitive identity is not another trial',
 'framing':FRAME,
 'metadata':'All16 leading labels opaque/unchanged; never decoded or used as book/seed/clock. Ordinary BODY reencryption only; verbatim metadata passthrough earns zero header/full-message plaintext credit',
 'source':'Exactly14 selected itemdesc_mcguffin_0..13 declarations, existing NFC_ORIGINAL/NFC_UPPERCASE_NFC wholefields, source-start min9/min5; preserve all duplicate origins, characters/case/whitespace/placeholders, no other crib pool',
 'source_metadata':'case_variants.codepoints is an exact nonboolean integer CHARACTER COUNT, not a scalar list; verify text/NFC/UTF8 hash without changing the source',
 'provenance':'Current English game wording/unverified October; original initializer selects namespace, not a plaintext/key proof',
 'historical_scope':'Old exactP periodic Hutton c1/header15 book/clockcarry, and prior Sampo body LUMIKKI book/key7/rho screen do not close this fresh exactP/K4/bodyreset tuple. No prior negative reuses by analogy',
 'structure':'Per-state83 bijection, shift0/x=y allowed/no-op swap but clock advances. Permits repeats/ABA; no universal no-repeat, flatness/mod101/arbitrary isomorph claim',
 'evidence':'Shared identical body starts repeat imposed constraints, not independent confirmation. Five-symbol crib has only one post-key check; nine-symbol crib has five',
 'success':'Complete source crib compatibility is CRIB_HIT; coherent uncribbed all-nine bodies plus ordinary BODY reencryption/actual reading can signal, while metadata interpretation remains unresolved',
 'controls':'Four fresh exact K4/fulltexts; independent character/numeric inverses, endpoints/top swap/zero shift/wrap, boundaries0..3/4/5/9, primitive aliases/distinct continuations/corruption, metadata invariance, reset versus book/state/clock15, suffix witness beyond primer',
 'safeguards':'One Tier1 actual run/about hour; caps/missing work UNKNOWN. All-nine already exposed/no blind claim. No old code exec/import, fitted solver/scorer/stats/null, review/freeze/map/children, source fetch/download/login/private/truth/scratch/broad/run_all',
 'ownership':['scripts/tier1_sampo_periodic_hutton83.py','results/tier1_sampo_periodic_hutton83_20261012/'],
 'budget_seconds':3600,
}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path,label=None):
 raw=path.read_bytes();return {'path':label or str(path.resolve()),'bytes':len(raw),'sha256':sha(raw)}
def save(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def fmt(raw):return {'UTF8_BOM':raw.startswith(b'\xef\xbb\xbf'),'CR_count':raw.count(b'\r'),'LF_count':raw.count(b'\n'),'terminal_LF':raw.endswith(b'\n'),'terminal_blank_line':raw.endswith(b'\n\n')}
def primitive4(key):
 assert len(key)==4
 for length in (1,2,4):
  if key==key[:length]*(4//length):return key[:length]
 raise AssertionError('no primitive four-slot stream')

def encode_ranks(ranks,key,D=None,clock=0):
 assert len(key)==4 and all(type(k) is int and 0<=k<N for k in key)
 D=list(range(N)) if D is None else D[:];wire=[];events=[]
 for i,p in enumerate(ranks):
  assert type(p) is int and 0<=p<N
  x=D.index(p);top=D[0];s=(2+key[(clock+i)%4]+top)%N;y=(x+s)%N
  wire.append(D[y]);events.append({'t':clock+i,'x':x,'y':y,'top_before':top,'shift':s})
  D[x],D[y]=D[y],D[x]
 return wire,D,clock+len(ranks),events
def encode(text,P,key,D=None,clock=0):return encode_ranks([P.index(ch) for ch in text],key,D,clock)
def decode(values,P,key,D=None,clock=0):
 assert len(key)==4;D=list(range(N)) if D is None else D[:];text=[]
 for i,c in enumerate(values):
  assert type(c) is int and 0<=c<N
  s=(2+key[(clock+i)%4]+D[0])%N;y=D.index(c);x=(y-s)%N
  text.append(P[D[x]]);D[x],D[y]=D[y],D[x]
 return ''.join(text),D,clock+len(values)

def character_oracle(text,P,key,start=None,clock=0,inverse=False):
 book=list(P) if start is None else [P[x] for x in start];out=[];events=[]
 for i,token in enumerate(text):
  old=book[:];top=P.index(old[0]);s=(2+key[(clock+i)%4]+top)%N
  if inverse:
   y=next(j for j,ch in enumerate(old) if ch==P[token]);x=(y-s)%N;out.append(old[x])
  else:
   x=next(j for j,ch in enumerate(old) if ch==token);y=(x+s)%N;out.append(P.index(old[y]))
  book=[old[y] if j==x else old[x] if j==y else old[j] for j in range(N)]
  events.append({'t':clock+i,'x':x,'y':y,'top_before':top,'residual':(y-x-2-top)%N})
 return out,[P.index(ch) for ch in book],clock+len(text),events

def derive(ranks,values):
 assert len(ranks)==len(values)
 D=list(range(N));events=[];residuals=[]
 for t,(p,c) in enumerate(zip(ranks,values)):
  x=D.index(p);y=D.index(c);top=D[0];k=(y-x-2-top)%N
  events.append({'event':t,'canonical_index':t+16,'plaintext_rank':p,'observed_label':c,
   'x':x,'y':y,'top_before':top,'residual':k});residuals.append(k)
  D[x],D[y]=D[y],D[x]
 if len(residuals)<4:
  return {'status':'UNIDENTIFIED','key4':None,'known_residues':residuals,
   'missing_key_positions':list(range(len(residuals),4)),'events':events,'post_key_constraints':0,'final_deck':D}
 key=residuals[:4];mismatches=[]
 for t in range(4,len(residuals)):
  expected=key[t%4];events[t]['expected_key_residue']=expected;events[t]['agrees']=residuals[t]==expected
  if residuals[t]!=expected:mismatches.append({'event':t,'canonical_index':t+16,'observed_residue':residuals[t],'expected':expected})
 return {'status':'CRIB_HIT' if not mismatches else 'CONTRADICT','key4':key,
  'primitive_key':primitive4(key),'primitive_period':len(primitive4(key)),
  'key_positions_missing':[],'events':events,'post_key_constraints':len(residuals)-4,
  'first_contradiction':mismatches[0] if mismatches else None,'contradictions':mismatches,'final_deck':D}

def variant_text(obj):
 assert type(obj) is dict and type(obj['text']) is str
 text=obj['text'];assert type(obj['codepoints']) is int and obj['codepoints']==len(text)
 assert text==unicodedata.normalize('NFC',text)
 assert type(obj['UTF8_sha256']) is str and obj['UTF8_sha256']==sha(text.encode('utf-8'))
 return text

def controls(alphabets):
 catalog={a['id']:a['characters'] for a in alphabets};fixtures=[];boundary_cases=0;suffix_witnesses=0
 specs=(('P83-003',[81,0,41,7],'This is a fresh control. The next sentence describes a quiet forest and a silver key.'),
 ('P83-015',[0,82,13,1],'The traveller opens a little box. A second letter shows the road through the forest.'),
 ('P83-025',[22,5,77,3],'A reader finds 7 letters, then walks through a quiet forest toward the old tower.'),
 ('P83-028',[82,1,0,41],'The letter is here. Another traveller reads the next line and finds the small box.'))
 for aid,key,text in specs:
  assert primitive4(key)==key;P=catalog[aid];ranks=[P.index(ch) for ch in text]
  wire,end,clock,events=encode_ranks(ranks,key);ow,od,oc,oe=character_oracle(text,P,key)
  assert wire==ow and end==od and clock==oc
  for length in (4,5,9):
   got=derive(ranks[:length],wire[:length]);assert got['status']=='CRIB_HIT' and got['key4']==key and got['post_key_constraints']==length-4
   assert [e['residual'] for e in got['events']]==[e['residual'] for e in oe[:length]]
  plain,ds,dc=decode(wire,P,key);op,os,oc,_=character_oracle(wire,P,key,inverse=True)
  assert plain==''.join(op)==text and ds==os==end and dc==oc==clock
  assert encode(plain,P,key)[0]==wire
  corrupt=wire[:9];corrupt[4]=(corrupt[4]+1)%N
  bad=derive(ranks[:9],corrupt);assert bad['status']=='CONTRADICT' and bad['first_contradiction']['event']==4
  for length in (0,1,2,3,4,5,9,13,17):
   small=text[:length];w,d,c,_=encode(small,P,key);p,dd,cc=decode(w,P,key)
   assert p==small and d==dd and c==cc==length
   got=derive([P.index(ch) for ch in small],w)
   if length<4:assert got['status']=='UNIDENTIFIED' and got['key4'] is None and got['missing_key_positions']==list(range(length,4))
   else:assert got['status']=='CRIB_HIT' and got['key4']==key
   boundary_cases+=1
  # Opaque headers are literal passthrough and never influence body state.
  header_a=[0]*16;header_b=list(range(16));assert (header_a+wire)[16:]==(header_b+wire)[16:]==wire
  header='A quiet header.';assert len(header)==15
  _,carried,phase,_=encode(header,P,key);assert phase==15
  carry_wire,_,_,_=encode(text,P,key,carried,15)
  phase_wire,_,_,_=encode(text,P,key,None,15)
  book_wire,_,_,_=encode(text,P,key,carried,0)
  assert any(wire[t]!=carry_wire[t] for t in range(4,len(wire)))
  assert any(wire[t]!=phase_wire[t] for t in range(4,len(wire)))
  assert any(wire[t]!=book_wire[t] for t in range(4,len(wire)))
  suffix_witnesses+=1
  fixtures.append({'alphabet':aid,'key4':key,'primitive_period':4,'plaintext':text,'wire':wire,
   'prefix5_exact_key':True,'prefix9_exact_key':True,'exact_fulltext':True,'ordinary_BODY_reencryption':True,
   'independent_character_inverse':True,'reset_vs_state_clock15_suffix_difference':True,
   'first_shift':events[0]['shift'],'zero_shift_is_noop_swap':events[0]['shift']==0,
   'metadata_header_plaintext_credit':0,'post_key_corruption_rejected':True})
 # All83 shifts and all83 plaintext first ranks remain valid ordinary events.
 first_pairs=0
 P=catalog['P83-015']
 for firstkey in range(N):
  key=[firstkey,5,7,11]
  for rank in range(N):
   w,d,c,ev=encode_ranks([rank],key);p,dd,cc=decode(w,P,key)
   assert p==P[rank] and d==dd and c==cc==1
   got=derive([rank],w);assert got['known_residues']==[firstkey] and got['status']=='UNIDENTIFIED'
   assert ev[0]['shift']==(2+firstkey)%N
   if firstkey==81:assert ev[0]['x']==ev[0]['y'] and d==list(range(N))
   first_pairs+=1
 top_key=[0,0,0,0];w,d,c,ev=encode_ranks([0, dummyrank:=79],top_key)
 assert ev[0]['x']==0
 # Known selected rank that emits current top at the next event.
 w1,d1,c1,ev1=encode_ranks([0],top_key);s=(2+top_key[1]+d1[0])%N;selected=d1[(-s)%N]
 w2,d2,c2,ev2=encode_ranks([selected],top_key,d1,1);assert ev2[0]['y']==0 and w2[0]==d1[0]
 assert primitive4([5,5,5,5])==[5]
 assert primitive4([5,9,5,9])==[5,9]
 assert primitive4([5,9,5,10])==[5,9,5,10]
 assert primitive4([1,2,3,1])==[1,2,3,1]
 for key in ([5,5,5,5],[5,9,5,9]):
  pkey=primitive4(key);assert all(key[t%4]==pkey[t%len(pkey)] for t in range(100))
 # Metadata validators reject counts masquerading as codepoint arrays/booleans.
 good={'text':'Åäö','codepoints':3,'UTF8_sha256':sha('Åäö'.encode('utf-8'))};assert variant_text(good)=='Åäö'
 rejected=0
 for bad in ({**good,'codepoints':[197,228,246]},{**good,'codepoints':True},{**good,'codepoints':2},{**good,'UTF8_sha256':'0'*64}):
  try:variant_text(bad)
  except AssertionError:rejected+=1
  else:raise AssertionError('bad metadata accepted')
 return {'status':'PASS_BEFORE_SOURCE_AND_CANONICAL','four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,
  'known_key_controls':fixtures,'boundary_length_cases':boundary_cases,'all83_shift_plaintext_inverse_cases':first_pairs,
  'reset_vs_book_clock15_late_suffix_witnesses':suffix_witnesses,'zero_shift_top_swaps_wrap_corruption':'PASS',
  'primitive1_2_complete_aliases_distinct_continuations_fixed_phase':'PASS','source_count_validator_negative_cases':rejected,
  'opaque_header_invariance':True,'header_plaintext_credit':0,
  'scope':'Fresh implementation controls; no cipher settings/period menu or unknown-key fitting'}

def snapshot(root,out,rel,i):
 raw=(root/rel).read_bytes();p=out/'generated'/('INPUT_%02d_%s'%(i,Path(rel).name))
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 return {'source':rel,'snapshot':p.relative_to(out).as_posix(),'bytes':len(raw),'sha256':sha(raw)}

def prepare(root,out):
 assert not (out/'PREPARED.json').exists(),'Use a fresh --out'
 src=Path(__file__).resolve();source=src.read_bytes();assert fmt(source)['CR_count']==0
 firstpaths=CONTEXT+(REG,SUP)+(OLD_SOURCE,OLD_INPUTS,OLD_RESULT)+SOURCE_META
 pins=[snapshot(root,out,rel,i) for i,rel in enumerate(firstpaths,1)]
 snaps={p['source']:out/p['snapshot'] for p in pins}
 alphabets=load(snaps[REG])['alphabets']+load(snaps[SUP])['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:assert len(a['characters'])==len(set(a['characters']))==N and sha(a['characters'].encode('utf-8'))==a['UTF8_sha256']
 old=load(snaps[OLD_INPUTS]);assert old['assumptions']['frame']=='c0_metadata_c1_event0_header15_body_clock15_carry_reset_P'
 assert old['assumptions']['initial_book']=='exact fixed registry P83 order, unrotated, no keyword mixing'
 assert load(snaps[OLD_RESULT])['status']=='NOTHING'
 # Offline controls gate the first selected-field content read as well as Eye.
 checked=controls(alphabets);save(out/'CONTROLS.json',checked)
 selected_pin=snapshot(root,out,SELECTED,len(pins)+1);pins.append(selected_pin)
 assert all(selected_pin[k]==SELECTED_PIN[k] for k in ('bytes','sha256'))
 source_fields=json.loads(gzip.decompress((out/selected_pin['snapshot']).read_bytes()).decode('utf-8'))
 assert type(source_fields) is list and len(source_fields)==14
 assert {r['key'] for r in source_fields}=={'itemdesc_mcguffin_%d'%i for i in range(14)}
 hypotheses={};origins=[]
 for row in source_fields:
  assert type(row['id']) is str and type(row['record_zero_based']) is int and type(row['matching_declaration_number']) is int
  assert type(row['raw_English_cell']) is str
  original=variant_text(row['case_variants']['NFC_ORIGINAL']);uppercase=variant_text(row['case_variants']['NFC_UPPERCASE_NFC'])
  assert original==unicodedata.normalize('NFC',row['raw_English_cell'])
  assert uppercase==unicodedata.normalize('NFC',original.upper())
  for variant,full in (('NFC_ORIGINAL',original),('NFC_UPPERCASE_NFC',uppercase)):
   for group,spec in GROUPS.items():
    text=full[:min(len(full),spec['capacity'])];identity=(group,text)
    origin={'source_id':row['id'],'source_key':row['key'],'record_zero_based':row['record_zero_based'],
     'matching_declaration_number':row['matching_declaration_number'],'case_variant':variant,
     'full_text_UTF8_sha256':sha(full.encode('utf-8')),'full_text_character_count':len(full),'group':group}
    origins.append(origin)
    if identity not in hypotheses:
     hypotheses[identity]={'id':'SPH4-%03d'%(len(hypotheses)+1),'group':group,'members':spec['members'],
      'capacity':spec['capacity'],'text':text,'length':len(text),'UTF8_sha256':sha(text.encode('utf-8')),'origins':[]}
    hypotheses[identity]['origins'].append(origin)
 hs=list(hypotheses.values());assert len(hs)==8 and len(origins)==56
 save(out/'generated/EXPANDED_ALPHABETS.json',{'alphabets':alphabets})
 save(out/'generated/BODY_PREFIXES.json',{'hypotheses':hs,'origins':origins})
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(source)
 save(out/'ASSUMPTIONS.json',RULE)
 save(out/'SOURCE_PREPARATION.json',{'status':'READY_SOURCE_NOT_SIGNAL','matched_declarations':14,
  'source_origins':56,'unique_group_text_hypotheses':8,'internal_source_aliases':48,'fixed_orders':30,
  'source_pin':{'path':SELECTED,**SELECTED_PIN},'source_metadata_character_count_validated':True,
  'variants_consumed_verbatim':True,'source_content_read_after_offline_controls':True,
  'source_provenance':'Current English/unverified October; raw source references in INPUTS, expanded literal prefixes in generated/',
  'new_cipher_credit':0})
 save(out/'SCOPE_NOTE.json',{'old_header_carry_periodic_scope':old['assumptions'],
  'new_tuple':FRAME,'old_LUMIKKI_body_rho_scope_reference':'notes/HUTTON_BODY_PREFLIGHT_20261012.md',
  'prior_negative_reuses':0,'aliases_require_same_complete_book_phase_infinite_key_stream_and_frame':True,
  'old_source_imported_or_executed':False})
 save(out/'INPUTS.json',{'inputs':pins,'canonical_not_opened':True,'canonical_expected_from_prior_exposure':EYE_PIN,
  'selected_source_read_after_controls':True,'compact_metadata_policy':'Immutable registry/source packets referenced by pins only; full raw and expanded data ignored/generated',
  'owned_paths':RULE['ownership']})
 save(out/'PREPARED.json',{'status':'CONTROLS_AND_SOURCE_READY_BEFORE_CANONICAL','source':pin(src),
  'source_sha256':sha(source),'source_format':fmt(source),'fixed_orders':30,'body_source_hypotheses':8,
  'nominal_tuples':240,'controls':4,'canonical_opened':False})
 print(json.dumps({'stage':'prepare','status':'PASS','controls':4,'source_fields':14,'body_hypotheses':8,
  'source_sha256':sha(source),'source_format':fmt(source),'canonical_opened':False}))

def write_manifest(out):
 files=[pin(p,p.relative_to(out).as_posix()) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
 save(out/'MANIFEST.json',{'files':files,'total_bytes':sum(p['bytes'] for p in files),
  'source_unchanged_after_controls_canonical':True,'generated_ignored':'All raw/context/source snapshots, expanded registry/prefixes, full trials/keys/bodies',
  'dependencies':'Python3 standard library, no PRNG seed/installation/source fetch',
  'fresh_output_commands':[
   'python scripts/tier1_sampo_periodic_hutton83.py --root . --out results/tier1_sampo_periodic_hutton83_REGEN --stage prepare',
   'python scripts/tier1_sampo_periodic_hutton83.py --root . --out results/tier1_sampo_periodic_hutton83_REGEN --stage run',
   'python scripts/tier1_sampo_periodic_hutton83.py --out results/tier1_sampo_periodic_hutton83_REGEN --stage verify'],
  'reading':'Computed output flags are preserved; actual reading uses a separate receipt if any keys survive'})

def run(root,out):
 start=time.monotonic();prep=load(out/'PREPARED.json')
 assert prep['status']=='CONTROLS_AND_SOURCE_READY_BEFORE_CANONICAL' and not (out/'RESULT.json').exists()
 assert sha(Path(__file__).read_bytes())==prep['source_sha256']
 assert load(out/'CONTROLS.json')['status']=='PASS_BEFORE_SOURCE_AND_CANONICAL'
 for p in load(out/'INPUTS.json')['inputs']:
  actual=pin(out/p['snapshot']);assert all(actual[k]==p[k] for k in ('bytes','sha256'))
 # First canonical read; all nine historically exposed.
 raw=(root/EYE).read_bytes();assert {'bytes':len(raw),'sha256':sha(raw)}==EYE_PIN
 (out/'generated/INPUT_CANONICAL_messages.json').write_bytes(raw)
 records=json.loads(raw.decode('utf-8-sig'))['messages'];assert set(records)==set(NAMES)
 messages={name:records[name]['values'] for name in NAMES}
 for name,length in zip(NAMES,LENGTHS):assert len(messages[name])==length and all(type(c) is int and 0<=c<N for c in messages[name])
 for spec in GROUPS.values():
  ref=messages[spec['members'][0]][16:16+spec['capacity']]
  assert all(messages[name][16:16+spec['capacity']]==ref for name in spec['members'])
  assert len({messages[name][16+spec['capacity']] for name in spec['members']})>1
 alphabets=load(out/'generated/EXPANDED_ALPHABETS.json')['alphabets'];hs=load(out/'generated/BODY_PREFIXES.json')['hypotheses']
 counts=Counter();groups=defaultdict(Counter);orders=defaultdict(Counter);rows=[];keys={};event_constraints=post=0
 for a in alphabets:
  P=a['characters']
  for h in hs:
   row={'alphabet_id':a['id'],'hypothesis_id':h['id'],'group':h['group'],'frame':FRAME,
    'source_origin_count':len(h['origins']),'unsupported_positions':[{'index':i,'character':ch,'codepoint':'U+%04X'%ord(ch)} for i,ch in enumerate(h['text']) if ch not in P]}
   if row['unsupported_positions']:status='UNSUPPORTED'
   elif time.monotonic()-start>3600:status='UNKNOWN_CAPPED'
   else:
    values=messages[h['members'][0]][16:16+h['length']];ranks=[P.index(ch) for ch in h['text']]
    got=derive(ranks,values);row['crib']=h['text'];row['derivation']=got;status=got['status']
    event_constraints+=len(got['events']);post+=got['post_key_constraints']
    if status=='CRIB_HIT':
     wire,_,_,_=encode_ranks(ranks,got['key4']);assert wire==values
     assert decode(values,P,got['key4'])[0]==h['text']
     identity=(a['id'],tuple(got['primitive_key']),FRAME)
     if identity not in keys:keys[identity]={'key_id':'SPH4-K%03d'%(len(keys)+1),'alphabet_id':a['id'],
      'key4':got['key4'],'primitive_key':got['primitive_key'],'primitive_period':got['primitive_period'],'frame':FRAME,'origins':[]}
     keys[identity]['origins'].append({'hypothesis_id':h['id'],'group':h['group'],'crib_length':h['length'],'key4':got['key4'],'source_origins':h['origins']})
   row['status']=status;counts[status]+=1;groups[h['group']][status]+=1;orders[a['id']][status]+=1;rows.append(row)
 outputs=[];checks=0;Pmap={a['id']:a['characters'] for a in alphabets}
 for key in keys.values():
  P=Pmap[key['alphabet_id']];K=key['key4']
  for name,values in messages.items():
   body,end,clock=decode(values[16:],P,K);wire,encend,encclock,_=encode(body,P,K)
   assert wire==values[16:] and end==encend and clock==encclock==len(values)-16
   assert values[:16]+wire==values;checks+=1
   imposed=[o for o in key['origins'] if name in GROUPS[o['group']]['members']]
   for origin in imposed:
    h=next(h for h in hs if h['id']==origin['hypothesis_id']);assert body.startswith(h['text'])
   cut=max((o['crib_length'] for o in imposed),default=0)
   outputs.append({'key_id':key['key_id'],'alphabet_id':key['alphabet_id'],'key4':K,'message':name,
    'opaque_metadata16':values[:16],'body':body,'uncribbed_start':cut,'uncribbed':body[cut:],
    'ordinary_BODY_reencryption':True,'verbatim_metadata_passthrough':True,'header_plaintext_credit':0,
    'actual_reading':'COMPUTED_UNREAD'})
 save(out/'generated/TRIAL_ROWS.json',{'rows':rows});save(out/'generated/COMPLETE_KEYS.json',list(keys.values()))
 save(out/'generated/BODY_OUTPUTS.json',{'outputs':outputs})
 account={'nominal':30*8,'status_counts':dict(counts),'by_group':{k:dict(v) for k,v in groups.items()},
  'by_alphabet':{k:dict(v) for k,v in orders.items()},'eligible_tuple_checks':sum(counts[k] for k in ('CONTRADICT','CRIB_HIT','UNIDENTIFIED')),
  'whole_event_constraints':event_constraints,'post_four_slot_constraints':post,'fixed_period':4,
  'source_origins':56,'source_hypotheses':8,'source_internal_aliases_zero_new_credit':48,
  'unique_complete_key_identities':len(keys),'complete_crib_hit_tuples':counts['CRIB_HIT'],
  'prior_negative_reuses':0,'unidentified':counts['UNIDENTIFIED'],'capped':counts['UNKNOWN_CAPPED'],
  'generated_bodies':len(outputs),'ordinary_BODY_reencryption_checks':checks,'header_plaintext_credit':0,
  'actually_read_bodies':0,'reading_credit':0}
 assert sum(counts.values())==240
 status='CRIB_HIT_READING_PENDING' if keys else 'UNCLEAR_MISSING_OR_CAP' if counts['UNIDENTIFIED'] or counts['UNKNOWN_CAPPED'] else 'NOTHING'
 save(out/'ACCOUNTING.json',account)
 source=Path(__file__).read_bytes();assert sha(source)==prep['source_sha256']
 save(out/'RESULT.json',{'schema':'sampo_period4_body_hutton83_v1','date':'2026-10-12','status':status,'actual_runs':1,
  'source':prep['source'],'source_sha256':prep['source_sha256'],'source_format':fmt(source),'source_unchanged_after_controls_canonical':True,
  'canonical':{'path':EYE,**EYE_PIN},'rule':RULE,'counts':account,
  'source_reference':'SOURCE_PREPARATION/INPUTS pin references; full variants/prefixes/trial witnesses ignored/generated',
  'reading':'COMPUTED_UNREAD_PENDING_ACTUAL_READING' if outputs else 'No hits/outputs/actual reading credit',
  'scope':'Exact fixed P/Sampo source/K4/fresh body-reset tuple only; metadata remains opaque, no whole-family exclusion or independent shared-opening confirmation',
  'runtime_seconds':round(time.monotonic()-start,6),'python_version':sys.version})
 save(out/'READING.json',{'status':'COMPUTED_UNREAD' if outputs else 'NO_OUTPUTS','actually_read_bodies':0,
  'unread_bodies':len(outputs),'coherent_bodies':0,'header_plaintext_credit':0,'original_computed_flags_immutable':True})
 (out/'KEY_TRIAL_ROWS.md').write_text('# Sampo period4 body-reset Hutton2\n\nStatus: '+status+'.\n\n'
  'Fixed exactP book and keyphase0 at c16. All16 leading labels remain opaque. Complete K4/primitive identities, literal source origins, residual trajectories/missing slots/contradictions are in manifest-pinned ignored generated/TRIAL_ROWS.json. Body outputs, if any, require actual suffix reading.\n\n'
  'Counts:'+json.dumps(dict(counts),sort_keys=True)+'. Unique complete keys:'+str(len(keys))+'. Generated/ordinarily reencrypted bodies:'+str(len(outputs))+'. Actual reading/header plaintext credit:0.\n',encoding='utf-8',newline='\n')
 write_manifest(out)
 print(json.dumps({'stage':'run','status':status,'counts':dict(counts),'events':event_constraints,'post_four':post,
  'keys':len(keys),'outputs':len(outputs),'BODY_reencryptions':checks,'reading_credit':0,'header_plaintext_credit':0}))

def verify(out):
 obj=load(out/'MANIFEST.json')
 for row in obj['files']:
  actual=pin(out/row['path']);assert all(actual[k]==row[k] for k in ('bytes','sha256')),row['path']
 assert sum(p['bytes'] for p in obj['files'])==obj['total_bytes']
 print(json.dumps({'stage':'verify','status':'PASS','manifest':pin(out/'MANIFEST.json'),
  'verified_files':len(obj['files']),'total_bytes':obj['total_bytes'],'reran_experiment':False}))

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path('.'))
 parser.add_argument('--out',type=Path,required=True);parser.add_argument('--stage',choices=('prepare','run','verify','manifest'),required=True)
 args=parser.parse_args();root=args.root.resolve();out=args.out.resolve()
 if args.stage=='prepare':prepare(root,out)
 elif args.stage=='run':run(root,out)
 elif args.stage=='manifest':write_manifest(out)
 else:verify(out)
if __name__=='__main__':main()
