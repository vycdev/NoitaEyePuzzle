from em1133_consumer import *
def main():
 clock('consumer_controls_before');(R/'SOUNDNESS1133.md').write_text('''# SOUNDNESS1133 — before consumer controls

The copied1131 consumer exhausts all4mechanical settings,82affine multipliers and83offsets. It reverses naming and the public body chart, then identifies the source letter from disjoint homophone groups, checks that letter\'s exact phase and advances all rotor registers. At most one source continuation is possible for a fixed key. No language pruning or unproved symmetry is used. Complete means all27,224tuples checked; caps carry no exclusion/selection credit. The independent literal encoder uses its separate direct recurrence.

Reduced controls compare complete key/plaintext sets against an independent literal-prefix enumerator. Two faults are proved before consumer calls: a repeated consecutive glyph before49must come from a singleton letter block, because that block\'s emitted rotor always advances1. There are five singleton sites, so six distinct repeated glyphs cannot fit any injective naming. This argument is valid for arbitrary rotor history and all mechanical settings. Full-size supplied-key plants check exact state updates and retained keys. These controls are separate from source admission and confer no owner-gate credit.
''')
 rows=[]
 for i in range(12):
  n=5;A=2;sw=2;ls=[3,4];rng=random.Random(1133110000+i);key=[rng.randrange(4),1+rng.randrange(n-1),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(l)] for l in ls];ct=encode('EDGE_ROTORS',key,pt,n,A,sw);expected={}
  for k in range(4):
   for u in range(1,n):
    for v in range(n):
     texts=[]
     for b,row in enumerate(ct):
      prefix=[]
      for y in row:
       possible=[a for a in range(A) if literal2('EDGE_ROTORS',[k,u,v],[[] for _ in range(b)]+[prefix+[a]],n,A,sw)[b][-1]==y]
       if len(possible)!=1:break
       prefix.append(possible[0])
      if len(prefix)!=len(row):break
      texts.append(prefix)
     if len(texts)==len(ct):expected[tuple([k,u,v])]=texts
  rec,sol=census('EDGE_ROTORS',ct,f'consumer_reduced_{i}',n,A,sw,30);actual={tuple(w['key']):w['plaintext'] for w in sol};assert rec['status']=='COMPLETE' and actual==expected;rows.append(dict(case=i,all_keys=80,returned=len(sol),exact_key_text_set=True))
 ss=sizes('EDGE_ROTORS');S=sum(m==1 for m in ss);assert S==5
 faults=[]
 for i in range(2):
  proof=dict(before_consumer=True,singleton_sites=S,distinct_repeat_glyphs=S+1,argument='For every source letter a and phase p, next repeated source letter emits offset[a]+(p+1)modsize[a]. This equals the prior emission iff size[a]=1. Injective naming cannot map six different repeated glyphs to five singleton sites.')
  assert sum(all((p+1)%m==p for p in range(m)) for m in ss)==S
  write(R/f'CONSUMER_FAULT_PREMISE_{i}1133.json',proof);ct=[[0]*l for l in L]
  for j in range(S+1):ct[i][2*j]=ct[i][2*j+1]=(j+17*i)%83
  rec,sol=census('EDGE_ROTORS',ct,f'consumer_fault_{i}',cap=30);assert rec['status']=='COMPLETE' and not sol;faults.append(dict(fault=i,premise=proof,status='COMPLETE_EMPTY'))
 write(R/'CONSUMER_CONTROLS1133.json',dict(status='PASS',reduced=rows,faults=faults));clock('consumer_controls_complete');checkpoint('stage3 soundness twelve exhaustive controls and two proved faults')
if __name__=='__main__':main()
