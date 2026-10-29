#!/usr/bin/env python3
"""Independent step 217 census, fixed 100000-node coloring budget."""
import collections,itertools,json,sys,time
import precheck,rebuild,verify
CAP=100000

def graph(maps):
 n=len(maps); edges=[(i,j) for i,j in itertools.combinations(range(n),2) if not rebuild.compatible(list(maps[i].items())+list(maps[j].items()))]
 E=set(edges); adj=[{j if i==v else i for i,j in E if v in (i,j)} for v in range(n)]
 clique=[]
 for v in sorted(range(n),key=lambda v:(-len(adj[v]),v)):
  if all(v in adj[w] for w in clique):clique.append(v)
 best=[[v] for v in range(n)]; nodes=0; capped=False
 def search(classes,left):
  nonlocal nodes,capped,best
  if nodes>=CAP: capped=True;return
  nodes+=1
  if not left:
   if len(classes)<len(best):best=[c[:] for c in classes]
   return
  if len(classes)>=len(best) or len(best)==len(clique):return
  v=max(left,key=lambda x:(len({k for k,c in enumerate(classes) if any(y in adj[x] for y in c)}),len(adj[x]),-x))
  rest=left-{v}
  for c in classes:
   if not any(w in adj[v] for w in c):
    c.append(v);search(classes,rest);c.pop()
  classes.append([v]);search(classes,rest);classes.pop()
 search([],set(range(n)))
 ps=[]
 for c in best:
  union=dict(pair for v in c for pair in maps[v].items());free=iter(sorted(set(range(83))-set(union.values())))
  ps.append([union[x] if x in union else next(free) for x in range(83)])
 assert verify.verify([list(m.items()) for m in maps],edges,clique,best,ps)==(len(clique),len(best))
 return {'edges':edges,'clique':clique,'classes':best,'permutations':ps,'nodes':nodes,'capped':capped,'lower':len(clique),'upper':len(best),'exact':len(best) if len(clique)==len(best) else None}

def origins(record):
 P=record['pt']; out=[[set() for _ in row] for row in P]
 for e in record.get('baseline_events',[]):
  for z,token in enumerate(e['tokens']):
   i=e['body']; t=e['at']+z
   if t<len(P[i]) and P[i][t]==token:out[i][t].add(e['source']+z)
 for e in record.get('edits',[]):
  for i in e['members']:
   for z,token in enumerate(e['tokens']):
    t=e['at']+z
    if t<len(P[i]) and P[i][t]==token:out[i][t].add(e['start']+z)
 return out

def build(record, direct=False):
 S=record['S']; P=record['pt']; cuts=rebuild.cuts(S); hits=[]; groups=[]; comparisons=[]; origin=origins(record)
 for i,j in itertools.combinations(range(len(S)),2):
  xs=rebuild.scan(S[i],S[j],cuts[i],cuts[j])
  if direct: assert xs==rebuild.direct(S[i],S[j],cuts[i],cuts[j])
  grouped=collections.defaultdict(list)
  for d,l,r in xs:
   arrows=dict(zip(S[i][l:r],S[j][l+d:r+d])); assert rebuild.compatible(list(arrows.items()))
   hit={'i':i,'j':j,'offset':d,'start':l,'end':r,'arrows':sorted(arrows.items()),'equal_plaintext':P[i][l:r]==P[j][l+d:r+d]}
   hits.append(hit);grouped[d].append(hit)
  for d,ws in sorted(grouped.items()):
   if len(ws)<2:continue
   maps=[dict(w['arrows']) for w in ws];cert=graph(maps)
   groups.append({'i':i,'j':j,'offset':d,'windows':[[w['start'],w['end']] for w in ws],**cert})
   for k,h in itertools.combinations(range(len(ws)),2):
    a,b=ws[k],ws[h];ev,agree,disagree,inv=rebuild.event(maps[k],maps[h]); ol=max(a['start'],b['start']);oh=min(a['end'],b['end'])
    forced=set(S[i][ol:oh]) if ol<oh else set(); assert forced<=agree
    gap=max(a['start'],b['start'])-min(a['end'],b['end'])
    comparisons.append({'i':i,'j':j,'offset':d,'windows':[[a['start'],a['end']],[b['start'],b['end']]],'relation':'overlap' if gap<0 else 'touch' if gap==0 else 'gap','gap':max(0,gap),'agreements':sorted(agree),'forced':sorted(forced),'off_overlap':sorted(agree-forced),'disagreements':sorted(disagree),'inverse':inv,'event':ev,'grades':[a['equal_plaintext'],b['equal_plaintext']],'copy_matches':[sum(bool(origin[i][t]&origin[j][t+d]) for t in range(w['start'],w['end'])) for w in (a,b)],'overlap_plain_equal':sum(P[i][t]==P[j][t+d] for t in range(ol,max(ol,oh))),'overlap_length':max(0,oh-ol),'fringe_plain_equal':sum(P[i][t]==P[j][t+d] for w in (a,b) for t in range(w['start'],w['end']) if not ol<=t<oh),'fringe_length':sum(1 for w in (a,b) for t in range(w['start'],w['end']) if not ol<=t<oh)})
 return {'cohort':record['_cohort'],'trial':record['trial'],'language':record['language'],'book':record['book'],'key_hash':record['key_hash'],'source_hash':record['source_hash'],'cuts':cuts,'hits':hits,'groups':groups,'comparisons':comparisons}

