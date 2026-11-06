"""Build beam, unchanged language tables, and exact finite puzzle controls."""
from nb1112_model import *
import numpy as np
def prepare():
 clock('stage1_before');pushed(R/'PINS1112.json')
 s=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');src=locate(s['table']['path']);assert sha(src)==s['table']['sha256'];shutil.copyfile(src,G/'tables/selector27.bin')
 for r in s['books']:
  src=locate(r['normalized']['path']);assert sha(src)==r['normalized']['sha256']
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/nb1112_native.cpp'),'-o',str(G/'namebeam')],check=True)
 import nb1112_readability as rd
 rd.prepare()
 write(R/'NAMEBEAM1112.json',dict(status='ENGINEERING_FROZEN_BEFORE_PILOT',selector_reference=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),selector_table=pin(G/'tables/selector27.bin'),native=pin(G/'namebeam'),implementation=[pin(ROOT/'scripts'/s)for s in ['nb1112_native.cpp','nb1112_model.py','nb1112_readability.py']],pruning='Process occurrences in (local clock,body) order. Branch only on first observed glyph, over every unoccupied initial site currently in ranks0..26; reject out-of-bank every occurrence. Keep W highest trie-prefix log-likelihoods. Shared identical ciphertext-prefix edges score once. Partial ties: prior beam order then rank. No oracle injection.',final_selection='Unchanged SELECTOR1076 sum of all nine body log probabilities, highest wins. Ties flattened plaintext lexicographic then completed glyph->site naming. Report top5. A27v3 report only.',completion='Unused glyphs assigned unoccupied initial sites in ascending glyph/site order; never affects ciphertext.',telemetry='Optional exposed-development truth map only tags and counts candidates. It never affects scores, sorting, pruning, completion or selection.',workers=1,threads=1,stage2_widths=[256,4096,65536],pilot_pass='One width: >=3/4plants top-selected >=98% plus certified ciphertext equivalence; no readable top null; 122member sweep forecast <=2700s with2workers. Otherwise NAMEBEAM_WALL.'))
 return s
def table():
 a=np.memmap(G/'tables/selector27.bin',dtype='<f8',mode='r');offset={};total=0
 for k in range(1,6):offset[k]=total;total+=27**k
 return a,offset
def scores(pt,packet):
 a,off=table();full=0.;trie=0.
 for b,row in enumerate(pt):
  ctx=0
  for t,r in enumerate(row):
   z=float(a[off[min(t+1,5)]+ctx*27+r]);full+=z
   if not any(len(packet[j])>t and packet[j][:t+1]==packet[b][:t+1]for j in range(b)):trie+=z
   ctx=(ctx*27+r)%27**4
 return full,trie
def canonical(inv,observed):
 used={inv[g]for g in observed};free=iter(s for s in range(len(inv))if s not in used)
 return tuple(inv[g]if g in observed else next(free)for g in range(len(inv)))
def controls():
 clock('stage1_controls_before');rows=[]
 for case in range(16):
  m=model(FAMILIES[case%8],case%4,n=7,A=3);x=synthetic(m,1112100000+case,lengths=[7,6,5]if case<8 else[2,2,2],copies=False);packet=x['ciphertext'];observed=set(sum(packet,[]));legal={};fullcount=0
  # Full enumeration, independent physical cards, before beam invocation.
  for inv in itertools.permutations(range(7)):
   pt=literal_decrypt(m,packet,list(inv))
   if pt is None:continue
   fullcount+=1;ci=canonical(inv,observed)
   if ci not in legal:legal[ci]=dict(inverse_naming=list(ci),plaintext=pt,score=scores(pt,packet)[0])
  ranked=sorted(legal.values(),key=lambda r:(-r['score'],r['plaintext'],r['inverse_naming']))
  out=beam(m,packet,math.factorial(7),f'control{case}',topk=5,truth=inverse(x['naming']))
  mutant=beam(m,packet,math.factorial(7),f'mutant{case}',language=False,topk=0)
  assert out['retained_prefixes']==len(legal)and out['full_naming_count_if_unpruned']==fullcount
  assert mutant['retained_prefixes']==len(legal)and mutant['full_naming_count_if_unpruned']==fullcount
  if case>=8:assert len(legal)>=5,'TOP5_CONTROL_NEEDS_FIVE_ALTERNATIVES'
  for a,b in zip(out['top'],ranked[:5]):assert a['inverse_naming']==b['inverse_naming']and a['plaintext']==b['plaintext']and abs(a['score']-b['score'])<1e-9
  rows.append(dict(case=case,n=7,A=3,enumerated=5040,full_legal_namings=fullcount,observed_prefixes=len(legal),top5_match=True,language_off_counts_match=True,output=out['output'],mutant=mutant['output']))
  print('finite control',case,'full legal',fullcount,flush=True)
 full=[];faults=[];members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json')
 for case in range(4):
  m=members[case*29];x=synthetic(m,1112110000+case);out=beam(m,x['ciphertext'],1,f'supplied{case}',supplied=inverse(x['naming']))
  assert out['top'][0]['plaintext']==x['plaintext'];full.append(dict(case=case,member=m['name'],characters=sum(L),exact=True,output=out['output']))
  # Prove fault BEFORE running decoder: bank B and U_parity(B) are disjoint.
  disjoint=all(not set(m['bank'])&{u[s]for s in m['bank']}for u in m['actions']);assert disjoint
  bad=copy.deepcopy(x['ciphertext']);bad[case][1]=bad[case][0]
  proof=dict(kind='Consecutive equal glyph impossible',body=case,clocks=[0,1],bank=m['bank'],action_bank_images=[[u[s]for s in m['bank']]for u in m['actions']],bank_disjoint=True)
  write(G/f'fault{case}_proof_before_call.json',proof)
  fail=beam(m,bad,4096,f'fault{case}',topk=0);assert fail['status']=='BEAM_EMPTY'
  faults.append(dict(case=case,member=m['name'],proof=pin(G/f'fault{case}_proof_before_call.json'),no_legal_naming=True,output=fail['output']))
 write(R/'CONTROLS1112.json',dict(status='PASS',reduced=rows,full_size_supplied=full,proven_faults=faults,disagreements_after_fix=0,fixes=1,correction='Supplemental shallow control8 caught near-tie rank reversal from local-clock versus SELECTOR1076 body-order double accumulation. Final complete candidates now scored in literal SELECTOR1076 order; language tables, pruning and control inputs unchanged. One repair before any pilot plant generation.',exhaustive_top5=True,eight_cases_with_at_least_five_legal_alternatives=True,language_off=True))
 clock('stage1_complete');checkpoint('stage1 C++ naming beam and all exact controls pass')
if __name__=='__main__':prepare();controls()
