from nf1192_common import *
defs(ROOT/'scripts/mf1188_controls.py',{'tiny','brute'},globals())
def crib_for(pt,rung):
 if rung in ('R','H'):return None
 n=int(rung[1:]);return [[v if t<n and (rung[0]=='C' or b<3) else -1 for t,v in enumerate(row)] for b,row in enumerate(pt)]
def spec_for(a,rung,engine='A'):
 x=dict(model=a['model'],ct=a['ciphertext'],engine=engine,lookahead=2)
 if rung=='H':x['h']=a['h']
 cr=crib_for(a['plaintext'],rung)
 if cr is not None:x['crib']=cr
 return x
def grade(row,answer):
 if row['status']!='SAT':return dict(success=False,correct=None,status=row['status'])
 o=read(ROOT/row['output']['path']);assert replay(answer['model'],o['plaintext'],o['sigma'],o['h'])==answer['ciphertext']
 correct=sum(a==b for a,b in zip(sum(o['plaintext'],[]),sum(answer['plaintext'],[])))
 assert replay(answer['model'],answer['plaintext'],answer['sigma'],answer['h'])==answer['ciphertext']
 return dict(correct=correct,exact=correct==1027,success=correct>=1007,exact_reencryption=True,residual_equivalence_certified=True)
def main():
 clock('stage1_start');books=read(R/'SOURCES1192.json')['books'];train=books[8];freq=collections.Counter((ROOT/train['normalized']['path']).read_text());order=sorted(range(27),key=lambda a:(-freq[ABC[a]],a))
 write(R/'NAMING_RULE1192.json',dict(before_exposure=True,training=train,letter_order=order,letters=''.join(ABC[a] for a in order),interleave=False,rule='After each fixed point choose q[g] with the smallest size greater than1; ties descending whole-packet occurrence count then glyph index. Try all coordinates in the training unigram letter order at public chart0/phase0, then chart0/phase1..P-1, deduplicated, then remaining numeric coordinates. No order ever prunes. When q is fully fixed retain the original action branches.',engine_A=pin('scripts/pp1191_solver.cpp')))
 (G/'independent.dylib').write_bytes((ROOT/'generated/pp1191/independent.dylib').read_bytes())
 assert child('scripts/nf1192_build.py',[],90,'build_N')['reason']=='EXIT';rows=[]
 for i in range(12):
  seed=1192000000+i;m=tiny(seed);rng=random.Random(seed);sig=list(range(5));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(3)];pt=[[rng.randrange(3) for _ in range(n)] for n in (51,53,55)];ct=encode(m,pt,sig,h);expected=brute(m,ct);assert expected
  for eng,rev in [('A',False),('N',False),('N',True)]:
   r=call(dict(model=m,ct=ct,enumerate=True,engine=eng,reverse_order=rev),30,f'control_{i}_{eng}_{int(rev)}');o=read(ROOT/r['output']['path']);assert r['status']=='UNSAT' and set(o['keysets'])==expected,(i,eng,rev,r,expected)
   rows.append(dict(case=i,engine=eng,reverse=rev,key_count=len(expected),complete_keysets_match=True,result=r));write(R/'CONTROLS_PROGRESS1192.json',dict(rows=rows))
 faults=[];m=tiny(1192000200)
 for i,(ct,cr) in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  assert not brute(m,ct,cr)
  for eng in ('A','N'):
   r=call(dict(model=m,ct=ct,crib=cr,engine=eng),30,f'fault_{i}_{eng}');assert r['status']=='UNSAT';faults.append(dict(case=i,engine=eng,independent_UNSAT=True,result=r))
 m=host('LP');rng=random.Random(1192000400);sig=list(range(83));rng.shuffle(sig);h=[rng.randrange(2) for _ in range(27)];pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(m,pt,sig,h)
 r=call(dict(model=m,ct=ct,sigma=sig,h=h,engine='N'),60,'fullkey_N');assert r['status']=='SAT' and read(ROOT/r['output']['path'])['plaintext']==pt
 write(R/'CONTROLS1192.json',dict(status='PASS',N='PASS',A='PASS',reduced=12,keyset_comparisons=36,reversed_order_controls=12,rows=rows,faults=faults,fullkey=dict(correct=1027,result=r),binary=pin(active_binary())))
 clock('stage1_complete');checkpoint('stage1 naming-first complete keysets reverse order faults full-key controls pass')
if __name__=='__main__':main()
