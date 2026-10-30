#!/usr/bin/env python3
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[x]='1'
import collections,datetime,hashlib,itertools,json,statistics,sys,time
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; SRC=Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_source_side_lateness_20261030'); START=datetime.datetime.fromisoformat('2026-10-30T01:24:32+00:00'); TR=[398100006,398100000,398100007,398100001,398100008,398100002,398100015,398100003]; AR=['NAT','AIM','PLANT','LATE']; LENGTHS=(98,102,117,101,136,123,118,119,113); PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20); OPEN=(24,24,24,5,9,5,20,20,20)
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); n=(now-START).total_seconds(); print(s,now.isoformat(),n,flush=True); assert n<9600
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=now.isoformat(),elapsed=n,remaining=10800-n))+'\n')
def digest(p):
 b=Path(p).read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(Path(p).read_text())
def lcp(a,b):
 i=0
 while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
 return i
def direct(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  d=lcp(a,b)
  if not 0<d<min(len(a),len(b)):continue
  for k in range(1,65):
   if d+k<min(len(a),len(b)):
    o[k-1]+=1;h[k-1]+=a[d+k]==b[d+k]
 return h,o
def masks(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  eq=[x==y for x,y in zip(a,b)]
  if not eq or not eq[0] or all(eq):continue
  d=eq.index(False)
  for k,v in enumerate(eq[d+1:d+65]):o[k]+=1;h[k]+=int(v)
 return h,o
def passage(S,h):
 i,j=h['i'],h['j'];a,b=h['start'],h['end'];c,e=h['other_start'],h['other_end']; assert 0<=i<j<len(S) and 0<=a<b<=len(S[i]) and 0<=c<e<=len(S[j]);assert c-a==h['offset'] and e-b==h['offset'] and b-a==h['length']==e-c
 x,y=S[i][a:b],S[j][c:e];m=dict(zip(x,y));assert len(m)==len(set(m.values())) and all(m[v]==w for v,w in zip(x,y));assert sorted([v,w] for v,w in m.items())==h['arrows'];assert h['distinct']==len(m) and h['strength']==len(x)-len(m) and h['literal_equalities']==sum(v==w for v,w in zip(x,y));assert len(x)>=24 and h['strength']>=3 and 4*h['literal_equalities']<=len(x)
def geometry(S,H,oracle=False):
 edges=collections.defaultdict(list)
 for h in H:edges[h['i'],h['j']].append(h)
 rows=[]
 for a,b,c in itertools.combinations(range(len(S)),3):
  for u,v,w in itertools.product(edges[a,b],edges[b,c],edges[a,c]):
   d,e,f=u['offset'],v['offset'],w['offset']
   if d+e!=f:continue
   lo=max(u['start'],v['start']-d,w['start']);hi=min(u['end'],v['end']-d,w['end'])
   if lo>=hi:continue
   maps=[dict(x['arrows']) for x in (u,v,w)];labels=set(S[a][lo:hi]);bad={x for x in labels if x not in maps[0] or maps[0][x] not in maps[1] or x not in maps[2] or maps[1][maps[0][x]]!=maps[2][x]}
   if oracle:
    vals=[];trip=(u,v,w)
    for i,j,k in itertools.permutations((a,b,c)):
     def edge(x,y):
      for z in trip:
       if (z['i'],z['j'])==(x,y):return z['offset'],z['start'],z['end'],dict(z['arrows'])
       if (z['i'],z['j'])==(y,x):return -z['offset'],z['other_start'],z['other_end'],{n:m for m,n in z['arrows']}
     d1,l1,r1,m1=edge(i,j);d2,l2,r2,m2=edge(j,k);d3,l3,r3,m3=edge(i,k);assert d1+d2==d3
     coords=[t for t in range(l1,r1) if l2<=t+d1<r2 and l3<=t<r3]; assert coords
     lab={S[i][t] for t in coords};bads={x for x in lab if x not in m1 or m1[x] not in m2 or x not in m3 or m2[m1[x]]!=m3[x]}
     vals.append((len(lab)-len(bads),len(coords),bool(bads)))
    assert len(set(vals))==1 and vals[0]==(len(labels)-len(bad),hi-lo,bool(bad))
   rows.append(dict(bodies=[a,b,c],offsets=[d,e,f],interval=[lo,hi],support=len(labels)-len(bad),overlap=hi-lo,conflicts=sorted(bad),edges=[[z['start'],z['end'],z['offset']] for z in (u,v,w)]))
 m=max((x['support'] for x in rows),default=0);o=max((x['overlap'] for x in rows),default=0);conf=sum(bool(x['conflicts']) for x in rows)
 return dict(triangles=len(rows),max_support=m,max_overlap=o,conflicts=conf,category='no_triangles' if not rows else 'short_overlap' if o<25 else 'repeated_label_long_overlap' if m<25 else 'support_at_least_25',sixth=m>=25 and conf==0,witness=max(rows,key=lambda z:z['support'],default=None))
def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q
def codec(k,seq,decode=False):
 pos=inverse(k['deck']);inv=[inverse(u) for u in k['actions']];out=[];last=None;reads=k['read']
 for v in seq:
  if decode:a=reads.index(pos[v]);c=v
  else:a=v;c=pos.index(reads[a])
  assert c!=last;out.append(a if decode else c);last=c;pos=[inv[a][s] for s in pos]
 return out
def validate(qs,trials):
 identity(qs,trials);by={(q['trial'],q['id']):q for q in qs}
 chars=0
 for t in trials:
  orig=[by[t,a] for a in AR];lang='en' if t in (398100006,398100007,398100008,398100015) else 'fi';assert len({json.dumps(q['key'],sort_keys=True) for q in orig})==1 and len({q['base_source_hash'] for q in orig})==1
  for q in orig:
   assert q['language']==q['book']['language']==lang and q['stage']=='pilot' and not q['control'];k=q['key'];assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read']) and all(sorted(u)==list(range(83)) for u in k['actions']);assert all(all(k['actions'][a][p]!=k['read'][a] for p in k['read']) for a in range(len(k['read'])))
   assert q['histograms']==q['base_histograms']==[[collections.Counter(p)[a] for a in range(len(k['read']))] for p in q['pt']]
   for p,s in zip(q['pt'],q['S']):assert codec(k,p)==s and codec(k,s,True)==p;chars+=len(p)
   if q['gap']:
    for a,b in itertools.combinations(q['pt'],2):
     d=lcp(a,b);assert all(a[d+i]!=b[d+i] for i in range(1,q['gap']+1))
   n=by[t,q['id']+'_NULL'];assert n['parent_id']==q['id'] and n['control'] and n['language']==lang and n['book']==q['book'] and n['source_hash']==q['source_hash'] and n['key_hash']==q['key_hash'];perm=n['null_receipt']['P'];assert sorted(perm)==list(range(83))
   for i,(a,b) in enumerate(zip(q['S'],n['S'])):assert collections.Counter(a)==collections.Counter(b) and a[:OPEN[i]+1]==b[:OPEN[i]+1]
   for h in q['H']:
    for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert n['S'][i][start:start+h['length']]==[perm[x] for x in q['S'][i][start:start+h['length']]]
  for q in (by[t,a+s] for a in AR for s in ('','_NULL')):
   S=q['S'];assert tuple(map(len,S))==LENGTHS and tuple(lcp(a,b) for a,b in itertools.combinations(S,2))==PREFIX and all(all(x!=y for x,y in zip(s,s[1:])) for s in S)
   for h in q['H']:passage(S,h)
 return {'originals':len(trials)*4,'nulls':len(trials)*4,'physical_characters':chars}
def measure(q):
 h,o=direct(q['S']);assert (h,o)==masks(q['S']);z=geometry(q['S'],q['H'],True);s=sum(h[:32]);return dict(trial=q['trial'],id=q['id'],language=q['language'],lag_counts=h,opportunities=o,S2=s,E8=sum(h[:8])/s if s else None,**z)
def selected():
 qs=[json.loads(x) for x in (SRC/'generated/pilot/packets.jsonl').open()];return [q for q in qs if q['trial'] in TR and q['id'] in [a+s for a in AR for s in ('','_NULL')]]
def write_rows(path,rows):Path(path).write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
def read_rows(path):return [json.loads(x) for x in Path(path).open()]
def verdict(n,mis):return 'INCOMPLETE' if n!=64 else 'DISCREPANCY' if mis else 'MATCH'
def compare(rows,prod):
 by={(x['trial'],x['id']):x for x in prod}; out=[]
 for r in rows:
  p=by[r['trial'],r['id']]
  for x,y in [('lag_counts','lag_counts'),('opportunities','opportunities'),('S2','S2'),('E8','E8'),('max_support','triangle_agreements'),('conflicts','triangle_failures')]:
   if r[x]!=p[y]:out.append(dict(trial=r['trial'],id=r['id'],field=x,own=r[x],producer=p[y],witness=r['witness']))
 return out
def fixture(n=26,repeat=False):
 S=[list(range(n)) if not repeat else [i%5 for i in range(n)] for _ in range(3)];H=[]
 for i,j in ((0,1),(1,2),(0,2)):
  H.append(dict(i=i,j=j,start=0,end=n,other_start=0,other_end=n,offset=0,arrows=[[x,x] for x in sorted(set(S[i]))]))
 return S,H
def identity(qs,trials):
 expected={(t,a+s) for t in trials for a in AR for s in ("","_NULL")};by={(q["trial"],q["id"]):q for q in qs};assert len(by)==len(qs)==len(expected) and set(by)==expected
 for t in trials:
  lang="en" if t in (398100006,398100007,398100008,398100015) else "fi"
  for a in AR:
   p,n=by[t,a],by[t,a+"_NULL"];assert p["language"]==n["language"]==lang and n["parent_id"]==a
 return True
def summaries(rows):
 out={};by={(r['trial'],r['id']):r for r in rows}
 for a in [x+s for x in AR for s in ('','_NULL')]:
  for lang in ('all','en','fi'):
   rs=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];h=[sum(r['lag_counts'][i] for r in rs) for i in range(64)];o=[sum(r['opportunities'][i] for r in rs) for i in range(64)];bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];valid=[r['E8'] for r in rs if r['E8'] is not None]
   out[a+':'+lang]=dict(n=len(rs),median_S2=statistics.median(r['S2'] for r in rs),median_E8=statistics.median(valid) if valid else None,pooled_E8=sum(h[:8])/sum(h[:32]) if sum(h[:32]) else None,median_support=statistics.median(r['max_support'] for r in rs),categories=dict(collections.Counter(r['category'] for r in rs)),conflicts=sum(r['conflicts'] for r in rs),windows=[dict(hits=sum(h[x:y]),opportunities=sum(o[x:y])) for x,y in bins],paired_changes=[dict(trial=r['trial'],S2=r['S2']-by[r['trial'],'NAT']['S2'],E8=(r['E8']-by[r['trial'],'NAT']['E8']) if r['E8'] is not None and by[r['trial'],'NAT']['E8'] is not None else None,support=r['max_support']-by[r['trial'],'NAT']['max_support']) for r in rs] if not a.endswith('_NULL') else [])
 return out
