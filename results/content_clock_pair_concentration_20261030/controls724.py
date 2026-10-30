import json, pathlib, itertools, sys
from instrument724 import literal,bits,measure,PAIRS
P=pathlib.Path(__file__).parent

def pair(streaks,n=80,opening=0):
 a=[i%2 for i in range(n)]; b=[2+i%2 for i in range(n)]
 for s,e in [(0,opening-1),*streaks]:
  for i in range(s,e+1):b[i]=a[i]
 return a,b

def physical(spec,n=100):
 s=[[10*(t%2)+i for t in range(n)] for i in range(9)]
 for i,j,lo,hi in spec:
  for t in range(lo,hi+1):s[j][t]=s[i][t]
 assert all(all(x!=y for x,y in zip(v,v[1:])) for v in s)
 return s

def main():
 tests={}
 for k in (3,4,7,8,12,13):
  a,b=pair([(2,k+1)]); expected=(0,[(2,k+1)],k,65)
  assert literal(a,b)==bits(a,b)==expected;tests['length'+str(k)]=True
 for s in [physical([(0,1,2,9),(0,1,20,27)]), physical([(0,1,2,9),(2,3,20,27)])]:
  assert measure(s,literal)==measure(s,bits)
 one,two=[measure(s) for s in [physical([(0,1,2,9),(0,1,20,27)]),physical([(0,1,2,9),(2,3,20,27)])]]
 assert (one['n8'],one['isolated8'],len(one['pairs'][0]['runs']))==(1,True,2)
 assert (two['n8'],two['isolated8'],two['rest'])==(2,False,8)
 a,b=pair([(31,33),(64,66)],opening=5); d,r,h,hi=literal(a,b);assert d==5 and r==[(31,33),(64,66)] and h==3 and hi==70
 a,b=pair([(32,33),(64,66)]);d,r,h,hi=literal(a,b);assert r==[(32,33),(64,64)] and h==1 and hi==65
 assert literal([0,1],[0,1])==(2,[],0,2)
 assert literal([0,1,2,3],[4,1,2])==(0,[(1,2)],2,3)
 zero=measure(physical([]));assert zero['S2']==0 and zero['top2'] is None and len(zero['top_pair_ties'])==0
 # Pair deletion retains the second long pair; deletion of its two bodies removes it.
 cross=measure(physical([(0,1,2,9),(0,2,20,27)])); assert cross['rest']==8
 left=[p['maximum'] for p in cross['pairs'] if 0 not in p['pair'] and 1 not in p['pair']];assert max(left)==0
 counts=[18,11]+[2]*18+[1]+[0]*15;assert len(counts)==36 and sum(counts)==66 and sum(sorted(counts,reverse=True)[:2])*66==29*sum(counts)
 assert counts[0]+counts[PAIRS.index((6,8))]!=29
 tests.update(dict(two_runs_one_pair=True,two_pairs=True,openings=True,horizons=True,unequal=True,all_equal=True,zero=True,ties=True,pair_vs_bodies=True,exact_29_66=True,physical_no_double=True))
 (P/'PRIMITIVE_CONTROLS.json').write_text(json.dumps(tests,sort_keys=True,indent=2)+'\n')
 print('primitive controls pass',len(tests))
if __name__=='__main__':main()
