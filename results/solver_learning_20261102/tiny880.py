import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
def perfect(v):
 if not v:yield [];return
 for j in range(1,len(v)):
  for tail in perfect(v[1:j]+v[j+1:]):yield [[v[0],v[j]]]+tail
def triples(pool):
 for sites in itertools.combinations(pool,6):yield from perfect(list(sites))
def catalogue(p,key):
 witnesses={};texts=set();count=0
 for x in triples(key['X']):
  for y in triples(key['Y']):
   k=dict(key,swaps=[x+y]+key['swaps'][1:]);m=mapping(k);count+=1
   try:v=decode(p,m)
   except ValueError:continue
   assert [PH.encrypt(k,b) for b in v]==p['cipher'];witnesses[tuple(m)]=v;texts.add(digest(v))
 return witnesses,texts,count
if __name__=='__main__':
 clock('tiny_before');rows=[]
 for j in range(8):
  key=build_key(880230000+j,13,6);r=random.Random(880231000+j)
  pt=[[r.randrange(6) for _ in range(36 if j<4 else 8)] for _ in range(2)];cipher=[PH.encrypt(key,b) for b in pt]
  if j in (1,3):cipher[0][-1]=(cipher[0][-1]+1)%13
  p=dict(id='tiny'+str(j),N=13,A=6,D=key['D'],read=key['read'],cipher=cipher,source_language='en',source_book='tiny',unknown_order=list(range(6)),solver_seed=j,null=False)
  write(G/'inputs'/(p['id']+'.json'),p);write(G/'answers'/(p['id']+'.json'),dict(key=key,source=dict(pt=pt)))
  expected,texts,n=catalogue(p,key);assert n==1575
  results={}
  for arm in ('P','PI','PIN','COUNT'):
   i=solve(p,arm,1,60,extra=dict(enumerate=True));z=i['z'];assert z['status']!='UNKNOWN',(j,arm)
   if arm=='COUNT':assert z['class_count']==len(expected) and z['distinct_plaintexts']==len(texts),(j,arm,z['class_count'],len(expected),z['distinct_plaintexts'],len(texts))
   else:
    found={tuple(t) for t in z['all_T']};assert found==set(expected),(j,arm,len(found),len(expected),len(set(expected)-found));assert z['distinct_plaintexts']==len(texts)
   results[arm]={f:z[f] for f in ('nodes','seconds','status','solutions','distinct_plaintexts','domain_cuts','path_passes','conflicts','branches')}
  for f in ('nodes','solutions','domain_cuts','path_passes','conflicts','branches'):assert results['P'][f]==results['PI'][f],(j,f)
  row=dict(id=j,catalogue=n,legal_keys=len(expected),distinct_plaintexts=len(texts),results=results,all_legal_keys_retained=True)
  rows.append(row);write(D/'TINY.json',dict(passed=True,rows=rows));print(row,flush=True)
 checkpoint('tiny_complete',passed=True,catalogues=len(rows))
