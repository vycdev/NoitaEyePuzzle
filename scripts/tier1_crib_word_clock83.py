#!/usr/bin/env python3
"""Fixed83 LUMIKKI space-word-clock: analytical a,b cribs; stdlib Tier1.

No old code imports/execution, optimizer, source fetch or ciphertext access in
prepare. Source-only overlap certificates use the literal supplied crib clock,
not Eye residuals or invented word boundaries. run is the one canonical pass.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import gzip
import hashlib
import io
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
OLD_SOURCE='scripts/tier1_crib_lfsr_mask83.py'
OLD_BASE='results/tier1_crib_lfsr_mask83_20261011/'
OLD_PATHS=(OLD_SOURCE,)+(tuple(OLD_BASE+x for x in ('INPUTS.json','RESULT.json','ACCOUNTING.json','KEY_TRIAL_ROWS.md')))
OLD_PINS={OLD_SOURCE:'24a3b3128aebec721781705ecbc96c35c71c3f3f22ae44bf10f30c4d96668bd0',
 OLD_BASE+'INPUTS.json':'00616d66b6ebb8e64750ff3054c14959616f87f0aa7c23a32bfe6dda303d231d',
 OLD_BASE+'RESULT.json':'c5c804184acc45a32bb8449551520d484ecb32da30c82b0f85810c1539f744b4',
 OLD_BASE+'ACCOUNTING.json':'671898965630d3a1af570a9a7766c6dcc3a5f85c66cdb77b3c39791599ad430f',
 OLD_BASE+'KEY_TRIAL_ROWS.md':'247cfd150bf0d39755705a72fa9634c4fcd0620a43f3796512f2a589d06ae3a6'}
EYE='data/derived/messages.json'
EYE_PIN={'bytes':834847,'sha256':'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS=(99,103,118,102,137,124,119,120,114)
GROUPS={'G24':{'capacity':24,'members':['east1','west1','east2']},
 'G20':{'capacity':20,'members':['east4','west4','east5']}}
FRAME='c0_metadata_c1_text_event0_header15_body_clock15_carried_common_reset'
GEN=(('G01','TERVETULOA MATKAAJA'),('G02','HYVÄÄ PÄIVÄÄ, ETSIJÄ'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILMÄN SALAISUUS'),
 ('G05','WELCOME TO THE WORLD'),('G06','GREETINGS, TRAVELLER'),
 ('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA'))
RULE={
 'cipher':'Own space-word-clock83 adaptation; historical Ragbaby specification/author use unverified',
 'alphabet':'Fixed original29 plus P83-030, complete exact orders; no membership/order change or unsupported-text repair',
 'book':'C=stableunique(LUMIKKI+P); B[j]=index_P(C[j]), a permutation',
 'key':'Complete a!=0,b mod83; no free residues/deck entries; one supplied book',
 'clock':'Reset w=r=0. Before emission u=w+r. After literal SPACE increment w and reset r; after any other character increment r, including punctuation/digits',
 'encoder':'y=index_P(C[(index_P(p)+b+a*u)mod83])',
 'inverse':'p=P[(index_C(P[y])-b-a*u)mod83], using prestate; only then update w,r from recovered p',
 'identification':'For every length>=2 crib u0=0,u1=1. h[t]=index_C(P[y[t]])-index_P(crib[t]) mod83; b=h0,a=h1-h0. a0 is outside family; singleton identifies b only and leaves a UNKNOWN',
 'framing':FRAME,
 'header':'c0 retained opaque metadata; c1 text event0; c1..c15 text header, body c16 carries recovered word/run state; common a,b/book/reset across messages',
 'texts':'All unchanged598 SOC76/GEN16/KOC288/CASE32/GRM186 group/text hypotheses; capacities24/20, G03 length22 and G04 length21 never trimmed',
 'overlap':'Source-only common homogeneous reversible annihilator degree<=5 for constant1 and entire literal crib u implies every b+a*u mask obeys it on that crib. Only exact prior SOC/GEN/KOC P/book/text/frame scope may preclude. No claim of an infinite decoder alias from a finite schedule',
 'certificate_limits':'Modest degrees1..5, unique coefficient systems only. Source-clock consistent rank gaps and last-tap0 are not filled or claimed as preclusions. Certificates of degree1/2 multiply their recurrence polynomial by (x-1) to degree3 so the old degree3 exhaustive contradiction receipt applies without new old-source access',
 'old_scope':'Named old c1-LFSR source and INPUTS/RESULT/ACCOUNTING/KEY_TRIAL_ROWS are read-only equations/negative scope; never import or execute. No extra Quagmire/progressive source reads',
 'structural_limits':'Ordinary83 reversible substitution permits adjacent repeats; no universal no-repeat, mod101, scalar isomorph or Noita author claim. Arbitrary SPACE histories are not identified with a time-only mask',
 'result':'Consistent complete crib key is CRIB_HIT only. Shared identical openings repeat constraints. SIGNAL requires coherent uncribbed Finnish/English and all-nine ordinary reencryption',
 'controls':'Four fresh exact a,b/fulltext controls plus independent prefix-count inverse, leading/double/trailing SPACE, punctuation, unequal words, a0, empty/singleton/reset/header15carry/time-clock distinction/corruption before canonical',
 'limits':'All-nine already exposed; Tier1 deterministic exploratory work, no fitted unknown-key recovery/blinding/null/scoring/statistics/freeze/review/map/source fetch/login/private/truth/scratch/broad searches/old code execution',
 'ownership':['scripts/tier1_crib_word_clock83.py','results/tier1_crib_word_clock83_20261012/'],
 'budget_seconds':3600,'caps':'Capped/unprocessed work UNKNOWN; no broad family exclusion',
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
 C=unique(WORD+P);B=[P.index(c) for c in C];inverse=[C.index(c) for c in P]
 assert len(C)==N and sorted(B)==list(range(N))
 return C,B,inverse

def clocks(text,state=(0,0)):
 w,r=state;states=[]
 for ch in text:
  states.append({'w':w,'r':r,'u':w+r})
  if ch==' ':w+=1;r=0
  else:r+=1
 return states,(w,r)
def encode(text,P,B,a,b,state=(0,0)):
 w,r=state;wire=[]
 for ch in text:
  wire.append(B[(P.index(ch)+b+a*(w+r))%N])
  if ch==' ':w+=1;r=0
  else:r+=1
 return wire,(w,r)
def decode(values,P,inverse,a,b,state=(0,0)):
 w,r=state;text=[]
 for y in values:
  assert type(y) is int and 0<=y<N
  ch=P[(inverse[y]-b-a*(w+r))%N];text.append(ch)
  if ch==' ':w+=1;r=0
  else:r+=1
 return ''.join(text),(w,r)
def prefix_clock(prefix):return prefix.count(' ')+len(prefix.rsplit(' ',1)[-1])
def oracle_encode(text,P,C,a,b):
 return [P.index(C[(P.index(ch)+b+a*prefix_clock(text[:t]))%N]) for t,ch in enumerate(text)]
def oracle_decode(values,P,C,a,b):
 prefix=''
 for y in values:
  u=prefix_clock(prefix)
  matches=[ch for ch in P if P.index(C[(P.index(ch)+b+a*u)%N])==y]
  assert len(matches)==1;prefix+=matches[0]
 return prefix

def derive(text,values,P,inverse):
 assert len(text)==len(values)
 schedule,_=clocks(text)
 h=[(inverse[y]-P.index(ch))%N for ch,y in zip(text,values)]
 if len(text)<2:
  return {'status':'UNIDENTIFIED_SHORT_CRIB','b':h[0] if h else None,'a':None,
   'free_residues':1 if h else 2,'h':h,'clock':schedule,'events':[]}
 assert schedule[0]['u']==0 and schedule[1]['u']==1
 b=h[0];a=(h[1]-h[0])%N
 if a==0:
  return {'status':'OUTSIDE_A_ZERO','a':a,'b':b,'free_residues':0,
   'h_identification':h[:2],'clock_identification':schedule[:2],'events':[],
   'identification_constraints':2,'post_identification_constraints':0}
 events=[];first=None
 for t,(ch,y,ht,st) in enumerate(zip(text,values,h,schedule)):
  expected=(b+a*st['u'])%N
  event={'event':t,'canonical_index':t+1,'character':ch,'plaintext_rank':P.index(ch),
   'observed_label':y,'clock':st,'residual':ht,'expected_mask':expected,'agrees':ht==expected}
  events.append(event)
  if ht!=expected and first is None:first=event
 return {'status':'CRIB_HIT' if first is None else 'CONTRADICT','a':a,'b':b,
  'free_residues':0,'h':h,'clock':schedule,'events':events,
  'identification_constraints':2,'post_identification_constraints':len(text)-2,
  'first_contradiction':first,'complete_key':True}

# Tiny source-only finite-clock system. It never sees Eye labels/residuals.
def solve_unique(rows,rhs,d):
 matrix=[[(v%N) for v in row]+[y%N] for row,y in zip(rows,rhs)]
 pivots=[];nextrow=0
 for col in range(d):
  k=next((i for i in range(nextrow,len(matrix)) if matrix[i][col]),None)
  if k is None:continue
  matrix[nextrow],matrix[k]=matrix[k],matrix[nextrow]
  factor=pow(matrix[nextrow][col],-1,N)
  matrix[nextrow]=[(x*factor)%N for x in matrix[nextrow]]
  for j in range(len(matrix)):
   if j!=nextrow:
    factor=matrix[j][col]
    matrix[j]=[(x-factor*y)%N for x,y in zip(matrix[j],matrix[nextrow])]
  pivots.append(col);nextrow+=1
 bad=next((r for r in matrix if not any(r[:d]) and r[-1]),None)
 if bad:return {'status':'INCONSISTENT','rank':nextrow,'reduced_contradiction':bad}
 if nextrow<d:return {'status':'SOURCE_CERTIFICATE_RANK_GAP','rank':nextrow,'free_coefficients':d-nextrow}
 solution=[0]*d
 for i,col in enumerate(pivots):solution[col]=matrix[i][-1]
 return {'status':'UNIQUE','rank':d,'taps':solution}
def multiply_x_minus_one(taps):
 # Q=x^d-t1*x^(d-1)-...-td, multiplied by(x-1).
 coeff=[1]+[(-x)%N for x in taps];product=[0]*(len(coeff)+1)
 for i,c in enumerate(coeff):product[i]=(product[i]+c)%N;product[i+1]=(product[i+1]-c)%N
 return [(-x)%N for x in product[1:]]
def certificate(text):
 states,_=clocks(text);u=[s['u']%N for s in states];degrees=[];found=None
 for d in range(1,6):
  rows=[[u[t-j] for j in range(1,d+1)] for t in range(d,len(u))]
  rhs=u[d:];rows.append([1]*d);rhs.append(1)
  sol=solve_unique(rows,rhs,d);degrees.append({'degree':d,**sol})
  if sol['status']=='UNIQUE' and sol['taps'][-1]!=0 and found is None:
   taps=sol['taps'][:]
   while len(taps)<3:taps=multiply_x_minus_one(taps)
   assert 3<=len(taps)<=5 and taps[-1]!=0 and sum(taps)%N==1
   assert all(u[t]==sum(taps[j-1]*u[t-j] for j in range(1,len(taps)+1))%N for t in range(len(taps),len(u)))
   found={'source_degree':d,'source_taps':sol['taps'],'prior_degree':len(taps),'prior_taps':taps,
    'last_tap_nonzero':True,'constant_one_annihilated':True,'whole_literal_clock_annihilated':True,
    'clock_equations':len(u)-len(taps)}
 return {'u':u,'degrees':degrees,'certificate':found,
  'scope':'Entire literal finite crib only; no infinite word-clock/time-mask decoder equivalence'}

def make_hypotheses(packets,crib_note):
 # GEN literals are validated against the current exact named source note.
 matches=re.findall(r'^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$',crib_note,re.M)
 assert [(gid,text) for gid,text,n in matches]==list(GEN)
 assert all(len(text)==int(n) for gid,text,n in matches)
 out=[]
 def add(f,row,g):
  text=row['text'];assert row.get('length_codepoints',len(text))==len(text)
  out.append({'id':f+'-'+row['id']+'-'+g,'origin':f,'origin_id':row['id'],
   'group':g,'members':GROUPS[g]['members'],'capacity':GROUPS[g]['capacity'],
   'text':text,'length':len(text),'UTF8_sha256':sha(text.encode('utf-8')),
   'source_instance_ids':row.get('source_instance_ids',[]),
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

def scope_check(snaps,alphabets,hs):
 old_input=load(snaps[OLD_BASE+'INPUTS.json']);old_result=load(snaps[OLD_BASE+'RESULT.json'])
 old_account=load(snaps[OLD_BASE+'ACCOUNTING.json']);old_rows=snaps[OLD_BASE+'KEY_TRIAL_ROWS.md'].read_text(encoding='utf-8')
 assert old_result['status']=='NOTHING' and old_result['actual_runs']==1
 assert old_input['catalog_count']==30 and old_input['crib_hypotheses']==380 and WORD in old_input['literal_words']
 assert old_input['rule']['framing']==FRAME and old_result['source']['sha256']==OLD_PINS[OLD_SOURCE]
 assert old_result['counts']['eligible_base_rows']==34732 and old_account['eligible_base_hypotheses']==34732
 for d in ('3','4','5'):
  assert old_result['by_degree'][d]['CONTRADICTION']==34732
  assert not any(old_result['by_degree'][d].get(k,0) for k in ('UNIDENTIFIED_RANK','UNIDENTIFIED_NO_NONBASIS','OUTSIDE_LAST_TAP_ZERO','MINIMAL_COMPLETE_CRIB_HIT','COMPLETE_MINIMALITY_UNCLEAR','PRIOR_QUAGMIRE_CONTRADICTION'))
 old_named={p['path']:p for p in old_input['inputs']}
 for rel in (REG,SUP,PACKETS['SOC'],PACKETS['KOC']):
  assert pin(snaps[rel])['sha256']==old_named[rel]['sha256']
 old_table={}
 for line in old_rows.splitlines():
  fields=[x.strip() for x in line.split('|')[1:-1]]
  if len(fields)==14 and fields[1]==WORD:
   old_table[(fields[0],fields[2])]=int(fields[4])
 assert len(old_table)==90
 for a in alphabets:
  P=a['characters']
  for f in ('SOC','GEN','KOC'):
   eligible=sum(h['length']<=h['capacity'] and set(h['text'])<=set(P) for h in hs if h['origin']==f)
   assert old_table[(a['id'],f)]==eligible
 return {'status':'EXACT_SCOPE_MATCH','old_source_pin':OLD_PINS[OLD_SOURCE],
  'same_book':WORD,'same_catalog':30,'same_frame':FRAME,'covered_origins':['SOC','GEN','KOC'],
  'uncovered_origins':['CASE','GRM'],'old_degree3_4_5_all_eligible_contradictions':34732,
  'old_LUMIKKI_per_alphabet_origin_table_checked':90,
  'prior_negative_reuse_requires':'Whole literal u/constant1 reversible certificate plus exact eligible P/book/text/group/frame',
  'old_code_imported_or_executed':False,'extra_old_sources_read':False}

def control_checks(alphabets):
 catalog={a['id']:a for a in alphabets};records=[]
 tests=(('P83-015',1,9,'WELCOME TO A QUIET FOREST. A traveller reads two lines, then opens the smallest box.','EN'),
 ('P83-016',20,0,' Tervetuloa matkaaja. Tässä on vanha kirje, joka näyttää uuden tien kotiin. ','FI'),
 ('P83-025',41,37,'Read 7 words, then TWO more. A traveller walks into a forest and finds a small key.','mixed-case EN'),
 ('P83-011',82,82,'Hyvää päivää, etsijä. A quiet letter tells the traveller where an old forest begins.','FI/EN'))
 for aid,a,b,text,language in tests:
  item=catalog[aid];P=item['characters'];C,B,inv=book(P)
  wire,state=encode(text,P,B,a,b);assert wire==oracle_encode(text,P,C,a,b)
  key=derive(text[:24],wire[:24],P,inv)
  assert key['status']=='CRIB_HIT' and key['a']==a and key['b']==b
  decoded,end=decode(wire,P,inv,a,b);assert decoded==oracle_decode(wire,P,C,a,b)==text and end==state
  assert encode(decoded,P,B,key['a'],key['b'])[0]==wire
  header,hs=encode(text[:15],P,B,a,b);body,bs=encode(text[15:],P,B,a,b,hs)
  assert header+body==wire and bs==state
  dh,ds=decode(wire[:15],P,inv,a,b);db,de=decode(wire[15:],P,inv,a,b,ds)
  assert dh+db==text and de==state
  assert encode(text,P,B,a,b)[0]==wire
  corrupted=wire[:24];corrupted[-1]=(corrupted[-1]+1)%N
  assert derive(text[:24],corrupted,P,inv)['status']=='CONTRADICT'
  records.append({'alphabet':aid,'a':a,'b':b,'language':language,'plaintext':text,
   'wire':wire,'crib':text[:24],'exact_key':True,'exact_fulltext':True,
   'ordinary_reencryption':True,'independent_inverse':True,'header15_clock_carry':True,'corruption_rejected':True})
 P=catalog['P83-015']['characters'];C,B,inv=book(P)
 for text,expected in ((' A  B ',[0,1,2,2,3,4]),('AB C DEF',[0,1,2,1,2,2,3,4]),
                       ('A1,. B!',[0,1,2,3,4,1,2]),('',[]),(' ',[0]),('A',[0])):
  states,state=clocks(text);assert [s['u'] for s in states]==expected
  assert expected==[prefix_clock(text[:t]) for t in range(len(text))]
  wire,end=encode(text,P,B,7,19);plain,ds=decode(wire,P,inv,7,19)
  assert plain==oracle_decode(wire,P,C,7,19)==text and end==ds==state
  short=derive(text,wire,P,inv)
  if len(text)<2:assert short['status']=='UNIDENTIFIED_SHORT_CRIB'
  else:assert short['status']=='CRIB_HIT' and short['a']==7 and short['b']==19
 zero_text='A  quiet letter.';zw,_=encode(zero_text,P,B,0,13)
 assert derive(zero_text,zw,P,inv)['status']=='OUTSIDE_A_ZERO'
 assert decode(zw,P,inv,0,13)[0]==zero_text
 text='AB CD EFG H';u=[s['u'] for s in clocks(text)[0]]
 time_wire=[B[(P.index(ch)+11+7*t)%N] for t,ch in enumerate(text)]
 word_wire,_=encode(text,P,B,7,11)
 assert u!=list(range(len(text))) and word_wire!=time_wire
 # No-repeat is not guaranteed: first ranks7 then0 compensate the clock gain7.
 repeats,_=encode(P[7]+P[0],P,B,7,11);assert repeats[0]==repeats[1]
 inverse_cases=0
 for item in alphabets:
  P=item['characters'];C,B,inv=book(P)
  for rank in range(N):
   text=P[rank];wire,state=encode(text,P,B,17,43,(2,7))
   got,end=decode(wire,P,inv,17,43,(2,7));assert got==text and end==state
   inverse_cases+=1
 # Certificate controls use source-only literal schedules.
 cert=certificate('ABCDEFGHIJKLMNOPQRSTUVWX')['certificate']
 assert cert and cert['source_taps']==[2,82] and cert['prior_taps']==[3,80,1]
 nonlinear=certificate('AB C DEF GH IJKL MN OPQ')['certificate'];assert nonlinear is None
 return {'status':'PASS_BEFORE_CANONICAL','four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,
  'known_key_controls':records,'all83_single_character_inverse_cases':inverse_cases,
  'leading_double_trailing_SPACE_punctuation_digits_unequal_words':'PASS',
  'empty_singleton_a0_identification_boundary':'PASS','reset_header15_wordstate_carry':'PASS',
  'independent_prefix_count_encoder_and_candidate_character_inverse':'PASS',
  'time_clock_distinction':{'text':'AB CD EFG H','u':u,'time_wire_differs':True},
  'source_only_annihilator_certificate_controls':'PASS','ordinary_adjacent_repeat_counterexample':repeats,
  'fresh_control_oracle_scope':'Synthesized implementation controls; no fitted recovery or blindness claim'}

def snapshot(root,out,rel,i):
 raw=(root/rel).read_bytes();target=out/'generated'/('INPUT_%02d_%s'%(i,Path(rel).name))
 target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 if rel in OLD_PINS:assert sha(raw)==OLD_PINS[rel]
 return {'source':rel,'snapshot':target.relative_to(out).as_posix(),'bytes':len(raw),'sha256':sha(raw)}

def prepare(root,out):
 assert not (out/'PREPARED.json').exists(),'Use a fresh --out; do not overwrite'
 source=Path(__file__).resolve();source_raw=source.read_bytes()
 pins=[snapshot(root,out,rel,i) for i,rel in enumerate(CONTEXT+(REG,SUP)+tuple(PACKETS.values())+OLD_PATHS,1)]
 snaps={p['source']:out/p['snapshot'] for p in pins}
 alphabets=load(snaps[REG])['alphabets']+load(snaps[SUP])['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:
  assert sha(a['characters'].encode('utf-8'))==a['UTF8_sha256']
  a['C'],a['B'],a['inverse']=book(a['characters'])
 hs=make_hypotheses({f:load(snaps[rel]) for f,rel in PACKETS.items()},snaps['notes/CRIB_ATTACK_PLAN.md'].read_text(encoding='utf-8'))
 scope=scope_check(snaps,alphabets,hs)
 cache={};details=[];precluded=[];by_origin=Counter();certified_hypotheses=0
 for h in hs:
  text=h['text']
  if text not in cache:cache[text]=certificate(text)
  info=cache[text];cert=info['certificate']
  details.append({'hypothesis_id':h['id'],'origin':h['origin'],'group':h['group'],'text':text,**info})
  if cert:certified_hypotheses+=1
  if cert and h['origin'] in ('SOC','GEN','KOC') and h['length']<=h['capacity']:
   for a in alphabets:
    if set(text)<=set(a['characters']):
     row={'alphabet_id':a['id'],'hypothesis_id':h['id'],'origin':h['origin'],
      'prior_degree':cert['prior_degree'],'prior_taps':cert['prior_taps'],
      'scope':FRAME,'old_book':WORD,'old_receipt':OLD_BASE+'RESULT.json',
      'new_Eye_access_or_check_credit':0,'preclusion':'Every b+a*u residual mask obeys the recorded recurrence throughout this crib; exact old degree3..5 contradiction covers it'}
     precluded.append(row);by_origin[h['origin']]+=1
 overlap={'status':'SOURCE_ONLY_COMPLETE','scope_check':scope,'degrees_menu':[1,2,3,4,5],
  'unique_literal_text_clocks':len(cache),'unchanged_hypotheses':598,
  'certified_hypotheses_including_unsupported':certified_hypotheses,
  'precluded_eligible_exact_tuples':len(precluded),'precluded_by_origin':dict(by_origin),
  'preclusions':precluded,'canonical_access':False,'new_Eye_check_credit':0,
  'limits':'Only unique common reversible certificates used. A finite matching clock is a necessary-condition preclusion, not an infinite decoder alias. Rank gaps/uncertified schedules are left unclaimed; CASE/GRM prior reuses0'}
 checked=control_checks(alphabets)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(source_raw)
 save(out/'ALPHABETS.json',{'alphabets':alphabets})
 save(out/'HYPOTHESES.json',{'hypotheses':hs})
 save(out/'generated/OVERLAP_CERTIFICATES.json',{'source_only_certificates':details})
 save(out/'OVERLAP.json',overlap);save(out/'CONTROLS.json',checked);save(out/'ASSUMPTIONS.json',RULE)
 save(out/'INPUTS.json',{'inputs':pins,'canonical_not_opened':True,'canonical_expected_from_prior_exposure':EYE_PIN,
  'executed_source_snapshot':'generated/EXECUTED_SOURCE.py','owned_paths':RULE['ownership']})
 save(out/'PREPARED.json',{'status':'CONTROLS_PASS_BEFORE_CANONICAL','source':pin(source),
  'source_sha256':sha(source_raw),'orders':30,'hypotheses':598,'complete_key_controls':4,
  'source_only_preclusions':len(precluded),'canonical_opened':False})
 print(json.dumps({'stage':'prepare','status':'PASS','orders':30,'hypotheses':598,
  'controls':4,'source_only_preclusions':len(precluded),'by_origin':dict(by_origin),
  'certified_hypotheses_including_unsupported':certified_hypotheses,'source_sha256':sha(source_raw)},ensure_ascii=True))

def manifest(out):
 paths=[p for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
 rows=[pin(p,p.relative_to(out).as_posix()) for p in paths]
 save(out/'MANIFEST.json',{'files':rows,'total_bytes':sum(p['bytes'] for p in rows),
  'source_unchanged_after_controls_and_actual':True,
  'ignored_generated':'All raw inputs, executed source, source-only detailed certificates, full trial rows and plaintext handoff under generated/',
  'dependencies':'Python3 standard library only; no random seed or package install',
  'fresh_out_commands':[
   'python scripts/tier1_crib_word_clock83.py --root . --out results/tier1_crib_word_clock83_REGEN --stage prepare',
   'python scripts/tier1_crib_word_clock83.py --root . --out results/tier1_crib_word_clock83_REGEN --stage run',
   'python scripts/tier1_crib_word_clock83.py --out results/tier1_crib_word_clock83_REGEN --stage verify']})

def run(root,out):
 start=time.monotonic();prep=load(out/'PREPARED.json')
 assert prep['status']=='CONTROLS_PASS_BEFORE_CANONICAL' and not (out/'RESULT.json').exists()
 assert sha(Path(__file__).read_bytes())==prep['source_sha256']
 assert load(out/'CONTROLS.json')['status']=='PASS_BEFORE_CANONICAL'
 for p in load(out/'INPUTS.json')['inputs']:
  got=pin(out/p['snapshot']);assert all(got[k]==p[k] for k in ('bytes','sha256'))
 overlap=load(out/'OVERLAP.json');skip={(r['alphabet_id'],r['hypothesis_id']):r for r in overlap['preclusions']}
 # First canonical access occurs after source/control/overlap milestones.
 raw=(root/EYE).read_bytes();assert {'bytes':len(raw),'sha256':sha(raw)}==EYE_PIN
 (out/'generated/INPUT_CANONICAL_messages.json').write_bytes(raw)
 records=json.loads(raw.decode('utf-8-sig'))['messages'];assert set(records)==set(NAMES)
 messages={name:records[name]['values'] for name in NAMES}
 for name,n in zip(NAMES,LENGTHS):
  assert len(messages[name])==n and all(type(c) is int and 0<=c<N for c in messages[name])
 for g in GROUPS.values():
  ref=messages[g['members'][0]][1:1+g['capacity']]
  assert all(messages[name][1:1+g['capacity']]==ref for name in g['members'])
  assert len({messages[name][1+g['capacity']] for name in g['members']})>1
 alphabets=load(out/'ALPHABETS.json')['alphabets'];hs=load(out/'HYPOTHESES.json')['hypotheses']
 counts=Counter();origins=defaultdict(Counter);orders=defaultdict(Counter);keys=[];cache={}
 ident=post=events=0;newtuple=whole=0
 target=(out/'generated/TRIAL_ROWS.jsonl.gz').open('wb')
 zipper=gzip.GzipFile(filename='',fileobj=target,mode='wb',mtime=0)
 stream=io.TextIOWrapper(zipper,encoding='utf-8',newline='\n')
 try:
  for item in alphabets:
   P=item['characters'];inv=item['inverse']
   for h in hs:
    row={'alphabet_id':item['id'],'hypothesis_id':h['id'],'origin':h['origin'],
     'group':h['group'],'text':h['text'],'frame':FRAME}
    absent=[{'index':i,'character':c,'codepoint':'U+%04X'%ord(c)} for i,c in enumerate(h['text']) if c not in P]
    over=h['length']>h['capacity'];row['unsupported_positions']=absent;row['overcapacity']=over
    identity=(item['id'],h['id'])
    if absent or over:
     status='UNSUPPORTED_AND_OVERCAPACITY' if absent and over else 'UNSUPPORTED' if absent else 'OVERCAPACITY'
    elif identity in skip:
     status='PRIOR_LFSR_PRECLUSION';row['prior']=skip[identity]
    elif time.monotonic()-start>3600:
     status='UNKNOWN_CAPPED'
    else:
     ck=(item['id'],h['group'],h['text'])
     if ck in cache:
      status='EXACT_CURRENT_ALIAS';row['alias_of']=cache[ck]['hypothesis_id']
     else:
      got=derive(h['text'],messages[h['members'][0]][1:1+h['length']],P,inv)
      row['derived_key']=got;status=got['status'];newtuple+=1
      ident+=got.get('identification_constraints',0);post+=got.get('post_identification_constraints',0)
      if got['events']:whole+=1;events+=len(got['events'])
      cache[ck]=row
      if status=='CRIB_HIT':keys.append({'alphabet':item,'hypothesis':h,'key':got})
    row['status']=status;counts[status]+=1;origins[h['origin']][status]+=1;orders[item['id']][status]+=1
    stream.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
 finally:
  stream.close();target.close()
 outputs=[];reencode=0
 for hit in keys:
  item,h,key=hit['alphabet'],hit['hypothesis'],hit['key'];P=item['characters'];B=item['B'];inv=item['inverse'];a,b=key['a'],key['b']
  for name,values in messages.items():
   full,fs=decode(values[1:],P,inv,a,b);header,hs_state=decode(values[1:16],P,inv,a,b)
   body,bs=decode(values[16:],P,inv,a,b,hs_state);assert header+body==full and fs==bs
   encoded,es=encode(full,P,B,a,b);eh,he=encode(header,P,B,a,b);eb,be=encode(body,P,B,a,b,he)
   assert [values[0]]+encoded==values and eh==values[1:16] and eb==values[16:] and es==be==fs
   if name in h['members']:assert full.startswith(h['text'])
   reencode+=3
   outputs.append({'alphabet_id':item['id'],'hypothesis_id':h['id'],'message':name,
    'a':a,'b':b,'metadata_c0':values[0],'full':full,'header15':header,'body':body,
    'header_end_wordstate':list(hs_state),'final_wordstate':list(fs),
    'uncribbed':full[h['length']:] if name in h['members'] else full,
    'ordinary_full_header_body_reencryption':True,'actual_reading':'PENDING_ROOT_HANDOFF'})
 save(out/'generated/COMPLETE_KEYS.json',[{'alphabet_id':h['alphabet']['id'],'hypothesis_id':h['hypothesis']['id'],
  'a':h['key']['a'],'b':h['key']['b'],'free_residues':0} for h in keys])
 save(out/'generated/READING_HANDOFF.json',{'status':'PENDING_ACTUAL_READING' if outputs else 'NO_OUTPUTS','outputs':outputs})
 account={'nominal':30*598,'status_counts':dict(counts),'by_origin':{k:dict(v) for k,v in origins.items()},
  'by_alphabet':{k:dict(v) for k,v in orders.items()},'source_only_prior_preclusions':counts['PRIOR_LFSR_PRECLUSION'],
  'prior_preclusion_new_Eye_check_credit':0,'new_eligible_tuple_checks':newtuple,
  'new_nonzero_a_whole_crib_checks':whole,'new_identification_constraints':ident,
  'new_post_identification_constraints':post,'new_whole_event_constraints':events,
  'current_aliases':counts['EXACT_CURRENT_ALIAS'],'unknown_capped':counts['UNKNOWN_CAPPED'],
  'unknown_cipher_key_entries':0,'complete_crib_hits':len(keys),'full_outputs':len(outputs),
  'ordinary_full_header_body_reencoding_checks':reencode,'actually_read_outputs':0,'reading_credit':0}
 assert sum(counts.values())==account['nominal']
 assert newtuple==counts['CONTRADICT']+counts['OUTSIDE_A_ZERO']+counts['CRIB_HIT']+counts['UNIDENTIFIED_SHORT_CRIB']
 status='CRIB_HIT_READING_PENDING' if keys else 'UNCLEAR_CAPPED' if counts['UNKNOWN_CAPPED'] or counts['UNIDENTIFIED_SHORT_CRIB'] else 'NOTHING'
 save(out/'ACCOUNTING.json',account)
 result={'schema':'tier1_space_word_clock83_result_v1','date':'2026-10-12','status':status,
  'actual_runs':1,'source':prep['source'],'source_sha256':prep['source_sha256'],
  'source_unchanged_after_controls_and_actual':sha(Path(__file__).read_bytes())==prep['source_sha256'],
  'controls':'4/4 exact complete a,b/fulltexts and independent controls PASS before canonical',
  'canonical':{'path':EYE,**EYE_PIN},'rule':RULE,'counts':account,
  'source_only_overlap':{'prior_preclusions':counts['PRIOR_LFSR_PRECLUSION'],'CASE_GRM_prior_reuses':0,
   'certificate_locator':'generated/OVERLAP_CERTIFICATES.json','scope_locator':'OVERLAP.json'},
  'reading':'PENDING_ACTUAL_ROOT_READING' if outputs else '0 candidates/0 outputs/0 reading credit',
  'interpretation':'Exact fixed P/LUMIKKI/crib/wordclock/a,b/frame tuple dispositions only; no broad family exclusion or independent shared-opening confirmation',
  'runtime_seconds':round(time.monotonic()-start,6),'python_version':sys.version}
 assert result['source_unchanged_after_controls_and_actual']
 save(out/'RESULT.json',result)
 (out/'KEY_TRIAL_ROWS.md').write_text('# Space-word-clock83\n\nStatus: '+status+'. All nominal rows, exact a,b, whole-crib clocks/residuals/witnesses, unsupported positions and prior dispositions are in manifest-pinned ignored generated/TRIAL_ROWS.jsonl.gz.\n\n'
  'Source-only certificates and exact old scope are recorded separately. CASE/GRM were absent from the old LFSR packet. No finite matching schedule is called an infinite decoder alias.\n\n'
  'Counts: '+json.dumps(dict(counts),sort_keys=True)+'. New tuple checks:'+str(newtuple)+', nonzero-a whole-crib checks:'+str(whole)+'. Complete hits:'+str(len(keys))+', full outputs:'+str(len(outputs))+', reading credit:0.\n',encoding='utf-8',newline='\n')
 manifest(out)
 print(json.dumps({'stage':'run','status':status,'counts':dict(counts),'new_tuple_checks':newtuple,
  'new_whole_crib_checks':whole,'keys':len(keys),'outputs':len(outputs),'reading_credit':0},ensure_ascii=True))

def verify(out):
 obj=load(out/'MANIFEST.json')
 for p in obj['files']:
  actual=pin(out/p['path']);assert all(actual[k]==p[k] for k in ('bytes','sha256')),p['path']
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