def prose(comp,summary):
 lines=['# Independent saved pilot recount','',f"Verdict: {comp['verdict']}; {comp['field_mismatches']} field mismatches.",'','|Arm|n|Median S2|Median E8|Pooled E8|Median support|Categories|Lag windows hits/opportunities|','|---|---:|---:|---:|---:|---:|---|---|']
 for a in [x+s for x in AR for s in ('','_NULL')]:
  x=summary[a+':all'];lines.append(f"|{a}|{x['n']}|{x['median_S2']}|{x['median_E8']}|{x['pooled_E8']}|{x['median_support']}|{x['categories']}|"+', '.join(str(w['hits'])+'/'+str(w['opportunities']) for w in x['windows'])+'|')
 return '\n'.join(lines)+'\n'
def controls():
 import copy
 words=[list(x) for n in range(6) for x in itertools.product(range(2),repeat=n)];count=0
 for a in words:
  for b in words:assert direct([a,b])==masks([a,b]);count+=1
 for n in (24,25,26):
  S,H=fixture(n);z=geometry(S,H,True);assert z['max_support']==n and z['sixth']==(n>=25)
 S,H=fixture(50,True);assert geometry(S,H,True)['category']=='repeated_label_long_overlap';assert geometry(S,H[:2],True)['category']=='no_triangles'
 S,H=fixture(); bad=copy.deepcopy(H[-1]);bad['arrows'][0][1],bad['arrows'][1][1]=bad['arrows'][1][1],bad['arrows'][0][1];z=geometry(S,H+[bad],True);assert z['max_support']==26 and z['conflicts']==1 and not z['sixth']
 assert geometry(S,H+[H[0]],True)['triangles']==2
 # Nonzero signed offsets with reversed orientation in the oracle, plus touching endpoints.
 S=[list(range(40)),[90,91]+list(range(40)),[80,81,82,83,84]+list(range(40))];H=[]
 for i,j,d in ((0,1,2),(1,2,3),(0,2,5)):
  start=(2 if i==1 else 0);end=start+26;H.append(dict(i=i,j=j,start=start,end=end,other_start=start+d,other_end=end+d,offset=d,arrows=[[x,x] for x in range(26)]))
 z=geometry(S,H,True);assert z['max_support']==26 and z['witness']['offsets']==[2,3,5];H[2]['start']=26;H[2]['end']=30;H[2]['other_start']=31;H[2]['other_end']=35;assert geometry(S,H,True)['triangles']==0
 # Relabeling and lag-8-to-9 sensitivity, including undefined E8.
 a=[0,1]+list(range(10,20));b=[0,2]+list(range(30,40));b[1+8]=a[1+8];x=direct([a,b])[0];b[9]=39;b[10]=a[10];y=direct([a,b])[0];assert x[7]==1 and y[8]==1 and sum(x[:8])==1 and sum(y[:8])==0
 assert direct([[0],[1]])==([0]*64,[0]*64)
 s,h=fixture(25);r=geometry(s,h,True);perm=lambda x:1000-x;s2=[[perm(x) for x in v] for v in s];h2=copy.deepcopy(h)
 for v in h2:v['arrows']=[[perm(a),perm(b)] for a,b in v['arrows']]
 assert geometry(s2,h2,True)['max_support']==r['max_support']
 # Actual serialized exporter/comparator and prose routes, including rehashed semantic changes.
 rr=dict(trial=413000000,id='NAT',lag_counts=[0]*64,opportunities=[0]*64,S2=0,E8=None,max_support=25,conflicts=0,witness=None)
 prod=dict(rr,triangle_agreements=25,triangle_failures=0);d=G/'controls';d.mkdir(parents=True,exist_ok=True);write_rows(d/'own.jsonl',[rr]);loaded=read_rows(d/'own.jsonl');assert not compare(loaded,[prod]);assert verdict(64,[])=='MATCH' and verdict(64,[1])=='DISCREPANCY' and verdict(0,[])=='INCOMPLETE'
 for field in ('lag_counts','opportunities','S2','E8','max_support','conflicts'):
  broken=copy.deepcopy(prod);key={'max_support':'triangle_agreements','conflicts':'triangle_failures'}.get(field,field);broken[key]=[1]*64 if isinstance(broken[key],list) else 999;write_rows(d/'fault.jsonl',[broken]);digest(d/'fault.jsonl');assert compare(loaded,read_rows(d/'fault.jsonl'))
 # H endpoint, arrow and count semantic checks on a valid long nonidentity bijection.
 s=[list(range(26))+[0,1,2],list(range(26,52))+[26,27,28]];h=dict(i=0,j=1,start=0,end=29,other_start=0,other_end=29,offset=0,length=29,strength=3,distinct=26,literal_equalities=0,arrows=[[i,i+26] for i in range(26)]);passage(s,h)
 for field in ('end','arrows','strength'):
  q=copy.deepcopy(h)
  if field=='arrows':q[field][0][1]=99
  else:q[field]+=1
  try:passage(s,q)
  except (AssertionError,IndexError):pass
  else:raise AssertionError(field)
 fake=[dict(trial=398100006,id=a+suffix,language='en',parent_id=a if suffix else None) for a in AR for suffix in ('','_NULL')];assert identity(fake,[398100006])
 for kind in ('parent','language','missing','duplicate'):
  f=copy.deepcopy(fake)
  if kind=='parent':f[1]['parent_id']='wrong'
  elif kind=='language':f[1]['language']='fi'
  elif kind=='missing':f.pop()
  else:f.append(f[0])
  write_rows(d/'identities.jsonl',f);digest(d/'identities.jsonl')
  try:identity(read_rows(d/'identities.jsonl'),[398100006])
  except AssertionError:pass
  else:raise AssertionError(kind)
 empty=d/'empty';empty.mkdir(exist_ok=True);write_rows(empty/'own.jsonl',loaded);assert digest(empty/'own.jsonl')==digest(d/'own.jsonl')
 for v in ('MATCH','DISCREPANCY','INCOMPLETE'):
  sample={a+':all':dict(n=1,median_S2=0,median_E8=None,pooled_E8=None,median_support=25,categories={},windows=[dict(hits=0,opportunities=0)]*5) for a in [x+s for x in AR for s in ('','_NULL')]};assert v in prose(dict(verdict=v,field_mismatches=0),sample)
 return dict(exhaustive_short_pairs=count,support=[24,25,26],global_veto='PASS pre-pilot abstract map',offsets=[2,3,5],endpoint_touch='PASS',duplicate='PASS',relabel='PASS',lag8_to_9='PASS',undefined='PASS',serialized_comparator_faults=6,prose_routes=['MATCH','DISCREPANCY','INCOMPLETE'])
