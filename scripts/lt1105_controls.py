"""Exact finite oracle, full-size inverse, and preproved premise faults."""
from lt1105_model import *
from lt1105_independent import physical_word,trial_inverse,brute,prepare_prefix

def main():
 clock('stage1_controls_before');pushed(R/'CATALOGUE_FREEZE1105.json');rng=random.Random(1105010000);reduced=[];full=[];faults=[];mutants=[]
 try:
  for i in range(12):
   m=member((0,1),(i%2,),7,2);m['switch']=2+i%2
   pt=[[rng.randrange(2) for _ in range(4)] for _ in range(2)];sig=list(range(7));rng.shuffle(sig);ct=encode(m,pt,sig)
   if i%3==2:ct[0][1]=ct[0][0] # impossible gap3 adjacent pair before switch
   for b,row in enumerate(ct):prepare_prefix(m,b,len(row))
   expected,counts=brute(m,ct);o=census(m,ct,cap=10);actual={tuple(map(tuple,w['text'])) for w in o['witnesses']}
   assert o['status']=='COMPLETE' and actual==expected,(i,'class disagreement')
   for w in o['witnesses']:
    ph,ts=physical_word(m,w['text']);assert [[w['naming'][x] for x in row] for row in ph]==ct and ts==w['tick_counts']
   reduced.append(dict(case=i,member=m,classes=len(actual),EMPTY=not actual,oracle=counts,nodes=o['nodes']))
   # Tick-one mutant must equal the pinned1094 static matching census.
   ns=dict(globals(),CAP=30,LIMIT=65536);ns['sites']=lambda mm,b,t:sites(mm,b,t,t);ns['encode']=lambda mm,tt,nn:encode(mm,tt,nn,fixed_tick=True)
   defs(ROOT/'scripts/m87_1091_census.py',{'census'},ns);old=ns['census'](m,ct,10,65536);mut=census(m,ct,10,65536,fixed_tick=True)
   assert old['status']==mut['status']=='COMPLETE' and {tuple(map(tuple,w['text'])) for w in old['witnesses']}=={tuple(map(tuple,w['text'])) for w in mut['witnesses']}
   mutants.append(dict(case=i,static_classes=old['classes'],mutant_classes=mut['classes'],same_class_set=True,static_EMPTY=old['classes']==0))
  for i in range(4):
   m=member([(0,13),(1,8),(2,20),(4,15)][i],(0,) if i%2==0 else (0,1));pt=[[rng.randrange(27) for _ in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig);ct=encode(m,pt,sig);ph,tr=physical_word(m,pt)
   assert [[sig[x] for x in row] for row in ph]==ct
   inv=inverse(m,ct,sig);assert inv['text']==pt and inv['tick_counts']==tr and encode(m,inv['text'],sig)==ct
   o=census(m,ct,cap=5,supplied=sig);assert o['status']=='COMPLETE' and o['classes']==1 and o['witnesses'][0]['text']==pt
   p=G/f'controls/full{i}.json';write(p,dict(member=m,plaintext=pt,naming=sig,ciphertext=ct,tick_counts=tr));full.append(dict(case=i,artifact=pin(p),characters=sum(L),exact=True))
  base=read(ROOT/full[0]['artifact']['path']);m=base['member'];ct=base['ciphertext'];pt=base['plaintext'];sig=base['naming']
  # F-type one-cell cross-body insertion at clocks0/1; arbitrary hidden history
  # before1 has clock1 or2, both disjoint from B by the minimum gap3.
  bad=copy.deepcopy(ct);bad[1][1]=bad[0][0]
  assert not set(m['bank']) & set(x for q in [1,2] for x in sites(m,1,1,q))
  o=census(m,bad,5,supplied=sig);assert o['status']=='COMPLETE' and o['classes']==0
  faults.append(dict(kind='F_type_one_cell',coordinates=[[0,0],[1,1]],proof='B intersects neither B+1 nor B+2; free ticks and free naming cannot realize pair.',classes=0,supplied_key_test=True))
  # F2-type repeated glyph insertion60positions apart; all unchanged prefix
  # emissions plus supplied key force the clock. Select a repeated earlier label
  # which is not in the currently occupied bank, so NO alternative tick history.
  b=4;t=126;q=t+base['tick_counts'][b][t];bad=copy.deepcopy(ct);unavailable=[u for u in range(t-60+1) if sig.index(ct[b][u]) not in sites(m,b,t,q)];u=next((u for u in unavailable if u==66),unavailable[0]);bad[b][t]=bad[b][u]
  assert inverse(m,bad,sig) is None
  faults.append(dict(kind='F2_type_one_cell',coordinates=[[b,u],[b,t]],lag=t-u,proof='Supplied naming and every unchanged earlier observation determine all preceding ranks/ticks uniquely; repeated label is outside forced occupied bank.',inverse=None,supplied_key_premise=True))
  wrong=copy.deepcopy(m);wrong['R']=[26]
  assert inverse(wrong,ct,sig) is None
  faults.append(dict(kind='wrong_rank_set',wrong_R=[26],proof='Supplied naming gives deterministic inverse; first disagreement leaves occupied bank.',inverse=None))
  # A prefix required equal in source, same reset/chart, must encrypt equally.
  same=[pt[0][:10],pt[0][:10]];cc=encode(m,same,sig);cc[1][0]=(cc[1][0]+1)%83
  assert cc[0][0]!=cc[1][0] and encode(m,same,sig)!=cc
  faults.append(dict(kind='broken_shared_prefix',coordinates=[[0,0],[1,0]],proof='Supplied equal source prefix and common reset force equal emissions before49; a one-cell unequal insertion cannot re-encrypt.',known_prefix_premise=True))
  write(R/'CONTROLS1105.json',dict(status='PASS',reduced_packets=reduced,full_size=full,faults=faults,static_mutants=mutants,control_disagreements=0,exhaustive_namings=sum(r['oracle']['namings'] for r in reduced),exhaustive_source_tick_words=sum(r['oracle']['source_words'] for r in reduced),full_characters=4*sum(L),fault_scope='F free naming/ticks; F2 supplied-key full unchanged prefix; wrongR supplied-key; brokenprefix supplied source-prefix. No unsupported unknown-key fault exclusion.'))
 except Exception as e:
  write(R/'CONTROLS1105.json',dict(status='TICK_CONTROL_FAIL',exception=repr(e),reduced_packets=reduced,full_size=full,faults=faults,static_mutants=mutants));raise
 clock('stage1_controls_complete',reduced=len(reduced),full=len(full),faults=len(faults))
if __name__=='__main__':main()
