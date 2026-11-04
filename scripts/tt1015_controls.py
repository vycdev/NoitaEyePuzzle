"""Complete small positional comparisons, counter faults and source injection pilot."""
from tt1015_native import *
from tt1015_oracle import leaves

def bruteforce(rows,A,e=1,orth=True):
 good=set()
 for ids in itertools.product(range(len(rows)),repeat=9):
  strings=[rows[i]['text'][:n]for i,n in zip(ids,SHAPE)]
  if solve(strings,A,e,orth) is not None:good.add(ids)
 return good

def controls():
 clock('stage2_controls_before');checks=[]
 for i in range(12):
  A=27 if i<6 else 30;rng=random.Random(1015100000+i)
  words=['a'+rng.choice(ABC[A])+rng.choice(ABC[A]) for _ in range(4)]
  if i%3==1:words[3]='b'+words[3][1:]
  rows=[dict(line=j+1,runo=1 if i%2 else j%2+1,text=s) for j,s in enumerate(words)]
  toy=(1,[0,1,2]);oracle=set()
  for ids in itertools.product(range(len(rows)),repeat=3):
   if solve([rows[j]['text'] for j in ids],A,tree=toy) is not None:oracle.add(ids)
  out=run(rows,A,f'CONTROL_{i:02d}',cap=60,flag='toyAll')
  assert out['status']=='COMPLETE',out
  got={tuple(json.loads(x))for x in(ROOT/out['entries_path']).read_text().splitlines()}
  assert got==oracle,(i,len(got),len(oracle),next(iter(got^oracle),None))
  at=sum(len({rows[j]['runo']for j in t})==1 and all(rows[t[b]]['line']<rows[t[b+1]]['line']for b in range(2))for t in oracle)
  bt=sum(len({rows[j]['runo']for j in t})==1 for t in oracle)-at
  assert [out[k]for k in ['A','B','C','total']]==[at,bt,len(oracle)-at-bt,len(oracle)]
  checks.append(dict(case=i,A=A,tuples=len(got),complete_set_match=True,call=out));print('control',i,len(got),flush=True)
 write(R/'CONTROLS1015.json',dict(complete_set_comparisons=checks,passed=len(checks)==12))
 faults=[]
 for flag,words in [('faultFork',['a'*40]),('faultBudget',['abx'+'a'*37,'acy'+'a'*37]),('faultOrth',['a'*40])]:
  rows=[dict(line=j+1,runo=1,text=s)for j,s in enumerate(words)];oracle=bruteforce(rows,27)
  out=run(rows,27,'FAULT_'+flag,cap=60,flag=flag)
  assert out['status']=='COMPLETE' and out['total']!=len(oracle),(flag,out,len(oracle))
  faults.append(dict(fault=flag,caught=True,oracle_total=len(oracle),fault_total=out['total']))
 write(R/'FAULTS1015.json',dict(faults=faults,passed=all(f['caught']for f in faults)))
 clock('stage2_controls_checkpoint',comparisons=len(checks),faults=len(faults))

def pilot():
 clock('stage2_injection_pilot_before');tests=[]
 books=read(R/'RESERVATIONS1015.json')['books']
 # The source's nine contiguous book blocks are retained outside the opening
 # motif. This is an injected power control, not evidence of an untouched
 # natural passage or a fresh owner recovery gate.
 for j,b in enumerate(books):
  A=b['A'];rng=random.Random(1015200000+100*A+j);text=(G/'books'/f'A{A}_{b["book"]}.txt').read_text();offset=rng.randrange(len(text)-2000)
  rows=[dict(line=i+1,runo=1,text=text[offset+100*i:offset+100*i+40])for i in range(9)]
  truth=[list(r['text'])for r in rows]
  def plant(t,start=0):
   if isinstance(t,int):return
   depth,ch=t;ls=leaves(t)
   for p in range(start,depth):
    c=truth[ls[0]][p]
    for k in ls:truth[k][p]=c
   fork=rng.sample(ABC[A],len(ch))
   for c,child in zip(fork,ch):
    for k in leaves(child):truth[k][depth]=c
    plant(child,depth+1)
  from tt1015_oracle import TREE,leaves
  plant(TREE);truth=[''.join(s)for s in truth];assert exact(truth)
  cls,_=layout(A);positions=[]
  # One seeded private paid error per body path: all are beyond the last
  # shared prefix, and the corrected raw target is known independently.
  opens=[24,24,24,5,9,5,20,20,20]
  for i in range(9):
   p=rng.randrange(opens[i]+1,SHAPE[i])if SHAPE[i]>opens[i]+1 else opens[i]
   alts=[c for c in ABC[A]if cls[c]!=cls[truth[i][p]]];s=list(truth[i]);s[p]=rng.choice(alts);rows[i]['text']=''.join(s);positions.append(p)
  out=run(rows,A,f'PILOT_A{A}_{j}',cap=60,flag='target');admit=out['status']=='COMPLETE'and out['target_member'];assert admit,out
  corrected=solve([r['text'][:n]for r,n in zip(rows,SHAPE)],A);assert corrected and exact(corrected)
  mapping=list(ABC[A]);rng.shuffle(mapping);tr=dict(zip(ABC[A],mapping));dr=[dict(r,text=''.join(tr[c]for c in r['text']))for r in rows]
  dout=run(dr,A,f'PILOT_D1_A{A}_{j}',cap=60,flag='target');dexpect=solve([r['text'][:n]for r,n in zip(dr,SHAPE)],A)is not None
  assert dout['status']=='COMPLETE'and dout['target_member']==dexpect
  tests.append(dict(A=A,book=b['book'],book_offset=offset,positions=positions,admitted=admit,D1_admitted=dout['target_member'],D1_predicted=dexpect,construction='nine adjacent source blocks; injected exact motif; one paid raw corruption per path; not an untouched natural positive',calls=[out,dout]))
 write(R/'PILOT1015.json',dict(tests=tests,passed=all(t['admitted']for t in tests),per_alphabet={str(A):sum(t['A']==A and t['admitted']for t in tests)for A in [27,30]},owner_gate_credit=False))
 clock('stage2_injection_pilot_checkpoint',admitted=len(tests),D1_predicted=len(tests))
if __name__=='__main__':
 controls();pilot()
