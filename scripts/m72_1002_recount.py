"""Separate call inventory, physical witness and exact tree recount; no search."""
from m72_1002_common import *
from m72_1002_physical import encrypt,decode
from m72_1002_tree_recount import census

def unique_count(rows):
 texts=[r['text']for r in rows]
 def triple(f,n):
  g=collections.defaultdict(collections.Counter)
  for s in {s[:n]for s in texts if len(s)>=n}:g[s[:f]][s[f]]+=1
  return {p:sum(c.values())**3-3*sum(c.values())*sum(v*v for v in c.values())+2*sum(v**3 for v in c.values())for p,c in g.items()}
 left=collections.Counter();middle=collections.Counter();right=collections.Counter()
 for p,n in triple(24,30).items():left[p[:3]]+=n
 c10=collections.Counter(s[:10]for s in {s[:11]for s in texts if len(s)>=11});c9=collections.Counter()
 for p,n in c10.items():c9[p[:9]]+=n
 for p,n in triple(20,25).items():middle[p[:6]]+=n*(c9[p[:9]]-c10[p[:10]])
 c6=collections.Counter({s[:6]for s in texts if len(s)>=6});c5=collections.Counter();squares=collections.Counter()
 for p,n in c6.items():c5[p[:5]]+=n;squares[p[:5]]+=n*n
 for p,n in middle.items():
  a=c6[p];z=c5[p[:5]]-a;right[p[:3]]+=n*(z*z-(squares[p[:5]]-a*a))
 r2=collections.Counter()
 for p,n in right.items():r2[p[:2]]+=n
 return sum(n*(r2[p[:2]]-right[p])for p,n in left.items())

def parse(p):
 it=iter(Path(p).read_text().split());N,A,B,base=int(next(it)),int(next(it)),int(next(it)),int(next(it));cap=float(next(it));limit,mode,fault,skip=[int(next(it))for _ in range(4)]
 domains=[[int(next(it))for _ in range(int(next(it)))]for _ in range(4)];q=[int(next(it))for _ in range(83)];ct=[];crib=[]
 for _ in range(B):
  n,c=int(next(it)),int(next(it));ct.append([int(next(it))for _ in range(n)]);crib.append([int(next(it))for _ in range(c)])
 assert list(it)==[]
 return A,ct,crib,domains

def main():
 clock('stage5_recount_before');records=[json.loads(s)for s in (G/'calls1002.jsonl').read_text().splitlines()];assert len({x['name']for x in records})==len(records)
 classes=collections.Counter();witnesses=0;chars=0;caps=0
 for row in records:
  ip=G/'inputs'/(row['name']+'.in');op=G/'outputs'/(row['name']+'.jsonl');assert sha(ip)==row['input_sha256']and sha(op)==row['output_sha256']
  data=[json.loads(s)for s in op.read_text().splitlines()];stats=data[-1];hh=data[:-1];A,ct,crib,domains=parse(ip);assert len(hh)==stats['hits']==row['hits'];assert stats['exhaustive']==row['exhaustive'];caps+=not stats['exhaustive']
  if stats['exhaustive']:assert stats['words']==math.prod(map(len,domains))
  for h in hh:
   assert sorted(h['q'])==list(range(83));assert all(w in d for w,d in zip(h['w'],domains));assert all(t[:len(c)]==c for t,c in zip(h['text'],crib));assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct;assert decode('M61_A4',h['w'],h['q'],ct,A)==h['text'];witnesses+=1;chars+=sum(map(len,h['text']))
  classes['EYE_NULL'if row['name'].startswith('EYE_NULL')else'GATE_NULL'if row['name'].startswith('GATE_NULL')else row['name'].split('_')[0]]+=1
 # Both positional and unique-string totals use the separate weighted-prefix
 # inclusion/exclusion, rather than the production recursive tree counter.
 trees=[]
 for cell in read(R/'COUNTS1002.json')['cells']:
  rows=read(G/f'windows_{cell["cell"]}.json');x=census(rows);assert x['total']==cell['counts']['total'];u=unique_count(rows);assert u==cell['distinct_cribs_total'],(cell['cell'],u,cell['distinct_cribs_total']);same=sum(census([r for r in rows if r['runo']==k])['total']for k in {r['runo']for r in rows});assert same==0==cell['counts']['A']==cell['counts']['B'];trees.append(dict(cell=cell['cell'],total=x['total'],unique=u,A=0,B=0,C=x['total']))
 tiny=[]
 from m72_1002_tree import tuples as enumerate_tuples
 for A in [27,30]:
  e=read(G/f'menu_A{A}.json')['real'][0];small=[dict(line=i+1,runo=1,text=s)for i,s in enumerate(e['prefixes'])]
  tt=list(enumerate_tuples(small));sigs={tuple(small[k-1]['text'][:n]for k,n in zip(ls,SHAPES['A4']))for ls in tt};assert len(sigs)==unique_count(small);assert len(tt)==census(small)['total'];tiny.append(dict(A=A,positional=len(tt),distinct=len(sigs),passed=True))
 for name in ['POWER','GATE']:
  if not (R/f'{name}_OUTPUT_SEAL1002.json').exists():continue
  seal=read(R/f'{name}_OUTPUT_SEAL1002.json');p=G/f'{name}_calls.json';assert sha(p)==seal['calls_sha256'];rr=read(p);assert len(rr)==seal['calls'];assert digest({s['name']:s['output_sha256']for s in rr})==seal['outputs_digest']
 # Historical source pins and task build commitments remain unchanged.
 pins=read(R/'PINS1002.json')
 for p,v in {**pins['files'],**pins['source_files']}.items():assert sha(ROOT/p)==v['sha256']
 for p,v in read(R/'BUILD1002.json')['files'].items():assert sha(ROOT/p)==v
 if (R/'FREEZE1002.json').exists():
  for p,v in read(R/'FREEZE1002.json')['scripts'].items():assert sha(ROOT/p)==v,('frozen script changed',p)
 write(R/'RECOUNT1002.json',dict(passed=True,calls=len(records),classes=dict(classes),witnesses=witnesses,physically_reencrypted_characters=chars,caps=caps,trees=trees,tiny_oracles=tiny,input_output_seals=True,historical_pins=True,task_build_and_script_freeze=True,algorithm='Separate weighted-prefix positional and unique-string joins; per-call text parsing; separate physical card-movement replay, no search imported.'))
 clock('stage5_recount_checkpoint',calls=len(records),witnesses=witnesses,passed=True)
if __name__=='__main__':main()
