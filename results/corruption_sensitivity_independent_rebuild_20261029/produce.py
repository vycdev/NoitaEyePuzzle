#!/usr/bin/env python3
import json,pathlib,collections,math,statistics,hashlib,sys
from scipy.stats import beta
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'; Q=[[0,1],[1,10],[1,4],[1,2],[3,4]]
def read(p):return [json.loads(s) for s in p.read_text().splitlines() if s]
def put(p,rows):p.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
def sig(a):
 d={};return [d.setdefault(x,len(d)) for x in a]
def lcp(a,b):
 for n,(x,y) in enumerate(zip(a,b)):
  if x!=y:return n
 return min(len(a),len(b))
def witness(S,h,cuts,maximal=True):
 i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];n=h['end']-a
 assert n==h['other_end']-b and n>=24 and a>=cuts[i] and b>=cuts[j]
 x,y=S[i][a:a+n],S[j][b:b+n];assert sig(x)==sig(y)
 assert sum(u==v for u,v in zip(x,y))*4<=n and n-len(set(x))>=3
 if maximal:
  if a>cuts[i] and b>cuts[j]:assert sig(S[i][a-1:a+n])!=sig(S[j][b-1:b+n])
  if a+n<len(S[i]) and b+n<len(S[j]):assert sig(S[i][a:a+n+1])!=sig(S[j][b:b+n+1])
 assert h['arrows']==sorted(map(list,set(zip(x,y))))
