"""Complete finite-set, mutant, known-naming and proven-impossibility controls."""
from nt1113_model import *
import numpy as np

def prepare():
 clock('stage1_before');pushed(R/'PINS1113.json')
 src=ROOT/'generated/nb1112/tables/selector27.bin';expected='5d1340fbcfc43f6406136809f4f3dd4edbe33a2b9d649a3ba95ffe1dfb55426a'
 assert sha(src)==expected;shutil.copyfile(src,G/'tables/selector27.bin')
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/nt1113_native.cpp'),'-o',str(G/'nametree')],check=True)
 subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/nt1113_literal.cpp'),'-o',str(G/'literal')],check=True)
 import nt1113_readability as rd
 rd.prepare()

def canonical(inv,observed):
 used={inv[g]for g in observed};free=iter(s for s in range(len(inv))if s not in used)
 return tuple(inv[g]if g in observed else next(free)for g in range(len(inv)))

def controls():
 clock('stage1_controls_before');rows=[];old=read(ROOT/'results/namebeam_1112_20261106/CONTROLS1112.json')
 for case in range(16):
  m=model(FAMILIES[case%8],case%4,n=7,A=3);x=synthetic(m,1112100000+case,lengths=[7,6,5]if case<8 else[2,2,2],copies=False);packet=x['ciphertext'];observed=set(sum(packet,[]));legal=set();fullcount=0
  for inv in itertools.permutations(range(7)):
   if literal_decrypt(m,packet,list(inv))is not None:fullcount+=1;legal.add(canonical(inv,observed))
  out=tree(m,packet,f'control{case}',cap=1000000,probes=20000,seed=1113100000+case,allnames=True,truth=inverse(x['naming']))
  mutant=tree(m,packet,f'mutant{case}',cap=1000000,look=False,language=False,topk=0,allnames=True)
  assert out['status']!='CAPPED'and mutant['status']!='CAPPED'
  assert {tuple(a)for a in out['all_namings']}==legal=={tuple(a)for a in mutant['all_namings']}
  assert out['full_naming_count']==mutant['full_naming_count']==fullcount==old['reduced'][case]['full_legal_namings']
  assert out['truth_seen']
  errors={}
  for key,actual in [('estimated_nodes',out['nodes']),('estimated_leaves',out['complete_leaves'])]:
   error=abs(out[key]-actual);se=out[key+'_se'];assert error<=max(6*se,.05*actual),('ESTIMATOR_VALIDATION',case,key,error,se);errors[key]=dict(exact=actual,estimate=out[key],standard_error=se)
  rows.append(dict(case=case,enumerated=5040,full_legal_namings=fullcount,canonical_legal_namings=len(legal),exact_set_match=True,mutant_1112_match=True,truth_retained=True,nodes=out['nodes'],mutant_nodes=mutant['nodes'],estimator=errors,probes=20000,output=out['output'],mutant=mutant['output']))
  print('CONTROL',case,'PASS',out['nodes'],len(legal),flush=True)
 full=[];faults=[];members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json')
 for case in range(4):
  m=members[case*29];x=synthetic(m,1113110000+case)
  out=tree(m,x['ciphertext'],f'supplied{case}',supplied=inverse(x['naming']),truth=inverse(x['naming']))
  assert out['top'][0]['plaintext']==x['plaintext']and out['truth_seen'];full.append(dict(case=case,member=m['name'],characters=sum(L),exact=True,output=out['output']))
  assert all(not set(m['bank'])&{u[s]for s in m['bank']}for u in m['actions'])
  bad=copy.deepcopy(x['ciphertext']);bad[case][1]=bad[case][0]
  proof=dict(kind='Read bank disjoint from both action images; consecutive equal glyph impossible for every naming',body=case,bank=m['bank'],action_bank_images=[[u[s]for s in m['bank']]for u in m['actions']])
  pp=G/f'fault{case}_proof_before_call.json';write(pp,proof)
  out=tree(m,bad,f'fault{case}',language=False,topk=0)
  assert out['status']=='EMPTY'and out['complete_leaves']==0
  faults.append(dict(case=case,member=m['name'],premise_before_call=pin(pp),nodes=out['nodes'],zero_legal_namings=True,output=out['output']))
 write(R/'CONTROLS1113.json',dict(status='PASS',reduced=rows,full_size_supplied=full,proven_faults=faults,fixes=0,disagreements=0,estimator_validation='20000 uniform Knuth probes each; exact nodes and canonical leaves within max(6 standard errors,5%) in all16. Leaf estimates are not certifications.'))
 write(R/'NAMETREE1113.json',dict(status='CONTROLLED_BEFORE_PILOT',native=pin(G/'nametree'),selector_table=pin(G/'tables/selector27.bin'),implementation=[pin(ROOT/'scripts'/s)for s in ['nt1113_native.cpp','nt1113_model.py','nt1113_readability.py']],branching='First unresolved glyph at minimum local clock then body; assign each domain site exactly once. All bodies advance jointly. Language orders children only; no score pruning. Full leaves ranked by literal body-order SELECTOR1076 with plaintext/naming tie break.',lookahead='Intersect domains at every occurrence having determined deck, including future positions beyond an unresolved glyph when all its remaining legal ranks have one parity. Iterate to fixed point; stop a body only at an unresolved action parity. Hall matching covers all unassigned glyphs, including unseen. Reject empty domain or matching deficit.',cap=2000000,probes=2000,workers=1,threads=1,Eye_reads=0))
 (R/'SOUNDNESS1113.md').write_text('Every deck is a permutation of initial sites. An assigned glyph has one rank, which must be in the read bank; this fixes its action. An unresolved glyph can occupy only a currently unoccupied initial site. At a determined deck, intersection with its read-bank image is necessary for each future occurrence. If all surviving ranks have one parity, both the next action and deck are determined without choosing its exact site. Otherwise scanning stops before that action. Repeating intersections only removes impossible choices. An injective completion implies a matching for all remaining glyphs, so a matching deficit is a necessary impossibility certificate. DFS branches over every surviving site for the first unresolved glyph, with disjoint exhaustive children. Language changes order only. Every leaf is literally decoded and unused sites have a factorial number of irrelevant completions, represented canonically. Capped counts are lower bounds, never EMPTY verdicts. Knuth probes sample every child uniformly; the product of branching counts gives an unbiased estimate of visited nodes and canonical leaves, but zero sampled leaves never certifies emptiness.\n')
 clock('stage1_complete');checkpoint('stage1 complete exact search controls and Knuth validation')
if __name__=='__main__':prepare();controls()