def auth():
 files=['GENERATED_MANIFEST.json','PILOT_CLOSED_SEAL.json','PILOT_PROTOCOL.json','generated/pilot/packets.jsonl','generated/pilot/scores.jsonl'];pins={x:digest(SRC/x) for x in files};seal=load(SRC/files[1]);manifest=load(SRC/files[0]);
 for name in files[-2:]:
  target=str(SRC/name);s=next(x for x in seal['pins'] if x['path']==target);m=next(x for x in manifest['files'] if x['path']==target);assert all(pins[name][k]==s[k]==m[k] for k in ('bytes','sha256'))
 p=load(SRC/files[2]);assert p['trials']==TR and set(AR)<=set(p['arms']);return pins
def main():
 mode=sys.argv[1];clock('before '+mode)
 if mode=='pre':
  pins=auth();save(P/'INPUT_PINS.json',pins);save(P/'CONTROLS.json',controls());save(P/'FREEZE.json',dict(code=digest(__file__),trials=TR,arms=AR,selection='original and own null; lower-case en/fi',producer_scores='unopened until own output seal',scope='stored H; other five floors shared',namespace=413000000));clock('pre-pilot frozen');return
 assert digest(__file__)==load(P/'FREEZE.json')['code'] and auth()==load(P/'INPUT_PINS.json')
 if mode=='pilot':
  qs=[q for q in selected() if q['trial'] in (398100006,398100000)];t=time.monotonic();v=validate(qs,[398100006,398100000]);rows=[measure(q) for q in qs];write_rows(G/'pilot.jsonl',rows);elapsed=time.monotonic()-t;remaining=(10800-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds());assert 2*elapsed*4+1200<remaining;save(P/'PILOT.json',dict(status='PASS',validation=v,seconds=elapsed,forecast_twice_full_seconds=2*elapsed*4,reserve=1200,remaining=remaining));clock('pilot checkpoint');return
 if mode=='full':
  assert load(P/'PILOT.json')['status']=='PASS';qs=selected();v=validate(qs,TR);rows=[measure(q) for q in qs];write_rows(G/'own.jsonl',rows);save(G/'tables.json',summaries(rows));save(P/'OWN_SEAL.json',dict(rows=len(rows),sha256=digest(G/'own.jsonl')['sha256'],validation=v,code=digest(__file__)));clock('own outputs sealed');return
 if mode=='compare':
  rows=read_rows(G/'own.jsonl');assert digest(G/'own.jsonl')['sha256']==load(P/'OWN_SEAL.json')['sha256'];prod=read_rows(SRC/'generated/pilot/scores.jsonl');mis=compare(rows,prod);save(P/'COMPARISON.json',dict(verdict=verdict(len(rows),mis),field_mismatches=len(mis),mismatches=mis));(G/'report.md').write_text(prose(load(P/'COMPARISON.json'),load(G/'tables.json')));clock('comparison checkpoint');return
 if mode=='rebuild':
  out=G/'rebuild';out.mkdir(exist_ok=False);qs=selected();v=validate(qs,TR);rows=[measure(q) for q in qs];write_rows(out/'own.jsonl',rows);mis=compare(rows,read_rows(SRC/'generated/pilot/scores.jsonl'));save(out/'comparison.json',dict(verdict=verdict(len(rows),mis),field_mismatches=len(mis),mismatches=mis));save(out/'tables.json',summaries(rows));(out/'report.md').write_text(prose(load(out/'comparison.json'),load(out/'tables.json')));assert digest(out/'tables.json')==digest(G/'tables.json') and digest(out/'report.md')==digest(G/'report.md');assert digest(out/'own.jsonl')==digest(G/'own.jsonl') and load(out/'comparison.json')==load(P/'COMPARISON.json') and v==load(P/'OWN_SEAL.json')['validation'];save(P/'REBUILD.json',dict(status='PASS',files=['own.jsonl','comparison.json','tables.json','report.md'],counts={'records':len(rows),'comparison_fields':len(rows)*6},hashes={x:digest(out/x) for x in ('own.jsonl','comparison.json','tables.json','report.md')},validation=v));clock('rebuild checkpoint');return
 raise ValueError(mode)
if __name__=='__main__':main()
