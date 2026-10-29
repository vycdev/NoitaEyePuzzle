#!/usr/bin/env python3
"""Independent main-data witness verifier; direct enumeration for selected packets."""
import collections,itertools,json,sys,time
import census,precheck,rebuild,verify

def audit(p,r,full_direct=False):
 S=p['S'];P=p['pt'];cuts=rebuild.cuts(S)
 assert r['cuts']==cuts
 for i,j in itertools.combinations(range(9),2):
  given=[(h['offset'],h['start'],h['end']) for h in r['hits'] if (h['i'],h['j'])==(i,j)]
  assert given==rebuild.scan(S[i],S[j],cuts[i],cuts[j])
  if full_direct:assert given==rebuild.direct(S[i],S[j],cuts[i],cuts[j])
  for h in (h for h in r['hits'] if (h['i'],h['j'])==(i,j)):
   l,q,d=h['start'],h['end'],h['offset']; pairs=list(zip(S[i][l:q],S[j][l+d:q+d])); m=dict(pairs)
   assert sorted(map(tuple,h['arrows']))==sorted(m.items()) and rebuild.compatible(pairs)
   assert h['equal_plaintext']==(P[i][l:q]==P[j][l+d:q+d])
 expected=collections.defaultdict(list)
 for h in r['hits']:expected[(h['i'],h['j'],h['offset'])].append([h['start'],h['end']])
 expected={k:v for k,v in expected.items() if len(v)>1}
 observed={(g['i'],g['j'],g['offset']):g['windows'] for g in r['groups']}
 assert expected==observed and len(observed)==len(r['groups'])
 wanted=collections.Counter((i,j,d,tuple(a),tuple(b)) for (i,j,d),ws in expected.items() for a,b in itertools.combinations(ws,2))
 actual=collections.Counter((c['i'],c['j'],c['offset'],tuple(c['windows'][0]),tuple(c['windows'][1])) for c in r['comparisons'])
 assert wanted==actual
 origin=[[set() for _ in msg] for msg in P]
 for e in p.get('baseline_events',[]):
  for z,token in enumerate(e['tokens']):
   i=e['body'];pos=e['at']+z
   if pos<len(P[i]) and P[i][pos]==token:origin[i][pos].add(e['source']+z)
 for e in p.get('edits',[]):
  for i in e['members']:
   for z,token in enumerate(e['tokens']):
    pos=e['at']+z
    if pos<len(P[i]) and P[i][pos]==token:origin[i][pos].add(e['start']+z)
 for g in r['groups']:
  i,j,d=g['i'],g['j'],g['offset'];maps=[list(set(zip(S[i][l:q],S[j][l+d:q+d]))) for l,q in g['windows']]
  assert verify.verify(maps,g['edges'],g['clique'],g['classes'],g['permutations'])==(g['lower'],g['upper'])
  assert g['exact'] is None or g['lower']==g['exact']==g['upper']
 for c in r['comparisons']:
  i,j,d=c['i'],c['j'],c['offset']; (l,q),(u,v)=c['windows']; A=dict(zip(S[i][l:q],S[j][l+d:q+d]));B=dict(zip(S[i][u:v],S[j][u+d:v+d]))
  agree=sorted(x for x in A if x in B and A[x]==B[x]);different=sorted(x for x in A if x in B and A[x]!=B[x]);inverse=any(x!=y and A[x]==B[y] for x in A for y in B)
  lo=max(l,u);hi=min(q,v);forced=sorted(set(S[i][lo:hi])) if lo<hi else []
  assert c['agreements']==agree and c['disagreements']==different and c['inverse']==inverse and c['event']==(len(agree)>=2 and len(different)>0)
  assert c['forced']==forced and c['off_overlap']==sorted(set(agree)-set(forced))
  assert c['grades']==[P[i][l:q]==P[j][l+d:q+d],P[i][u:v]==P[j][u+d:v+d]]
  gap=max(l,u)-min(q,v)
  assert c['relation']==('overlap' if gap<0 else 'touch' if gap==0 else 'gap') and c['gap']==max(0,gap)
  assert c['copy_matches']==[sum(bool(origin[i][t]&origin[j][t+d]) for t in range(x,y)) for x,y in ((l,q),(u,v))]
  inside=list(range(lo,max(lo,hi)));outside=[t for x,y in ((l,q),(u,v)) for t in range(x,y) if not lo<=t<hi]
  assert c['overlap_length']==len(inside) and c['overlap_plain_equal']==sum(P[i][t]==P[j][t+d] for t in inside)
  assert c['fringe_length']==len(outside) and c['fringe_plain_equal']==sum(P[i][t]==P[j][t+d] for t in outside)
 return True
if __name__=='__main__':
 t=time.monotonic(); data=json.load(open(sys.argv[1]));rows=data['rows']; count=collections.Counter();direct=0
 for p,r in zip(census.records(),rows):
  assert p['_cohort']==r['cohort'] and p['trial']==r['trial'];lang=p['language'];key=(p['_cohort'],lang);count[key]+=1
  # First two per language includes pilot and 24 additional packets when manifest alternates.
  selected=count[key]<=3
  audit(p,r,selected);direct+=selected
  if sum(count.values())%24==0:print('verified',sum(count.values()),round(time.monotonic()-t,2),file=sys.stderr,flush=True)
 assert len(rows)==sum(count.values())==384
 assert census.summarize(rows)==data['summary']
 print(json.dumps({'packets':len(rows),'direct_packets':direct,'groups':sum(len(r['groups']) for r in rows),'comparisons':sum(len(r['comparisons']) for r in rows),'elapsed':time.monotonic()-t},indent=2))