def edge(H,k):
 h=H[k//2];i,j=h['i'],h['j'];d=h['offset'];m=dict(h['arrows'])
 return (i,j,h['start'],h['end'],d,m) if k%2==0 else (j,i,h['other_start'],h['other_end'],-d,{y:x for x,y in m.items()})
def cycle(H,ids):
 assert 2<=len(ids)<=8 and len(set(ids))==len(ids)
 e=[edge(H,x) for x in ids]; root=e[0][0]; assert root==min(x[0] for x in e); assert len({x[0] for x in e})==len(e)
 assert all(e[t][1]==e[(t+1)%len(e)][0] for t in range(len(e))); assert all(ids[t]!=(ids[(t+1)%len(ids)]^1) for t in range(len(ids)))
 assert ids[0]<(ids[-1]^1)
 d=0;lo=-10**9;hi=10**9
 for a,b,s,t,offset,m in e:lo=max(lo,s-d);hi=min(hi,t-d);d+=offset
 assert d==0 and lo<hi
 return e,lo,hi
def verify(S,r):
 H=r['H']; cuts=[max([lcp(x,S[j]) for j in range(i)] or [0]) for i,x in enumerate(S)];assert cuts==r['cuts']
 for h in H:witness(S,h,cuts)
 cert=r['cert'];v=r['score']; seen=set()
 historical={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 def hist(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in historical
 maps=[dict(h['arrows']) for h in H]; offsets=collections.defaultdict(set)
 for h in H:offsets[h['i'],h['j']].add(h['offset'])
 nc=sum(1 for i,f in enumerate(maps) for j,g in enumerate(maps[:i]) if not(hist(H[i]) and hist(H[j])) for x in f.keys()&g.keys() if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]])
 assert v['passages']==len(H) and v['extras']==sum(not hist(h) for h in H) and v['max_offsets']==max(map(len,offsets.values()),default=0) and v['noncommuting']==nc
 adj=collections.defaultdict(list)
 for k in range(len(H)*2):adj[edge(H,k)[0]].append(k)
 best=bad=0
 for a in range(len(S)):
  for k in adj[a]:
   e=edge(H,k)
   for t in adj[e[1]]:
    f=edge(H,t)
    if f[1]==a:continue
    for u in adj[f[1]]:
     g=edge(H,u)
     if g[1]!=a or e[4]+f[4]+g[4]:continue
     lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
     if lo>=hi:continue
     good=fail=0
     for x in set(S[a][lo:hi]):
      if g[5][f[5][e[5][x]]]==x:good+=1
      else:fail+=1
     bad+=fail
     if not fail:best=max(best,good)
 assert (best,bad)==(v['triangle_agreements'],v['triangle_failures'])
 thresholds={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
 expected={k:v[k] is not None and v[k]>=t and not(k=='closures' and v['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and bad) for k,t in thresholds.items()}
 assert v['hits']==expected and v['joint']==all(expected.values())
 for path in cert['cycles']:
  cycle(H,path);key=tuple(path);assert key not in seen;seen.add(key)
 if v['closure_status']=='AT_LEAST':assert len(seen)>=69 and v['closures']==69
 if v['closure_status']=='EXACT':assert len(seen)==v['closures'] and len(seen)<69
 if v['closure_status']=='UNKNOWN':assert v['closures'] is None and not v['hits']['closures']
 ns=set()
 for a,b,x in cert['noncommuting']:
  assert a>b; f=dict(H[a]['arrows']);g=dict(H[b]['arrows']);assert x in f and x in g and g[x] in f and f[x] in g and f[g[x]]!=g[f[x]];assert (a,b,x) not in ns;ns.add((a,b,x))
 if v['hits']['noncommuting']:assert len(ns)>=119
 if cert['triangle'] is not None:
  e,lo,hi=cycle(H,cert['triangle']);assert len(e)==3
  labels=set(S[e[0][0]][lo:hi]); assert all(e[2][5][e[1][5][e[0][5][x]]]==x for x in labels); assert len(labels)==v['triangle_agreements']
 elif v['triangle_agreements']:raise AssertionError('missing triangle')
 return True
def prepare(which):
 d=json.loads((G/'design.json').read_text()); ps={x['trial']:x for x in read(G/'baseline.jsonl')}; ids=sorted(ps); chosen=set(ids)
 if which=='pilot':chosen=set([t for lang in ('en','fi') for t in [i for i in ids if ps[i]['language']==lang][:4]])
 rows=[]
 for a in d['rows']:
  if a['trial'] not in chosen:continue
  p=ps[a['trial']];s=[x[:] for x in p['S']]
  for act in a['actions']:
   for body,pos,old,new in act['edits']:assert s[body][pos]==old;s[body][pos]=new
  rows.append({'trial':p['trial'],'language':p['language'],'quota':a['quota'],'S':s})
 put(G/(which+'_input.jsonl'),rows);print(which,'prepared',len(rows))
def final(which):
 inp=read(G/(which+'_input.jsonl')); measures=read(G/(which+'_measure.jsonl'));assert len(inp)==len(measures)
 seen=set();out=[]
 design=json.loads((G/'design.json').read_text()); old=design['original']; plans={(x['trial'],tuple(x['quota'])):x for x in design['rows']}; ps={x['trial']:x for x in read(G/'baseline.jsonl')}; accounting={(x['trial'],tuple(x['quota'])):x for x in read(G/'design_audit.jsonl')}
 for q,r in zip(inp,measures):
  key=(q['trial'],tuple(q['quota']));assert key not in seen and key==(r['trial'],tuple(r['quota']));seen.add(key)
  plan=plans[key]; original=ps[q['trial']]['S']; rebuilt=[x[:] for x in original]; H0=old[str(q['trial'])]; acts=[]
  def survives(h):return sig(rebuilt[h['i']][h['start']:h['end']])==sig(rebuilt[h['j']][h['other_start']:h['other_end']])
  for a in plan['actions']:
   before=survives(H0[a['id']])
   for body,pos,prior,value in a['edits']:assert rebuilt[body][pos]==prior;rebuilt[body][pos]=value
   acts.append({'id':a['id'],'action_broken':not survives(H0[a['id']]),'was_already_broken':not before,'edits':len(a['edits'])})
  assert rebuilt==q['S']; broken=[i for i,h in enumerate(H0) if not survives(h)]; ac=accounting[key];selected=plan['order']
  assert ac['original_count']==len(H0) and ac['selected']==len(selected) and ac['broken_original']==len(broken) and ac['broken_ids']==broken and ac['broken_selected']==sum(i in broken for i in selected) and ac['incidentally_broken']==sum(i not in selected for i in broken) and ac['restored']==sum(a['action_broken'] and a['id'] not in broken for a in acts) and ac['edit_count']==sum(a['edits'] for a in acts) and ac['doubles']==sum(x==y for s in rebuilt for x,y in zip(s,s[1:])) and ac['actions']==[{**a,'final_broken':a['id'] in broken} for a in acts]
  verify(q['S'],r)
  if q['quota']==[0,1]:
   keys=['i','j','start','end','other_start','other_end','offset'];assert [{k:h[k] for k in keys} for h in r['H']]==old[str(q['trial'])]
  orig={(h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'],h['offset']) for h in old[str(q['trial'])]}; new=sum((h['i'],h['j'],h['start'],h['end'],h['other_start'],h['other_end'],h['offset']) not in orig for h in r['H'])
  out.append({'trial':q['trial'],'language':q['language'],'quota':q['quota'],'score':r['score'],'accounting':accounting[key],'new_passages':new})
 n=8 if which=='pilot' else 64
 assert len(out)==n*5 and len({x['trial'] for x in out})==n
 assert all(sum(x['quota']==q for x in out)==n for q in Q)
 put(G/(which+'_closed.jsonl'),out)
 tables={}
 for lang in ['pooled','en','fi']:
  group=[x for x in out if lang=='pooled' or x['language']==lang]; tables[lang]={}
  for quota in Q:
   z=[x for x in group if x['quota']==quota]; base={x['trial']:x for x in group if x['quota']==[0,1]}; table={}
   for item in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','joint']:
    def hit(x):return x['score']['joint'] if item=='joint' else x['score']['hits'][item]
    valid=[x for x in z if item not in ('closures','joint') or x['score']['closure_status']!='UNKNOWN'];k=sum(hit(x) for x in valid);N=len(valid); lo=None if not N else 0 if k==0 else beta.ppf(.025,k,N-k+1);hi=None if not N else 1 if k==N else beta.ppf(.975,k+1,N-k)
    table[item]={'hits':k,'n':N,'reference_ci95':[lo,hi],'unknown':len(z)-N,'paired_gains':sum(hit(x) and not hit(base[x['trial']]) for x in valid if item not in ('closures','joint') or base[x['trial']]['score']['closure_status']!='UNKNOWN'),'paired_losses':sum(not hit(x) and hit(base[x['trial']]) for x in valid if item not in ('closures','joint') or base[x['trial']]['score']['closure_status']!='UNKNOWN')}
   tables[lang][str(quota)]={'items':table,'median_broken_fraction':statistics.median(x['accounting']['broken_original']/x['accounting']['original_count'] if x['accounting']['original_count'] else 0 for x in z),'median_edits':statistics.median(x['accounting']['edit_count'] for x in z),'new_passages':sum(x['new_passages'] for x in z),'closure_status':dict(collections.Counter(x['score']['closure_status'] for x in z))}
 (G/(which+'_tables.json')).write_text(json.dumps(tables,indent=2,sort_keys=True)+'\n');print(which,'finalized',len(out))
if __name__=='__main__':
 {'prepare':prepare,'final':final}[sys.argv[1]](sys.argv[2])
