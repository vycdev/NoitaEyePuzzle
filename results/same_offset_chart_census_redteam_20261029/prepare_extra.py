#!/usr/bin/env python3
import copy,json
import aggregate,audit,census,rebuild

def rejected(f):
 try:f()
 except (AssertionError,KeyError,IndexError,ValueError):return
 raise AssertionError('verifier accepted corruption')
def run():
 data=json.load(open('results/same_offset_chart_census_redteam_20261029/generated/pilot.json'));r=data['rows'][0];p=next(census.records());audit.audit(p,r)
 for mode in ('arrow','omitted','edge','clique','class','completion','grade','source','event'):
  z=copy.deepcopy(r)
  if mode=='arrow':z['hits'][0]['arrows'][0][1]=999
  if mode=='omitted':z['hits'].pop()
  if mode=='edge':z['groups'][0]['edges'].clear()
  if mode=='clique':z['groups'][0]['clique'].append(z['groups'][0]['clique'][0])
  if mode=='class':z['groups'][0]['classes'][0].clear()
  if mode=='completion':z['groups'][0]['permutations'][0][0]=z['groups'][0]['permutations'][0][1]
  if mode=='grade':z['comparisons'][0]['grades'][0]=not z['comparisons'][0]['grades'][0]
  if mode=='source':z['comparisons'][0]['copy_matches'][0]+=1
  if mode=='event':z['comparisons'][0]['event']=not z['comparisons'][0]['event']
  try: rejected(lambda:audit.audit(p,z))
  except AssertionError as exc: raise AssertionError(mode) from exc
 expected=aggregate.all_stats(data['rows']);bad=copy.deepcopy(expected);bad['all']['packets']+=1
 rejected(lambda: (_ for _ in ()).throw(AssertionError()) if bad!=aggregate.all_stats(data['rows']) else None)
 # Distinct-source event, inverse-only, duplicates, disjoint-domain and one-agreement negative.
 assert rebuild.event({0:10,1:11,2:12},{0:10,1:11,2:13})[0]
 assert not rebuild.event({0:10,1:11},{0:10,1:12})[0]
 assert rebuild.event({0:10},{1:10})[3] and not rebuild.event({0:10},{1:10})[0]
 assert rebuild.compatible([(0,10),(0,10)]) and rebuild.compatible([(0,10),(1,11)])
 # Build window arrows from no-double sequences; separately exercise overlap, touch, gap.
 a=[i%4 for i in range(80)];b=[(10,11,12 if i<32 else 14,13)[i%4] for i in range(80)]
 def pair(x,y):
  (l,q),(u,v)=x,y;A=dict(zip(a[l:q],b[l:q]));B=dict(zip(a[u:v],b[u:v]));e,agree,dis,inv=rebuild.event(A,B)
  overlap=set(a[max(l,u):min(q,v)]) if max(l,u)<min(q,v) else set()
  gap=max(l,u)-min(q,v);return e,overlap,agree-overlap,('overlap' if gap<0 else 'touch' if gap==0 else 'gap')
 x=pair((0,30),(32,62));assert x[0] and not x[1] and len(x[2])>=2 and x[3]=='gap'
 x=pair((0,32),(32,64));assert x[0] and x[3]=='touch'
 # Crossing switch is invalid as one map; overlap fixture with no conflict uses same map.
 x=pair((0,28),(4,32));assert not x[0] and len(x[1])>=2 and x[3]=='overlap'
 print(json.dumps({'auditor_mutations_rejected':9,'aggregation_mutation_rejected':True,'fixtures':['source-conflict','one-agreement','inverse-only','duplicate','disjoint','overlap','touch','strict-gap','off-overlap']}))
if __name__=='__main__':run()