def records():
 for name,idx,ident in precheck.SPEC:
  n=0
  with open(precheck.P['pins'][idx]['path']) as f:
   for line in f:
    p=json.loads(line)
    if p['id']!=ident or p.get('control',False):continue
    for key in ('trial','stage','language','book','source_hash','key_hash'):assert p[key]==precheck.P['identities'][name][n][key]
    p['_cohort']=name;yield p;n+=1
    if n==64:break
  assert n==64

def summarize(rows):
 out={}
 for name,_,_ in precheck.SPEC:
  subset=[r for r in rows if r['cohort']==name];cs=[c for r in subset for c in r['comparisons']];gs=[g for r in subset for g in r['groups']]
  out[name]={'packets':len(subset),'opportunity':sum(bool(r['comparisons']) for r in subset),'conflict':sum(any(g['edges'] for g in r['groups']) for r in subset),'event_packets':sum(any(c['event'] for c in r['comparisons']) for r in subset),'gap_event_packets':sum(any(c['event'] and c['relation']=='gap' for c in r['comparisons']) for r in subset),'comparisons':len(cs),'events':sum(c['event'] for c in cs),'groups':len(gs),'graph_counts':dict(collections.Counter(str(g['exact']) for g in gs)),'capped':sum(g['capped'] for g in gs),'event_grades':dict(collections.Counter(str(sum(c['grades'])) for c in cs if c['event'])),'event_relations':dict(collections.Counter(c['relation'] for c in cs if c['event'])),'forced':sum(len(c['forced']) for c in cs if c['event']),'off_overlap':sum(len(c['off_overlap']) for c in cs if c['event'])}
 return out

def finalize(rows,expected=384,discrepancies=0,inputs=True):
 if not inputs:return 'MISSING_INPUT'
 if len(rows)!=expected:return 'INCOMPLETE'
 if discrepancies:return 'DISCREPANCY'
 if any(g['exact'] is None for r in rows for g in r['groups']):return 'CAPPED_INTERVAL'
 if not any(c['event'] for r in rows for c in r['comparisons']):return 'EMPTY_EVENT'
 return 'PASS'
if __name__=='__main__':
 mode=sys.argv[1];t=time.monotonic(); rows=[]
 for p in records():
  if mode=='pilot' and p['trial'] not in {precheck.P['identities'][p['_cohort']][i]['trial'] for i in range(2)}:continue
  rows.append(build(p,direct=mode=='pilot'))
  print('progress',mode,len(rows),round(time.monotonic()-t,2),file=sys.stderr,flush=True)
 print(json.dumps({'rows':rows,'summary':summarize(rows),'elapsed':time.monotonic()-t},separators=(',',':')))
