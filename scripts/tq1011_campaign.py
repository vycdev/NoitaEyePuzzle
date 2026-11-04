"""Frozen synthetic error pilots. No Eye imports or reads."""
import sys;sys.dont_write_bytecode=True
from tq1011_search import *
from tq1011_source import make,PAIRS,validate_framing,TREE
from tq1011_nulls import null904

def menus(A):
 if A==27:
  p=LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json';spec=next(x for x in read(ROOT/'results/marathon72_1002_20261104/MENU1002.json')['arms']if x['A']==27);assert sha(p)==spec['menu_sha256'];x=read(p);return x['real'],x['D1']+x['D2']
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');out=[]
 for k in ['A30_real','A30_decoy']:
  p=ROOT/idx[k]['path'];assert sha(p)==idx[k]['sha256'];out.append([json.loads(x)for x in p.read_text().splitlines()])
 return out

def crib(entry,A,shape=188):return [[ABC[A].index(c)for c in s[:n]]for s,n in zip(entry['prefixes'],SHAPES[shape])]
def corrupt(known,A,e,seed):
 # Mix inherited opening mistakes and private branch mistakes. Each body path
 # has exactly e actual paid errors, without pooling budgets across bodies.
 rng=random.Random(seed);out=[r[:]for r in known];edits=[]
 private=all(len(r)>OPEN[b]for b,r in enumerate(known))
 shared=e if not private else (1 if e==2 or seed%2==0 else 0)
 groups=[[(b,t)for b in range(9)]for t in rng.sample(range(2),shared)]
 for b,row in enumerate(known):
  for t in rng.sample(range(OPEN[b],len(row)),e-shared):groups.append([(b,t)])
 for coords in groups:
  b,t=coords[0];old=known[b][t];assert all(known[c][u]==old for c,u in coords)
  new=rng.choice([a for a in range(A)if cost(old,a,A,True)])
  for c,u in coords:out[c][u]=new
  edits.append(dict(coordinates=coords,old=old,new=new,paid=1))
 assert all(sum(cost(x,y,A,True)for x,y in zip(a,b))==e for a,b in zip(known,out));return out,edits

def stats_of(s):
 rows=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()];return [x for x in rows if x.get('keyword_stats')]
def seal(stage,results):write(R/(stage+'_OUTPUT_SEAL1011.json'),dict(sealed_before_answer_read=True,outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in results]))