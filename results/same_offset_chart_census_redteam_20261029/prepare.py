#!/usr/bin/env python3
import copy,itertools,json,time
import census,rebuild,verify,codec

def audit(p,row,direct=False):
 # Recreate complete packet from raw arrays; direct enumeration where requested.
 expected=census.build(p,direct=direct)
 assert row==expected
 for g in row['groups']:
  ws=g['windows'];i,j,d=g['i'],g['j'],g['offset'];maps=[]
  for l,r in ws:
   maps.append(list(set(zip(p['S'][i][l:r],p['S'][j][l+d:r+d]))))
  assert verify.verify(maps,g['edges'],g['clique'],g['classes'],g['permutations'])==(g['lower'],g['upper'])
 return True

def assert_rejected(fn):
 try:fn()
 except (AssertionError,KeyError,IndexError,ValueError):return
 raise AssertionError('corruption accepted')

def run():
 t=time.monotonic();basic=rebuild.checks();pos,neg=rebuild.detector_fixture();verify.tests()
 # Real coloring and verifier on every labelled graph with four or fewer vertices.
 num=0
 for n in range(1,5):
  pairs=list(itertools.combinations(range(n),2))
  for mask in range(1<<len(pairs)):
   edges={e for k,e in enumerate(pairs) if mask>>k&1};maps=[{} for _ in range(n)]
   for k,(a,b) in enumerate(sorted(edges)):
    maps[a][k]=2*k;maps[b][k]=2*k+1
   g=census.graph(maps)
   valid=[c for c in rebuild.partitions(n) if all(c[i]!=c[j] for i,j in edges)]
   assert g['exact']==min(max(c)+1 for c in valid);num+=1
 assert num==75
 assert rebuild.event({0:1,1:2,2:3},{0:1,1:2,2:4})[0]
 assert not rebuild.event({0:1},{2:1})[0] and rebuild.event({0:1},{2:1})[3]
 assert not rebuild.event({0:1},{0:1})[0] and not rebuild.event({0:1},{2:3})[0]
 assert [('overlap' if q<0 else 'touch' if q==0 else 'gap') for q in (-1,0,1)]==['overlap','touch','gap']
 p=next(census.records());row=census.build(p);audit(p,row)
 assert row['hits'] and row['groups'] and row['comparisons']
 for mutation in ('arrow','window','edge','class','permutation','grade','aggregation'):
  bad=copy.deepcopy(row)
  if mutation=='arrow':bad['hits'][0]['arrows'][0]=(0,999)
  if mutation=='window':bad['hits'].pop()
  if mutation=='edge':bad['groups'][0]['edges'].clear()
  if mutation=='class':bad['groups'][0]['classes'][0].clear()
  if mutation=='permutation':bad['groups'][0]['permutations'][0][0]=bad['groups'][0]['permutations'][0][1]
  if mutation=='grade':bad['comparisons'][0]['grades'][0]=not bad['comparisons'][0]['grades'][0]
  if mutation=='aggregation':bad['cohort']='CORRUPT'
  assert_rejected(lambda:audit(p,bad))
 assert census.finalize([],0)=='EMPTY_EVENT'
 assert census.finalize([],1)=='INCOMPLETE'
 assert census.finalize([],0,inputs=False)=='MISSING_INPUT'
 assert census.finalize([],0,discrepancies=1)=='DISCREPANCY'
 r={'groups':[{'exact':None}],'comparisons':[]};assert census.finalize([r],1)=='CAPPED_INTERVAL'
 r={'groups':[{'exact':2}],'comparisons':[{'event':True}]};assert census.finalize([r],1)=='PASS'
 print(json.dumps({'basic':basic,'actual_graphs':num,'detector_positive':pos,'detector_negative':neg,'mutations_rejected':7,'finalizers':6,'elapsed':time.monotonic()-t},indent=2))
if __name__=='__main__':run()
