"""Soundness before controls, exact reduced census and proved puzzle faults."""
from m94_1131_static import *
def main():
 clock('stage2_before');admitted=read(R/'PROPOSALS1131.json')['admitted'];assert admitted==['SINGLETON_CLOCK']
 (R/'SOUNDNESS1131.md').write_text('''# SOUNDNESS1131 — written before control calls

SINGLETON_CLOCK has27disjoint source-letter blocks, summing to83sites, with sizes fixed by Hamilton apportionment from declared English-frequency constants and a minimum of one. At clock t and mechanical k, source a occupies offset[a]+(t+k*a)modsize[a]. After49a known body permutation is applied. Undoing affine naming and that chart identifies at most one source letter, because blocks are disjoint; checking its phase is therefore an exact inverse. The C++consumer receives the complete public occupied-site table and enumerates every k,u,v, without language pruning, source guessing or an unproved gauge quotient. A COMPLETE result exhausts27224paid tuples. A cap is UNKNOWN for exclusion and is never selected. Reduced n5/A2has80paid tuples. Every proposed nonstatic machine also has the separately runnable generic stateful census from stage1; it is not admitted by these controls.

The native algorithm uses inverse membership. The independent certificate algorithm enumerates each source a and multiplier u in the FORWARD rule and solves v=y-u*site for each observed cell. The bitset intersection is exactly the complete finite key set. An empty intersection certifies the glyph facts incompatible with every paid key. Greedy deletion followed by one nonempty key witness for each removed atom proves deletion minimality at individual physical-cell granularity. The literal direct recurrence independently re-encrypts every complete recovered key and each deletion witness, with no call to production step/encode/decode.

Reduced controls exhaust every key and source-letter option in the literal implementation, compare the whole key/plaintext set with C++, and independently compare the forward bitset count. The full-size supplied-key plant uses a fresh synthetic uniform source; it is an encoder/consumer control, not an admission source or a recovery gate. True key membership and exact independent re-encryption are required. These tests do not assert its prose or Eye facts.

Four faults are proved BEFORE consumer calls. In the common identity chart before49, a glyph repeated at neighbouring clocks must belong to a singleton source block: every nonsingleton block advances one place and cannot occupy the same site twice at those clocks. Injective naming sends distinct repeated glyphs to distinct singleton sites. Thus S+1distinct adjacent-repeat glyphs cannot fit the Ssingleton sites, even under unrestricted naming. Four fresh labelled faults impose this pigeonhole contradiction in different bodies. Their finite-domain UNSAT is separately certified by the forward checker before the native calls. No old ring-chart proof or unverified copy equation is used.

UNARY_SCREEN1100is existential across different source paths; a singleton block gives an actual Fwitness, while the minimum-two periodic designs cannot emit Funder any key. This is independent of whether a particular finite development source happens to display F. All exact natural mask witnesses have independent literal replay. Empty natural bridge domains only reject the declared fixed-source/full-state-join constructor; they are not general cipher impossibility proofs.
''')
 build_static();rows=[];faults=[]
 for i,model in enumerate(admitted):
  clock('stage2_model_before',model=model);rng=random.Random(1131100000+i);n=5;A=2;key=[rng.randrange(4),rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(j)] for j in [7,8]];ct=encode(model,key,pt,n,A,3);assert literal2(model,key,pt,n,A,3)==ct
  expected={}
  for k in range(4):
   for u in range(1,n):
    for v in range(n):
     kk=[k,u,v];texts=[];good=True
     for b,row in enumerate(ct):
      rr=[]
      for t,y in enumerate(row):
       opts=[]
       for a in range(A):
        candidate=[[] for _ in range(b)]+[[0]*t+[a]]
        if literal2(model,kk,candidate,n,A,3)[b][-1]==y:opts.append(a)
       if len(opts)!=1:good=False;break
       rr.append(opts[0])
      if not good:break
      texts.append(rr)
     if good:expected[tuple(kk)]=texts
  rec,solutions=static_call(model,ct,'control_reduced',n,A,3,30);actual={tuple(w['key']):w['plaintext'] for w in solutions};assert rec['status']=='COMPLETE' and actual==expected
  cert,bits=forward_certificate(model,ct,'control_reduced_forward',n,A,3);assert bits.bit_count()==len(expected)
  reduced=dict(seed=1131100000+i,n=n,A=A,all_keys=80,native=rec,expected_keys=len(expected),all_key_text_sets_equal=True,forward_count=bits.bit_count())
  rng=random.Random(1131110000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=encode(model,key,pt);assert literal2(model,key,pt)==ct
  fullp=G/'answers/control_full.json';write(fullp,dict(seed=1131110000+i,model=model,key=key,plaintext=pt,ciphertext=ct))
  rec,solutions=static_call(model,ct,'control_full',cap=30);assert rec['status']=='COMPLETE' and any(w['key']==key and w['plaintext']==pt for w in solutions)
  assert all(literal2(model,w['key'],w['plaintext'])==ct for w in solutions)
  full=dict(seed=1131110000+i,characters=1027,supplied_key_exact=True,true_key_kept=True,native=rec,all_keys_literal_reencrypt=True,artifact=pin(fullp))
  ss=sizes(model);singleton=[j for j,m in enumerate(ss) if m==1];S=len(singleton);assert 2*(S+1)<=49
  for f in range(4):
   clock('stage2_fault_before',fault=f);bad=copy.deepcopy(ct);b=f;labels=random.Random(1131120000+f).sample(range(83),S+1)
   for j,y in enumerate(labels):bad[b][2*j]=bad[b][2*j+1]=y
   # Premise proved independently before ANY native call.
   offsets=[sum(ss[:a]) for a in range(27)];singles={offsets[a] for a in singleton};checked=0
   for k in range(4):
    for t in range(48):
     left={offsets[a]+(t+k*a)%ss[a] for a in range(27)};right={offsets[a]+(t+1+k*a)%ss[a] for a in range(27)};assert left&right==singles;checked+=1
   proof=dict(type='singleton_pigeonhole',before_native=True,body=b,distinct_adjacent_repeat_glyphs=S+1,available_singleton_sites=S,all4k48neighbour_banks_checked=checked,unrestricted_naming_contradiction=True,argument='Distinct repeated glyphs require distinct singleton sites; there are S+1glyphs and only Ssites.')
   c,bb=forward_certificate(model,bad,f'FAULT_{f}');assert c['status']=='UNSAT' and bb==0
   faultp=G/f'inputs/fault_{f}.json';write(faultp,dict(ciphertext=bad,premise=proof));rc,ws=static_call(model,bad,f'fault_{f}',cap=30);assert rc['status']=='COMPLETE' and not ws
   faults.append(dict(fault=f,seed=1131120000+f,premise=proof,independent_certificate=pin(R/f'FAULT_{f}_CERT1131.json'),native=rc,artifact=pin(faultp),status='PASS'))
  rows.append(dict(model=model,reduced=reduced,full=full,status='PASS'))
 write(R/'CONTROLS1131.json',dict(status='PASS',admitted_designs=admitted,reduced=1,full_size_supplied_key=1,proven_faults=faults,rows=rows,no_Eye_read=True))
 repairs=read(R/'BUILD_REPAIRS1131.json');repairs['repairs'].append(dict(stage=2,cause='Pre-control inspection: round2 hidden-sheet model missing from generic decoder graph branch',change='Include LIFT_TC166 in graph inverse branch; no admission outputs altered; fixed before any consumer control.'));write(R/'BUILD_REPAIRS1131.json',repairs)
 clock('stage2_complete',controls='PASS',faults=4);checkpoint('stage2 soundness reduced exhaustive full plant and four proven faults')
if __name__=='__main__':main()
