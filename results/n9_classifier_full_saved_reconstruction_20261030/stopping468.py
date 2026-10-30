"""Post-seal supplemental stop census; undefined bootstrap posteriors are non-wins."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json,pathlib,itertools,math
from fractions import Fraction as F
import numpy as np
from engine468 import load_seeds
from rebuild468 import pool,vectors
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve()
def probability(seeds):
 p=pool(seeds);n=len(seeds);c=p['centre']; count=n**n
 if c is None:return {'win':0.,'undefined':count,'ordered':count}
 raw=[[F(d.get(t,(0,0))[0])*F(d.get(t,(0,0))[1])*draw for t in p['keys']] for draw,d in seeds];scale=max(max(row) for row in raw)
 mat=np.array([[float(v/scale) for v in row] for row in raw]);scores=mat@p['ball'].T;win=0;undefined=0
 for v,m in vectors(n):
  weights=np.asarray(v)@mat
  if sum(weights)<=0:undefined+=m;continue
  ballscore=np.asarray(v)@scores;winner=int(np.flatnonzero(ballscore==max(ballscore))[0])
  if np.array_equal(p['ball'][winner],p['ball'][c]):win+=m
 return {'win':win/count,'undefined':undefined,'ordered':count}
def test():
 a=(0,1,2)*12; b=(0,1,2)*9+(0,2,1)*3
 seeds=[(1,{}),(2,{a:(F(1),F(1))}),(3,{})]
 p=probability(seeds);assert p['win']==19/27 and p['undefined']==8
 seeds4=seeds+[(1,{b:(F(1),F(1))})];p=pool(seeds4);expanded=0;undefined=0
 for choice in itertools.product(range(4),repeat=4):
  sample=[seeds4[i] for i in choice];q=pool(sample)
  if q['centre'] is None:undefined+=1;continue
  selected=p['keys'][p['centre']];winner=q['keys'][q['centre']]
  from rebuild468 import dist
  if all((dist(t,selected)<=9)==(dist(t,winner)<=9) for t in p['keys']):expanded+=1
 d=probability(seeds4);assert d['win']==expanded/256 and d['undefined']==undefined
 return {'two_and_three_seed_empty':True,'ordered_four_unequal_draws':True}
def main():
 checks=test();out={}
 for f in sorted((R/'generated'/'exports').glob('*.json')):
  x=json.loads(f.read_text());seeds=load_seeds(x,476);rows=[]
  for k in range(2,min(4,len(seeds))+1):
   z=probability(seeds[:k]);rows.append({'n':k,**z,'stable':z['win']>=.8})
   if z['win']>=.8:break
  out[f.stem]=rows
 (R/'generated'/'stopping_supplement.json').write_text(json.dumps({'checks':checks,'rows':out},sort_keys=True,indent=2)+'\n');print('supplemental census',len(out))
if __name__=='__main__':main()
