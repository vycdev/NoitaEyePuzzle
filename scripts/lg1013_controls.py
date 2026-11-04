import sys;sys.dont_write_bytecode=True
from lg1013_run import *
from lg1013_actions import pull,readers

def small_encrypt(pt,w,q,A,N):
 out=[];rs=readers(A,N)
 for row in pt:
  deck=[q.index(p)for p in range(N)];c=[]
  for a in row:c.append(deck[rs[a]]);deck=[deck[p]for p in pull('M61_A4',tuple(w),a,A,N)]
  out.append(c)
 return out

def main():
 clock('stage1_controls_begin');rows=[];summaries=[];faults={};failed={}
 for i in range(12):
  rng=random.Random(1013011000+i);A,N=2,7;w=[rng.randrange(A),rng.randrange(A),0,0];q=list(range(N));rng.shuffle(q);text=[[rng.randrange(A)for _ in range(8)]for _ in range(2)];ct=small_encrypt(text,w,q,A,N);cr=[p[:i%4]for p in text]
  if i%4==3:cr[1]=[1-x for x in cr[1]]
  p=default(ct,cr,A,N,en=1)
  expected=set()
  for ww in itertools.product(range(A),range(A),[0],[0]):
   for qq in itertools.permutations(range(N)):
    t=decode(ww,list(qq),ct,A,N)
    if t is not None and all(t0[:len(c)]==c for t0,c in zip(t,cr)):expected.add((ww,qq))
  got,base=solve(f'control_base_tiny{i}',p,0);got2,lds=solve(f'control_lds_tiny{i}',p,1);summaries.extend([base,lds])
  signature=lambda rows:{(tuple(h['keyword']),tuple(h['q']))for h in rows if h['type']=='witness'}
  assert base['status']in['EMPTY','EXHAUSTIVE']and lds['status']in['EMPTY','EXHAUSTIVE']
  assert signature(got)==signature(got2)==expected,'FAILED_CONTROL exact reduced sets'
  rows.append(dict(case=i,complete_keys=len(expected),lds_base_and_independent_oracle_identical=True))
  if i==0:
   dropped=got[0]['keyword'][0];p2=dict(p);p2['domains']=[[1-dropped],list(range(A)),[0],[0]];fout,fs=solve('control_dropped_keyword',p2,1);summaries.append(fs)
   faults['dropped_legal_keyword']=signature(fout)=={h for h in expected if h[0][0]!=dropped}and signature(fout)!=expected
 tests=[]
 for i,A in enumerate([27,30,27,30]):
  rng=random.Random(1013012000+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];text=[[rng.randrange(A)for _ in range(n)]for n in L];ct=PHYSICAL.encrypt('M61_A4',w,q,text,A)
  write(G/f'answers/control{i}.json',dict(q=q,keyword=w,text=text,A=A));p=default(ct,text,A,cap=15)
  for arm in [1,2]:
   got,s=solve(f'control_whole_a{arm}_p{i}',p,arm);summaries.append(s);tests.append((i,A,arm,p,got,s))
 seal('CONTROLS_OUTPUT_SEAL1013.json',summaries)
 full=[]
 for i,A,arm,p,got,s in tests:
  ans=read(G/f'answers/control{i}.json');truth=any(verify(h,p)==ans['text']for h in got if h['type']=='witness')
  assert truth,'FAILED_CONTROL whole text'
  full.append(dict(case=i,A=A,arm=arm,exact_characters=1027,keys=s['keys'],status=s['status'],independent_reencryption=True))
 ans=read(G/'answers/control0.json');bad=ans['q'][:];bad[0]=bad[1]
 try:PHYSICAL.encrypt('M61_A4',ans['keyword'],bad,ans['text'],27)
 except AssertionError:faults['nonbijective_naming']=True
 else:faults['nonbijective_naming']=False
 ct=PHYSICAL.encrypt('M61_A4',ans['keyword'],ans['q'],ans['text'],27);continuous=PHYSICAL.encrypt('M61_A4',ans['keyword'],ans['q'],[sum(ans['text'],[])],27)[0]
 faults['missing_body_reset']=continuous!=sum(ct,[])
 assert all(faults.values())and len(faults)==3
 write(R/'CONTROLS1013.json',dict(lds='PASS',anneal='PASS',reduced_complete_sets=rows,whole_text=full,planted_faults=faults,scope='Reduced exact answer sets plus four full-text plants per arm. Procedural output seals, no OS-enforced blinding.'))
 clock('stage1_controls_complete')
if __name__=='__main__':main()
