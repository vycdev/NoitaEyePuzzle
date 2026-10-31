"""Report-only component origins; no output of this module reaches a label."""
from base766 import *

def links_from_edges(flat,edges):
 n=len(flat);u=R.UF(n);clean=R.UF(n);vertices=set();links=false=joins=falsejoins=0
 for x,y in edges:
  vertices.update([x,y]);bad=flat[x]!=flat[y];links+=1;false+=bad
  if u.root(x)!=u.root(y):joins+=1;falsejoins+=bad;u.union(x,y)
  if not bad:clean.union(x,y)
 return dict(links=links,false_links=false,joining_links=joins,false_joining_links=falsejoins,largest=max((len(g)for g in u.components()if len(g)>1),default=0),clean_largest=max((len(g)for g in clean.components()if len(g)>1),default=0),true_largest=max(collections.Counter(flat[p]for p in vertices).values(),default=0),detected_positions=len(vertices))

def block(q):
 _,hs,n=R.detect(q['S']);flat=sum(q['pt'],[]);edges=[];passages=[];p=F.plan(q['w'],q['mode']);ids=p['ids'];direct={tuple(sorted(e))for e in S.MAP}
 direct.update(tuple(sorted((OFF[i]+t,OFF[j]+t)))for i,j,f in S.TREE for t in range(f))
 direct.update(tuple(sorted((OFF[i]+t,OFF[j]+t)))for i,j,t in p['sites']);types=collections.Counter()
 for h in hs[:n]:
  ee=[(OFF[h.i]+h.s+t,OFF[h.j]+h.u+t)for t in range(h.n)];edges.extend(ee);bad=sum(flat[a]!=flat[b]for a,b in ee)
  passages.append(dict(length=h.n,offset=h.u-h.s,mixes=bad>0,false_links=bad))
  for a,b in ee:
   typ='false'if flat[a]!=flat[b]else'direct_imposed'if tuple(sorted((a,b)))in direct else'closure_imposed'if ids[a]==ids[b]else'natural'
   types[typ]+=1
 return dict(trial=q['trial'],id=q['id'],language=q['language'],**links_from_edges(flat,edges),unique_links=len(set(tuple(sorted(e))for e in edges)),types=dict(types),passages=passages)

def summarize(vals):
 out={}
 for a in sorted({x['id']for x in vals}):
  v=[x for x in vals if x['id']==a];allpass=sum((x['passages']for x in v),[]);j=sum(x['joining_links']for x in v);f=sum(x['false_joining_links']for x in v);links=sum(x['links']for x in v);fl=sum(x['false_links']for x in v)
  groups={}
  for dim in ['length','offset']:
   groups[dim]={str(k):dict(n=len(z:=[p for p in allpass if p[dim]==k]),mixing=sum(p['mixes']for p in z),false_links=sum(p['false_links']for p in z))for k in sorted({p[dim]for p in allpass})}
  out[a]=dict(n=len(v),joining_links=j,false_joining_links=f,false_joining_share=f/j if j else None,all_links=links,false_all_links=fl,false_all_share=fl/links if links else None,largest=describe([x['largest']for x in v]),true_largest=describe([x['true_largest']for x in v]),clean_largest=describe([x['clean_largest']for x in v]),types=dict(sum((collections.Counter(x['types'])for x in v),collections.Counter())),passages_by=groups)
 shares=[x['false_joining_share']for x in out.values()];label='LARGE_BY_FALSE_LINKS'if len(shares)==3 and all(x is not None and x>.5 for x in shares)else'LARGE_BY_TIES'if len(shares)==3 and all(x is not None and x<.25 for x in shares)else'LARGE_MIXED'
 return dict(classification='DESCRIPTIVE',label=label,link_definition='successful union edges in frozen detector/passage/position order; all-link multiset and unique counts also reported',cells=out)

def run():
 clock('stage4_start');native();vals=[];counts=collections.Counter()
 for q in rows(G/'main/packets.jsonl'):
  if q['control']or q['id']not in['K0_W2','R_6_3_W2','K0_W1']or counts[q['id']]>=256:continue
  vals.append(block(q));counts[q['id']]+=1
  if len(vals)==768:break
 assert dict(counts)=={a:256 for a in['K0_W2','R_6_3_W2','K0_W1']};save('origin_rows.json',vals,G);z=summarize(vals);save('ORIGINS.json',z);clock('stage4_complete',counts=dict(counts),label=z['label'])
