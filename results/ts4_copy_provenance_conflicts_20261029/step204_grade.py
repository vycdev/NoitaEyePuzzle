import json,sys,time,collections,itertools,hashlib,importlib.util,os
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';sys.path.insert(0,str(P))
from step204_scatter import run
from step204_direct import direct,normalized
from step204_books import load
BOOKS=None

def verify(p,z):
 global BOOKS
 if BOOKS is None: BOOKS=load()
 text,alphabet=BOOKS[p['book']['id']]
 nodes=p['nodes'];state=[[None]*len(s) for s in z['pt']]; roots={}; propagation={}
 for i,n in enumerate(nodes):
  assert n['id']==i
  if n['address'] is not None: assert alphabet.index(text[n['address']])==n['value']
  assert 0<=n['op']<len(p['ops'])
  typ=n['type']; op=p['ops'][n['op']]
  if 'body' not in n: roots[(typ,n['op'],n['offset'])]=i
  if n['parent'] is not None:
   if typ=='background_copy': expected=roots[('background_source',n['op'],n['offset'])]
   elif typ=='motif_copy': expected=roots[('motif_source',next(q['id'] for q in p['ops'] if q['type']=='motif_source'),n['offset'])]
   elif typ=='BE3_copy': expected=roots[('BE3_source',n['op'],n['offset'])]
   elif typ=='tree_copy': expected=roots[('tree_letter',n['op'],n['offset'])]
   elif typ=='tree_propagate':
    if n['op'] not in propagation: propagation[n['op']]=state[op['from']][n['pos']]
    expected=propagation[n['op']]
   else: raise AssertionError(typ)
   assert n['parent']==expected
   assert n['parent']<i and nodes[n['parent']]['value']==n['value'] and nodes[n['parent']]['address']==n['address']
  if 'body' in n:
   b,t=n['body'],n['pos'];assert n['previous']==state[b][t];state[b][t]=i
 assert state==p['state']
 assert [[nodes[x]['value'] for x in row] for row in state]==z['pt']
 assert len(p['plans'])==z['structural_attempts'] and p['plans'][-1]['accepted'] and not any(x['accepted'] for x in p['plans'][:-1])
 for a,c in zip(z['pt'],z['S']):
  assert run(z['key'],c,4,True)[0]==a
  assert run(z['key'],a,4,False)[0]==c

def ancestor(nodes,x):
 while nodes[x]['parent'] is not None:x=nodes[x]['parent']
 return x

def grade(z,p,h):
 groups=collections.defaultdict(list)
 for a in h['H']:
  m={};rev={};i,j,off=a['i'],a['j'],a['offset']
  for t in range(a['start'],a['end']):
   x,y=z['S'][i][t],z['S'][j][t+off];assert (x not in m or m[x]==y) and (y not in rev or rev[y]==x);m[x]=y;rev[y]=x
  assert sorted(m.items())==sorted(map(tuple,a['arrows']))
  groups[i,j,off].append((a,m))
 pairs=[];nodes=p['nodes']
 for key,ws in groups.items():
  if len(ws)<2:continue
  for (a,m),(b,n) in itertools.combinations(ws,2):
   common=m.keys() & n.keys();agree={x for x in common if m[x]==n[x]};dis=common-agree;inverse=[(x,u,y) for x,y in m.items() for u,v in n.items() if y==v and x!=u];ov=set(range(a['start'],a['end']))&set(range(b['start'],b['end']));forced={z['S'][key[0]][t] for t in ov};assert forced<=agree
   event=len(agree)>=2 and bool(dis);equal=[];shared=[];detail=[]
   if event:
    for w in (a,b):
     i,j,off=w['i'],w['j'],w['offset'];rows=[]
     for t in range(w['start'],w['end']):
      l=p['state'][i][t];r=p['state'][j][t+off];aa,bb=ancestor(nodes,l),ancestor(nodes,r);rows.append({'pos':t,'equal':nodes[l]['value']==nodes[r]['value'],'shared':aa==bb,'left':l,'right':r,'root_left':aa,'root_right':bb,'left_op':nodes[l]['op'],'right_op':nodes[r]['op']})
     equal.append(all(x['equal'] for x in rows));shared.append(all(x['shared'] for x in rows));detail.append(rows)
   gap=max(a['start'],b['start'])-min(a['end'],b['end']);kind='overlap' if gap<0 else ('touching' if gap==0 else 'nonoverlap')
   pairs.append({'key':key,'windows':[a,b],'conflict':bool(dis or inverse),'event':event,'agree':sorted(agree),'forced':sorted(forced),'off_overlap':sorted(agree-forced),'disagree':sorted(dis),'inverse':inverse,'geometry':kind,'both_equal':bool(event and all(equal)),'both_shared':bool(event and all(equal) and all(shared)),'equal':equal,'shared':shared,'positions':detail})
 return {'trial':z['trial'],'language':z['language'],'opportunity_groups':sum(len(ws)>1 for ws in groups.values()),'hit_count':len(h['H']),'pairs':pairs}

def main(stage):
 data=list(map(json.loads,open(G/(stage+'_trace.jsonl'))));hs=list(map(json.loads,open(G/(stage+'_detected.jsonl'))));assert len(data)==len(hs);t0=time.monotonic();rows=[]
 for d,h in zip(data,hs):
  z,p=d['packet'],d['provenance'];assert z['trial']==h['trial'];verify(p,z);rows.append(grade(z,p,h))
 positives=[i for i,r in enumerate(rows) if any(x['both_equal'] for x in r['pairs'])];non=[i for i,r in enumerate(rows) if i not in positives][:16]
 if not positives: positives=[i for i,r in enumerate(rows) if r['opportunity_groups']]
 for i in sorted(set(positives+non)):
  assert direct(data[i]['packet']['S'])==list(map(normalized,hs[i]['H']))
 out={'packets':len(rows),'direct_indices':sorted(set(positives+non)),'seconds':time.monotonic()-t0,'rows':rows}
 (G/(stage+'_grades.json')).write_text(json.dumps(out,separators=(',',':'))+'\n')
 print(json.dumps({'stage':stage,'packets':len(rows),'direct':len(set(positives+non)),'seconds':out['seconds']}))
if __name__=='__main__':main(sys.argv[1])
