"""Recount declared and realized action supports from saved main keys."""
from common877 import *
def stats(v):
 v=sorted(v);n=len(v);return dict(n=n,min=v[0]if n else None,median=(v[n//2]+v[(n-1)//2])/2 if n else None,max=v[-1]if n else None,mean=sum(v)/n if n else None)
def spans(sites,S):
 seen=set();out=[]
 for root in range(83):
  if root in seen:continue
  p=root;cycle=[]
  while p not in seen:seen.add(p);cycle.append(p);p=S[p]
  ix=[i for i,x in enumerate(cycle)if x in sites]
  if ix:
   gaps=[(ix[(i+1)%len(ix)]-ix[i])%len(cycle)or len(cycle)for i in range(len(ix))];out.append(dict(cycle=len(cycle),sites=len(ix),linear=max(ix)-min(ix),shortest_circular=len(cycle)-max(gaps)))
 return out
if __name__=='__main__':
 checkpoint('geometry_before');groups=collections.defaultdict(list);path=G/'main_geometry.jsonl'
 with path.open('w')as f:
  for slot in [0,1]:
   for p in lines(G/'main'/('part'+str(slot))/'packets.jsonl'):
    k=p['key'];S=k['S'];R=set(k['read']);d=k.get('dial');wf=set(d['WF'])if d else set(k['geometry']['support_X']);wn=set(d['WN'])if d else set(k['geometry']['support_Y']);tapes=k['tapes'];touch=[set(x for pair in ps for x in pair)for ps in tapes];moved=[{i for i in range(83)if U[i]!=S[i]}for U in k['actions']]
    z=dict(id=p['id'],trial=p['trial'],language=p['language'],declared_F=len(wf),declared_N=len(wn),P=sum(S[x]in R for x in R),WF_spans=spans(wf,S),WN_spans=spans(wn,S),realized_union=len(set.union(*moved)),tape_union=len(set.union(*touch)),realized_per_letter=stats([len(x)for x in moved]),tape_per_letter=stats([len(x)for x in touch]),attempts=sum(k.get('core_attempts',[])),guards=p['guards'],selected_guards=p['selected_guards'])
    groups[p['id']].append(z);f.write(canon(z)+'\n')
 out={}
 for a,rs in groups.items():
  out[a]={}
  for lang in ['all','en','fi']:
   vv=[r for r in rs if lang=='all'or r['language']==lang];out[a][lang]={key:stats([r[key]for r in vv])for key in ['declared_F','declared_N','P','realized_union','tape_union','guards','selected_guards']}
   for support in ['WF','WN']:
    for typ in ['linear','shortest_circular']:out[a][lang][support+'_'+typ]=stats([max((x[typ]for x in r[support+'_spans']),default=0)for r in vv])
 write(D/'GEOMETRY.json',dict(groups=out,bulk=dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=sha(path)),span_definition='Each support is projected separately onto every S-cycle. Linear span uses canonical least-site-rooted cycle order; circular span is cycle length minus largest wrap gap. Summary uses largest per-cycle span. Realized support is U_a[p]!=S[p], after cancellation; tape support counts all touched endpoints.'))
 checkpoint('geometry_complete')
