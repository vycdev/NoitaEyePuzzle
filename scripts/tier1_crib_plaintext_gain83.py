#!/usr/bin/env python3
"""Tier1 fixed83 plaintext-controlled gain: complete deterministic key branches.

No unknown-key optimizer, old program import/execution, source fetch or scorer.
prepare uses only exact context/registry/crib files and fresh synthetic controls.
run opens canonical once after controls, preserving generic/exceptional gaps.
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
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
PACKETS={'SOC':'results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'KOC':'results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'CASE':'results/sentence_case_opening_cribs_20261011/GUESSES.json',
 'GRM':'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json'}
CONTEXT=('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md','notes/PLAINTEXT_ALPHABETS.md')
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
FRAME='c0_metadata_c1_event0_header15_previous_plaintext_rank_carry_common_reset_u0'
RULE={
 'cipher':'Own plaintext-controlled affine-gain83 adaptation; not a claimed historical or Noita algorithm',
 'alphabet':'Unchanged fixed P83-001..030 direct ordinal ranks, all83 characters retained; canonical integer ciphertext labels0..82, no alternative book/permutation',
 'gain':'g(z)=z if z!=0 else1 over F83',
 'encoder':'u0=0; u[t]=x[t-1] thereafter. y[t]=g(a*u[t]+b)*x[t]+d mod83, a!=0',
 'inverse':'x[t]=(y[t]-d)/g(a*u[t]+b) mod83; output P[x[t]], then update u to recovered x[t]',
 'key':'Complete(a,b,d), three F83 residues/a!=0. No free entries, primer/menu, missing-coefficient fill or unknown-key optimizer',
 'generic':'Solve known rows[u*x,x,1] for(a,b,d), require rank3/augmented consistency/a!=0, then check true g at every known event. Consistent rank gaps remain UNKNOWN',
 'exceptional':'For every distinct preceding known rank v, impose b=-a*v. First u=v event gives d=y-x; all u=v events must agree. Earliest(u-v)*x!=0 event gives a=(y-d)/((u-v)*x). Missing informative a remains UNKNOWN; otherwise check all true g events',
 'coverage':'Generic plus all distinct-v exceptions cover every complete key. True-g compatible complete keys deduplicate across branches and globally by(P,a,b,d,frame); crib constraints/origins remain separate',
 'framing':FRAME,
 'header':'c0 opaque metadata retained; c1 text event0; c1..c15 decoded header positions carry previous recovered rank into c16; common key/u0 reset for every original message',
 'cribs':'Exact unchanged598 SOC76/GEN16/KOC288/CASE32/GRM186 group/text hypotheses, capacity24/20. No trimming/padding/case or unsupported-character repair; G03 length22/G04 length21',
 'overlap':'No constant-gain a0 cases in selected family. Older static affine/scalar linear feedback/Gaussian ciphertext feedback/signed30 multiplier-update negatives do not transfer by analogy; no prior result reuses',
 'limits':'All83 ranks valid/invertible in every state. Permits adjacent repeats, no universal no-repeat/flatness/mod101/arbitrary isomorph/author claim. Identical shared openings reuse the imposed constraints, not independent key confirmation',
 'controls':'Four fresh exact keys/fulltexts for generic/reset/interior zero gains; independent all83 previous/current rank inverse, exhaustive exceptional coverage on synthetic tiny field, P0/repeats/gaps/a0/corruption/empty/singleton/reset/header15carry before canonical',
 'success':'CRIB_HIT only for true-g compatible complete key. Signal requires sustained coherent uncribbed FI/EN under unchanged all-nine ordinary full/header/body reencryption plus actual reading',
 'budget_seconds':3600,'caps':'Unprocessed branches/tuples/caps and identification gaps UNKNOWN, never whole-family negatives',
 'safeguards':'Tier1 exploratory, all-nine exposed/no blindness. No old code import/execute, extra sources/fetch/login/private/truth/scratch/broad search/run_all/fitted solver/scorer/stats/null/review/freeze/map/children',
 'ownership':['scripts/tier1_crib_plaintext_gain83.py','results/tier1_crib_plaintext_gain83_20261012/'],
}

def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(path,label=None):
 raw=path.read_bytes();return {'path':label or str(path.resolve()),'bytes':len(raw),'sha256':sha(raw)}
def save(path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def load(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def fmt(raw):return {'UTF8_BOM':raw.startswith(b'\xef\xbb\xbf'),'CR_count':raw.count(b'\r'),'LF_count':raw.count(b'\n'),'terminal_LF':raw.endswith(b'\n'),'terminal_blank_line':raw.endswith(b'\n\n')}
def gain(z,q=N):z%=q;return z if z else 1

def encode_ranks(ranks,key,u=0,q=N):
 a,b,d=key;wire=[]
 for x in ranks:
  assert type(x) is int and 0<=x<q
  wire.append((gain(a*u+b,q)*x+d)%q);u=x
 return wire,u
def encode(text,P,key,u=0):return encode_ranks([P.index(ch) for ch in text],key,u)
def decode(values,P,key,u=0):
 a,b,d=key;text=[]
 for y in values:
  assert type(y) is int and 0<=y<N
  x=(y-d)*pow(gain(a*u+b),-1,N)%N;text.append(P[x]);u=x
 return ''.join(text),u

def oracle_encode(ranks,key,u=0,q=N):
 a,b,d=key;wire=[]
 for x in ranks:
  z=(a*u+b)%q
  wire.append((x+d)%q if z==0 else (z*x+d)%q);u=x
 return wire,u
def oracle_decode(values,P,key,u=0):
 a,b,d=key;text=[]
 for y in values:
  possibles=[]
  for x in range(N):
   z=(a*u+b)%N
   expected=(x+d)%N if z==0 else (z*x+d)%N
   if expected==y:possibles.append(x)
  assert len(possibles)==1;x=possibles[0];text.append(P[x]);u=x
 return ''.join(text),u

def solve(rows,rhs,width,q=N):
 original=[[(v%q) for v in row]+[y%q] for row,y in zip(rows,rhs)]
 matrix=[row[:] for row in original];pivots=[];basis_indices=[];nextrow=0
 labels=list(range(len(matrix)))
 for col in range(width):
  k=next((i for i in range(nextrow,len(matrix)) if matrix[i][col]),None)
  if k is None:continue
  matrix[nextrow],matrix[k]=matrix[k],matrix[nextrow];labels[nextrow],labels[k]=labels[k],labels[nextrow]
  factor=pow(matrix[nextrow][col],-1,q);matrix[nextrow]=[(x*factor)%q for x in matrix[nextrow]]
  for j in range(len(matrix)):
   if j!=nextrow:
    factor=matrix[j][col];matrix[j]=[(x-factor*y)%q for x,y in zip(matrix[j],matrix[nextrow])]
  pivots.append(col);basis_indices.append(labels[nextrow]);nextrow+=1
 first_bad=next(({'reduced_row':row,'source_row_index':labels[i]} for i,row in enumerate(matrix) if not any(row[:width]) and row[-1]),None)
 if first_bad:return {'status':'AUGMENTED_CONTRADICTION','rank':nextrow,'basis_source_indices':basis_indices,'witness':first_bad,'equations':len(rows)}
 if nextrow<width:return {'status':'UNIDENTIFIED_RANK','rank':nextrow,'free_residues':width-nextrow,'basis_source_indices':basis_indices,'equations':len(rows)}
 key=[0]*width
 for i,col in enumerate(pivots):key[col]=matrix[i][-1]
 assert all(sum(x*k for x,k in zip(row,key))%q==y%q for row,y in zip(rows,rhs))
 return {'status':'COMPLETE_LINEAR_KEY','rank':width,'key':key,'basis_source_indices':basis_indices,'equations':len(rows)}

def verify_key(ranks,values,key,q=N):
 a,b,d=key;u=0;events=[];first=None
 for t,(x,y) in enumerate(zip(ranks,values)):
  z=(a*u+b)%q;g=z if z else 1;expected=(g*x+d)%q
  event={'event':t,'canonical_index':t+1,'previous_plaintext_rank':u,'plaintext_rank':x,
   'raw_gain':z,'true_gain':g,'observed_label':y,'expected_label':expected,'agrees':y==expected}
  events.append(event)
  if y!=expected and first is None:first=event
  u=x
 return {'compatible':first is None,'events':events,'first_contradiction':first,'final_plaintext_rank':u}

def derive(ranks,values,q=N,deadline=None):
 assert len(ranks)==len(values)
 us=[0]+ranks[:-1] if ranks else []
 rows=[[u*x%q,x,1] for u,x in zip(us,ranks)];branches=[];verified={};accepted={};unknown=0
 work={'generic_equations':0,'exceptional_zero_gain_checks':0,'exceptional_informative_derivations':0,
  'true_g_complete_key_verifications':0,'true_g_event_checks':0,'complete_proposal_aliases':0}
 def capped():return deadline is not None and time.monotonic()>deadline
 def check_proposal(branch,key):
  key=tuple(key);branch['complete_key_proposal']=list(key);branch['free_residues']=0
  if key in verified:
   first_branch,verification=verified[key];branch['verification_alias_of']=first_branch
   work['complete_proposal_aliases']+=1
  else:
   verification=verify_key(ranks,values,key,q);verified[key]=(branch['id'],verification)
   work['true_g_complete_key_verifications']+=1;work['true_g_event_checks']+=len(ranks)
  branch['true_g_compatible']=verification['compatible'];branch['first_true_g_contradiction']=verification['first_contradiction']
  branch['status']='CRIB_COMPATIBLE_COMPLETE_KEY' if verification['compatible'] else 'TRUE_G_CONTRADICTION'
  if verification['compatible']:
   accepted.setdefault(key,[]).append(branch['id'])
 generic={'id':'GENERIC','type':'generic'}
 if capped():generic['status']='UNKNOWN_CAPPED';unknown+=1
 else:
  linear=solve(rows,values,3,q);work['generic_equations']=len(rows);generic['linear_system']=linear
  if linear['status']=='AUGMENTED_CONTRADICTION':generic['status']='GENERIC_AUGMENTED_CONTRADICTION'
  elif linear['status']=='UNIDENTIFIED_RANK':generic['status']='UNIDENTIFIED_GENERIC_RANK';generic['free_residues']=linear['free_residues'];unknown+=1
  elif linear['key'][0]==0:generic['status']='OUTSIDE_A_ZERO';generic['complete_linear_proposal']=linear['key']
  else:check_proposal(generic,linear['key'])
 branches.append(generic)
 distinct=list(dict.fromkeys(us))
 for v in distinct:
  branch={'id':'EXCEPTION_V_%d'%v,'type':'exceptional','v':v}
  if capped():branch['status']='UNKNOWN_CAPPED';unknown+=1;branches.append(branch);continue
  zero_indices=[t for t,u in enumerate(us) if u==v]
  first=zero_indices[0];d=(values[first]-ranks[first])%q
  branch['d_derivation']={'event':first,'observed':values[first],'plaintext_rank':ranks[first],'d':d}
  disagreements=[{'event':t,'derived_d':(values[t]-ranks[t])%q,'required_d':d} for t in zero_indices if (values[t]-ranks[t])%q!=d]
  branch['zero_gain_events']=zero_indices;work['exceptional_zero_gain_checks']+=len(zero_indices)
  if disagreements:
   branch['status']='EXCEPTION_D_CONTRADICTION';branch['first_witness']=disagreements[0];branches.append(branch);continue
  informative=next((t for t,(u,x) in enumerate(zip(us,ranks)) if ((u-v)*x)%q),None)
  if informative is None:
   bad=next(({'event':t,'observed':y,'required_d':d} for t,y in enumerate(values) if us[t]!=v and y!=d),None)
   if bad:branch['status']='EXCEPTION_ZERO_COEFFICIENT_CONTRADICTION';branch['first_witness']=bad
   else:branch['status']='UNIDENTIFIED_EXCEPTION_A';branch['d']=d;branch['b_rule']='b=-a*v';branch['free_residues']=1;unknown+=1
   branches.append(branch);continue
  denominator=((us[informative]-v)*ranks[informative])%q
  a=(values[informative]-d)*pow(denominator,-1,q)%q;b=(-a*v)%q
  work['exceptional_informative_derivations']+=1
  branch['a_derivation']={'event':informative,'coefficient':denominator,'rhs':(values[informative]-d)%q,'a':a}
  if a==0:branch['status']='OUTSIDE_A_ZERO';branch['complete_linear_proposal']=[a,b,d]
  else:check_proposal(branch,(a,b,d))
  branches.append(branch)
 keys=[{'a':key[0],'b':key[1],'d':key[2],'branches':ids,'free_residues':0} for key,ids in accepted.items()]
 status=('CRIB_HIT_WITH_UNIDENTIFIED_BRANCHES' if unknown else 'CRIB_HIT') if keys else 'UNIDENTIFIED' if unknown else 'CONTRADICT'
 return {'status':status,'preceding_plaintext_ranks':us,'generic_rows':rows,'distinct_exceptional_v':distinct,
  'branches':branches,'complete_keys':keys,'unknown_branches':unknown,'work':work,
  'verified_complete_proposals':[{'key':list(key),'first_branch':bid,**ver} for key,(bid,ver) in verified.items()]}

def make_hypotheses(packets,note):
 matches=re.findall(r'^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$',note,re.M)
 assert [(gid,text) for gid,text,length in matches]==list(GEN) and all(len(text)==int(length) for gid,text,length in matches)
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
 catalog={a['id']:a['characters'] for a in alphabets};positive=[];inverse_cases=0
 fixtures=(('P83-015',7,76,19,'WELCOME TO THE OLD FOREST. A traveller reads the letter and finds a small silver key.','EN generic'),
 ('P83-016',11,0,42,'Tervetuloa matkaaja. Tässä kirjeessä kerrotaan metsän salaisuus ja uusi tie kotiin.','FI reset zero'),
 ('P83-025',23,None,5,'A reader enters the forest. THEN a second letter tells where the little box is hidden.','mixed-case EN interior zero'),
 ('P83-011',82,82,82,'Hyvää päivää, etsijä. The letter shows a quiet path through the old forest.','FI/EN generic'))
 for aid,a,b,d,text,kind in fixtures:
  P=catalog[aid];b=(-a*P.index('e'))%N if b is None else b;key=(a,b,d);ranks=[P.index(ch) for ch in text]
  wire,final=encode_ranks(ranks,key);assert oracle_encode(ranks,key)==(wire,final)
  got=derive(ranks[:24],wire[:24]);found={(k['a'],k['b'],k['d']) for k in got['complete_keys']}
  assert found=={key} and got['unknown_branches']==0
  plain,ds=decode(wire,P,key);ip,is_=oracle_decode(wire,P,key);assert plain==ip==text and ds==is_==final
  assert encode(plain,P,key)==(wire,final)
  header,hs=encode(text[:15],P,key);body,bs=encode(text[15:],P,key,hs)
  dh,dhs=decode(wire[:15],P,key);db,dbs=decode(wire[15:],P,key,dhs)
  assert header+body==wire and bs==final and dh+db==text and dbs==final
  assert encode(text,P,key)[0]==wire
  bad=wire[:24];bad[-1]=(bad[-1]+1)%N;reject=derive(ranks[:24],bad)
  assert not reject['complete_keys'] and reject['unknown_branches']==0
  zeros=[t for t,u in enumerate([0]+ranks[:-1]) if (a*u+b)%N==0]
  if 'reset zero' in kind:assert 0 in zeros
  elif 'interior zero' in kind:assert any(0<t<24 for t in zeros)
  else:assert not zeros
  for previous in range(N):
   # Literal table oracle avoids the main modular-inverse implementation.
   table={oracle_encode([x],key,previous)[0][0]:x for x in range(N)};assert len(table)==N
   for x in range(N):
    y,end=encode_ranks([x],key,previous);plain_,end_=decode(y,P,key,previous)
    assert table[y[0]]==x and plain_==P[x] and end==end_==x;inverse_cases+=1
  positive.append({'alphabet':aid,'a':a,'b':b,'d':d,'kind':kind,'plaintext':text,'wire':wire,
   'crib':text[:24],'exact_key':True,'exact_fulltext':True,'ordinary_reencryption':True,
   'independent_inverse':True,'zero_gain_events':zeros,'derivation_branch_ids':got['complete_keys'][0]['branches'],
   'header15_previous_rank_carry_reset_corruption':'PASS'})
 # Exhaustively compare deterministic branches with every true key, toy field only.
 q=5;coverage_cases=0;generic_and_exception_cases=0
 rank_sets=([0,1,2,3,4,0,2,4,1,3],[0,0,0],[2,0,3,1,4,2,0],[1],[])
 for ranks in rank_sets:
  for a in range(1,q):
   for b in range(q):
    for d in range(q):
     key=(a,b,d);wire,_=oracle_encode(ranks,key,q=q);got=derive(list(ranks),wire,q=q)
     accepted={(k['a'],k['b'],k['d']) for k in got['complete_keys']}
     truth={candidate for candidate in ((aa,bb,dd) for aa in range(1,q) for bb in range(q) for dd in range(q)) if oracle_encode(ranks,candidate,q=q)[0]==wire}
     assert accepted<=truth
     if got['unknown_branches']==0:assert accepted==truth
     for candidate in truth:
      if candidate not in accepted:
       aa,bb,dd=candidate;us=[0]+list(ranks)[:-1] if ranks else []
       zero_v=next((u for u in us if (aa*u+bb)%q==0),None)
       relevant=got['branches'][0] if zero_v is None else next(branch for branch in got['branches'] if branch.get('v')==zero_v)
       assert relevant['status'].startswith('UNIDENTIFIED')
     coverage_cases+=1
 ranks=[2,0]+list(range(3,30));key=(7,69,19);wire,_=oracle_encode(ranks,key)
 got=derive(ranks,wire);assert len(got['complete_keys'])==1 and len(got['complete_keys'][0]['branches'])==2
 assert got['work']['complete_proposal_aliases']>=1;generic_and_exception_cases+=1
 gap=derive([0,0,0],[13,13,13]);assert gap['status']=='UNIDENTIFIED' and not gap['complete_keys']
 badgap=derive([0,0,0],[13,13,14]);assert badgap['status']=='CONTRADICT'
 ranks=list(range(N))+list(range(N));wire,_=oracle_encode(ranks,(0,5,7));outside=derive(ranks,wire)
 assert outside['branches'][0]['status']=='OUTSIDE_A_ZERO' and not outside['complete_keys'] and not outside['unknown_branches']
 P=catalog['P83-015'];key=(7,76,19)
 for text in ('',P[0],P[0]*3,P[0]+P[1]+P[0],P[82]):
  wire,end=encode(text,P,key);plain,ds=decode(wire,P,key);assert plain==text and end==ds
 repeats,_=encode_ranks([0,0,0],key);assert repeats==[19,19,19]
 cap=derive([1,2,3],[4,5,6],deadline=time.monotonic()-1);assert cap['status']=='UNIDENTIFIED' and all(b['status']=='UNKNOWN_CAPPED' for b in cap['branches'])
 return {'status':'PASS_BEFORE_CANONICAL','four_fresh_exact_keys':4,'four_fresh_exact_fulltexts':4,
  'known_key_controls':positive,'independent_all83_previous_current_inverse_cases':inverse_cases,
  'exhaustive_toy_field_branch_coverage_cases':coverage_cases,'generic_exception_complete_key_dedup_cases':generic_and_exception_cases,
  'P0_repeats_empty_singleton_rank_gaps_augmented_contradiction_a0_cap':'PASS',
  'post_derivation_corruption_reset_header15carry':'PASS',
  'scope':'Synthetic implementation controls only, not a fitted-key campaign or blind validation'}

def snapshot(root,out,rel,i):
 raw=(root/rel).read_bytes();p=out/'generated'/('INPUT_%02d_%s'%(i,Path(rel).name))
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 return {'source':rel,'snapshot':p.relative_to(out).as_posix(),'bytes':len(raw),'sha256':sha(raw)}

def prepare(root,out):
 assert not (out/'PREPARED.json').exists(),'Use a fresh --out'
 src=Path(__file__).resolve();source=src.read_bytes();assert fmt(source)['CR_count']==0
 pins=[snapshot(root,out,rel,i) for i,rel in enumerate(CONTEXT+(REG,SUP)+tuple(PACKETS.values()),1)]
 snaps={p['source']:out/p['snapshot'] for p in pins}
 alphabets=load(snaps[REG])['alphabets']+load(snaps[SUP])['alphabets']
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:
  assert len(a['characters'])==len(set(a['characters']))==N and sha(a['characters'].encode('utf-8'))==a['UTF8_sha256']
 hs=make_hypotheses({f:load(snaps[rel]) for f,rel in PACKETS.items()},snaps['notes/CRIB_ATTACK_PLAN.md'].read_text(encoding='utf-8'))
 checked=controls(alphabets)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(source)
 save(out/'generated/EXPANDED_ALPHABETS.json',{'alphabets':alphabets})
 save(out/'generated/EXPANDED_HYPOTHESES.json',{'hypotheses':hs})
 save(out/'CONTROLS.json',checked);save(out/'ASSUMPTIONS.json',RULE)
 save(out/'INPUTS.json',{'inputs':pins,'canonical_expected_from_prior_exposure':EYE_PIN,
  'canonical_opened':False,'source_snapshot':'generated/EXECUTED_SOURCE.py','owned_paths':RULE['ownership'],
  'registry_and_crib_reference_policy':'Original immutable packets referenced by raw pins, no duplicate expanded metadata in compact receipts; expanded derived data lives in generated/'})
 save(out/'PREPARED.json',{'status':'CONTROLS_PASS_BEFORE_CANONICAL','source':pin(src),
  'source_sha256':sha(source),'source_format':fmt(source),'orders':30,'hypotheses':598,'controls':4,'canonical_opened':False})
 print(json.dumps({'stage':'prepare','status':'PASS','orders':30,'hypotheses':598,'controls':4,
  'source_sha256':sha(source),'source_format':fmt(source),'inverse_cases':checked['independent_all83_previous_current_inverse_cases'],
  'branch_coverage_cases':checked['exhaustive_toy_field_branch_coverage_cases']}))

def manifest(out):
 files=[pin(p,p.relative_to(out).as_posix()) for p in sorted(out.rglob('*')) if p.is_file() and p.name!='MANIFEST.json']
 save(out/'MANIFEST.json',{'files':files,'total_bytes':sum(p['bytes'] for p in files),
  'source_unchanged_after_controls_canonical':True,'generated_ignored':'Raw snapshots, executed source, expanded registry/crib metadata, full trial/branch rows, complete keys and plaintext handoff',
  'dependencies':'Python3 standard library only; no package installation, PRNG seed or external source',
  'fresh_output_commands':[
   'python scripts/tier1_crib_plaintext_gain83.py --root . --out results/tier1_crib_plaintext_gain83_REGEN --stage prepare',
   'python scripts/tier1_crib_plaintext_gain83.py --root . --out results/tier1_crib_plaintext_gain83_REGEN --stage run',
   'python scripts/tier1_crib_plaintext_gain83.py --out results/tier1_crib_plaintext_gain83_REGEN --stage verify']})

def run(root,out):
 started=time.monotonic();deadline=started+3600;prep=load(out/'PREPARED.json')
 assert prep['status']=='CONTROLS_PASS_BEFORE_CANONICAL' and not (out/'RESULT.json').exists()
 assert sha(Path(__file__).read_bytes())==prep['source_sha256'] and load(out/'CONTROLS.json')['status']=='PASS_BEFORE_CANONICAL'
 for p in load(out/'INPUTS.json')['inputs']:
  actual=pin(out/p['snapshot']);assert all(actual[k]==p[k] for k in ('bytes','sha256'))
 # First canonical access, all-nine exposure already known historically.
 raw=(root/EYE).read_bytes();assert {'bytes':len(raw),'sha256':sha(raw)}==EYE_PIN
 (out/'generated/INPUT_CANONICAL_messages.json').write_bytes(raw)
 records=json.loads(raw.decode('utf-8-sig'))['messages'];assert set(records)==set(NAMES)
 messages={name:records[name]['values'] for name in NAMES}
 for name,length in zip(NAMES,LENGTHS):assert len(messages[name])==length and all(type(y) is int and 0<=y<N for y in messages[name])
 for group in GROUPS.values():
  ref=messages[group['members'][0]][1:1+group['capacity']]
  assert all(messages[name][1:1+group['capacity']]==ref for name in group['members'])
  assert len({messages[name][1+group['capacity']] for name in group['members']})>1
 alphabets=load(out/'generated/EXPANDED_ALPHABETS.json')['alphabets'];hs=load(out/'generated/EXPANDED_HYPOTHESES.json')['hypotheses']
 counts=Counter();origins=defaultdict(Counter);orders=defaultdict(Counter);branch_counts=Counter();work=Counter();cache={};keys={};unknown_branches=0
 target=(out/'generated/TRIAL_ROWS.jsonl.gz').open('wb');zipper=gzip.GzipFile(filename='',fileobj=target,mode='wb',mtime=0);stream=io.TextIOWrapper(zipper,encoding='utf-8',newline='\n')
 try:
  for a in alphabets:
   P=a['characters']
   for h in hs:
    row={'alphabet_id':a['id'],'hypothesis_id':h['id'],'origin':h['origin'],'group':h['group'],'frame':FRAME}
    absent=[{'index':i,'character':ch,'codepoint':'U+%04X'%ord(ch)} for i,ch in enumerate(h['text']) if ch not in P]
    over=h['length']>h['capacity'];row['unsupported_positions']=absent;row['overcapacity']=over
    if absent or over:status='UNSUPPORTED_AND_OVERCAPACITY' if absent and over else 'UNSUPPORTED' if absent else 'OVERCAPACITY'
    elif time.monotonic()>deadline:status='UNKNOWN_CAPPED_TUPLE'
    else:
     ck=(a['id'],h['group'],h['text'])
     if ck in cache:status='EXACT_CURRENT_TUPLE_ALIAS';row['alias_of']=cache[ck]['hypothesis_id']
     else:
      ranks=[P.index(ch) for ch in h['text']];got=derive(ranks,messages[h['members'][0]][1:1+h['length']],deadline=deadline)
      row['crib']=h['text'];row['derivation']=got;status=got['status'];cache[ck]=row
      work.update(got['work']);unknown_branches+=got['unknown_branches'];branch_counts.update(b['status'] for b in got['branches'])
      for key in got['complete_keys']:
       identity=(a['id'],key['a'],key['b'],key['d'],FRAME)
       if identity not in keys:keys[identity]={'key_id':'PG83-%04d'%(len(keys)+1),'alphabet_id':a['id'],'a':key['a'],'b':key['b'],'d':key['d'],'free_residues':0,'frame':FRAME,'origins':[]}
       keys[identity]['origins'].append({'hypothesis_id':h['id'],'origin':h['origin'],'group':h['group'],'crib_length':h['length'],'branches':key['branches']})
    row['status']=status;counts[status]+=1;origins[h['origin']][status]+=1;orders[a['id']][status]+=1
    stream.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
 finally:stream.close();target.close()
 outputs=[];reencryptions=0;Pmap={a['id']:a['characters'] for a in alphabets}
 for key in keys.values():
  P=Pmap[key['alphabet_id']];abc=(key['a'],key['b'],key['d'])
  for name,values in messages.items():
   full,final=decode(values[1:],P,abc);header,hu=decode(values[1:16],P,abc);body,bu=decode(values[16:],P,abc,hu)
   wire,wu=encode(full,P,abc);hw,hwu=encode(header,P,abc);bw,bwu=encode(body,P,abc,hwu)
   assert full==header+body and final==bu==wu==bwu and [values[0]]+wire==values and hw==values[1:16] and bw==values[16:]
   for origin in key['origins']:
    h=next(h for h in hs if h['id']==origin['hypothesis_id'])
    if name in h['members']:assert full.startswith(h['text'])
   reencryptions+=3
   imposed=[o for o in key['origins'] if name in GROUPS[o['group']]['members']]
   uncribbed_start=max((o['crib_length'] for o in imposed),default=0)
   outputs.append({'key_id':key['key_id'],'alphabet_id':key['alphabet_id'],'message':name,
    'a':key['a'],'b':key['b'],'d':key['d'],'metadata_c0':values[0],'full':full,'header15':header,'body':body,
    'header_end_previous_rank':hu,'final_previous_rank':final,'uncribbed_start':uncribbed_start,
    'uncribbed':full[uncribbed_start:],'ordinary_full_header_body_reencryption':True,'actual_reading':'COMPUTED_UNREAD'})
 save(out/'generated/COMPLETE_KEYS.json',list(keys.values()));save(out/'generated/READING_HANDOFF.json',{'outputs':outputs})
 account={'nominal':30*598,'tuple_status_counts':dict(counts),'by_origin':{k:dict(v) for k,v in origins.items()},
  'by_alphabet':{k:dict(v) for k,v in orders.items()},'new_eligible_tuple_checks':len(cache),
  'branch_status_counts':dict(branch_counts),'total_branches':sum(branch_counts.values()),'unknown_branches':unknown_branches,
  'branch_work':dict(work),'branch_work_is_not_independent_hypothesis_credit':True,
  'current_tuple_aliases':counts['EXACT_CURRENT_TUPLE_ALIAS'],'prior_result_reuses':0,
  'capped_tuples':counts['UNKNOWN_CAPPED_TUPLE'],'complete_compatible_key_identities':len(keys),
  'full_outputs':len(outputs),'ordinary_full_header_body_reencryption_checks':reencryptions,
  'actually_read_outputs':0,'reading_credit':0}
 assert sum(counts.values())==account['nominal']
 status='CRIB_HIT_READING_PENDING' if keys else 'UNCLEAR_IDENTIFICATION_OR_CAP' if unknown_branches or counts['UNKNOWN_CAPPED_TUPLE'] else 'NOTHING'
 source=Path(__file__).read_bytes();assert sha(source)==prep['source_sha256']
 result={'schema':'tier1_plaintext_gain83_result_v1','date':'2026-10-12','status':status,'actual_runs':1,
  'source':prep['source'],'source_sha256':prep['source_sha256'],'source_format':fmt(source),'source_unchanged_after_controls_canonical':True,
  'controls':'Four fresh exact keys/fulltexts and independent inverse/branch/gap/corruption/carry controls PASS before canonical',
  'canonical':{'path':EYE,**EYE_PIN},'rule':RULE,'counts':account,
  'fixed_input_reference':'INPUTS.json raw pins; complete immutable registry/source-crib packets and derived metadata under generated/',
  'reading':'COMPUTED_UNREAD_PENDING_ACTUAL_READING' if outputs else 'No complete hits/outputs, zero reading performed or credited',
  'scope':'Only exact fixed P/crib/gain/key/reset/frame tuple dispositions; generic/exception branches exhaustive modulo retained UNKNOWN gaps. No broad family exclusion or independent shared-opening confirmation',
  'runtime_seconds':round(time.monotonic()-started,6),'python_version':sys.version}
 save(out/'ACCOUNTING.json',account);save(out/'RESULT.json',result)
 save(out/'READING.json',{'status':'COMPUTED_UNREAD' if outputs else 'NO_OUTPUTS','actually_read_outputs':0,
  'unread_full_outputs':len(outputs),'coherent_outputs':0,'ordinary_full_header_body_reencryption_checks':reencryptions,
  'original_computed_reading_flags_immutable':True})
 (out/'KEY_TRIAL_ROWS.md').write_text('# Plaintext-controlled gain83\n\nStatus: '+status+'.\n\n'
  'Exact original registry/source packets are raw-pin references in INPUTS.json. Expanded fixed orders/crib texts, all nominal tuples, generic matrices/rank gaps, exceptional v/d/a derivations, complete key aliases and every true-g event/witness are in manifest-pinned ignored generated output.\n\n'
  'Tuple dispositions:'+json.dumps(dict(counts),sort_keys=True)+'. New tuple checks:'+str(len(cache))+'. Branches:'+str(sum(branch_counts.values()))+' are internal work, not extra independent hypotheses. Unique complete hits:'+str(len(keys))+', outputs:'+str(len(outputs))+', actual reading credit:0.\n',encoding='utf-8',newline='\n')
 manifest(out)
 print(json.dumps({'stage':'run','status':status,'tuples':dict(counts),'new_tuple_checks':len(cache),
  'branches':sum(branch_counts.values()),'branch_status_counts':dict(branch_counts),'unknown_branches':unknown_branches,
  'keys':len(keys),'outputs':len(outputs),'reading_credit':0}))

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
