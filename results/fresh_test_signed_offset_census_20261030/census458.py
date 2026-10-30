#!/usr/bin/env python3
"""Step 458: saved synthetic passages, two independent signed-offset reducers."""
import collections, copy, hashlib, itertools, json, os, sys, time
from pathlib import Path
R=Path(__file__).resolve().parent
G=R/'generated'
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/generated')
FAMS=('K0','LF4','LF3','TB3','FA16','SR12','TB3-S90')
JHASH='fc0fee592077c373bfea0e58231420e701fc32782f8a347aee8b83394a913212'
PHASH='44775ce0546b9cd5da8ebfaa0fa361e378d1412e444bbc3fdb9a1db4c9ed3e25'
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def clock(stage):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def jobs():
 p=SRC/'test_jobs.json'; assert digest(p)==JHASH
 j=json.loads(p.read_text()); keys=[(x['id'],x['trial']) for x in j]; assert len(keys)==len(set(keys))==512
 c=collections.Counter(a for a,b in keys); assert c=={**{f:64 for f in FAMS},'K0-independent':64}
 ts={b for a,b in keys if a=='K0'}; assert all({b for a,b in keys if a==f}==ts for f in FAMS)
 return {(a,b) for a,b in keys if a in FAMS}
def valid(S,h,prod=True):
 i,j,s,e,t,u=(h[k] for k in ('i','j','start','end','other_start','other_end'))
 assert all(type(x)==int for x in (i,j,s,e,t,u)); assert 0<=i<j<len(S) and 0<=s<e<=len(S[i]) and 0<=t<u<=len(S[j]) and e-s==u-t
 pairs=list(zip(S[i][s:e],S[j][t:u])); a={};b={}
 for x,y in pairs:
  assert x not in a or a[x]==y
  assert y not in b or b[y]==x
  a[x]=y;b[y]=x
 if 'offset' in h: assert h['offset']==t-s
 if 'length' in h: assert h['length']==e-s
 if 'arrows' in h: assert sorted(map(list,a.items()))==sorted(h['arrows'])
 if 'distinct' in h: assert h['distinct']==len(a)
 if 'literal_equalities' in h: assert h['literal_equalities']==sum(x==y for x,y in pairs)
 if 'strength' in h: assert h['strength']==len(pairs)-len(a)
 if prod:
  assert len(pairs)>=24 and 4*sum(x==y for x,y in pairs)<=len(pairs) and len(pairs)-len(a)>=3
 return (i,j,s,e,t,u)
def reduce_direct(S,H,prod=True):
 d={(i,j):set() for i,j in itertools.combinations(range(len(S)),2)}
 for h in H:
  i,j,s,e,t,u=valid(S,h,prod);d[(i,j)].add(t-s)
 return {f'{i},{j}':sorted(v) for (i,j),v in sorted(d.items())}
def reduce_inverse(S,H,prod=True):
 edges=[]
 for h in H:
  i,j,s,e,t,u=valid(S,h,prod)
  edges.append((j,i,t,s)); edges.append((i,j,s,t))
 d={f'{i},{j}':set() for i,j in itertools.combinations(range(len(S)),2)}
 for a,b,x,y in edges:
  if a>b: a,b,x,y=b,a,y,x
  key=f'{a},{b}';d.setdefault(key,set()).add(y-x)
 return {k:sorted(v) for k,v in sorted(d.items())}
def result(row,prod=True):
 a=reduce_direct(row['S'],row['H'],prod);b=reduce_inverse(row['S'],row['H'],prod);assert a==b
 n=max(map(len,a.values()),default=0); return {'id':row['id'],'trial':row['trial'],'language':row['language'],'pairs':a,'max':n,'witnesses':[k for k,v in a.items() if len(v)==n],'floors':{str(f):n>=f for f in (3,4,5)}}
def table(rows):
 out={}
 for fam in FAMS:
  for lang in ('en','fi','pooled'):
   r=[x for x in rows if x['id']==fam and (lang=='pooled' or x['language']==lang)]
   hist=collections.Counter(x['max'] for x in r)
   out[fam+'/'+lang]={'n':len(r),'hist':{str(k):v for k,v in sorted(hist.items())},'floors':{str(f):sum(x['floors'][str(f)] for x in r) for f in (3,4,5)},'lost_3_to_4':sorted(x['trial'] for x in r if x['max']==3),'lost_4_to_5':sorted(x['trial'] for x in r if x['max']==4)}
 return out
def checkrows(rows, expected):
 keys=[(x['id'],x['trial']) for x in rows]; assert len(keys)==len(set(keys)) and set(keys)==expected
 for x in rows:
  assert x['language'] in ('en','fi'); assert x==result(x)
def project(expected):
 p=SRC/'test_packets.jsonl'; assert digest(p)==PHASH
 rows=[];seen=set()
 with p.open() as f:
  for line in f:
   x=json.loads(line); k=(x['id'],x['trial'])
   if k not in expected:continue
   assert k not in seen;seen.add(k)
   rows.append({k:x[k] for k in ('id','trial','language','S','H')})
 assert seen==expected
 return sorted(rows,key=lambda x:(x['id'],x['trial']))
def write_jsonl(p,rows):
 with p.open('w') as f:
  for x in rows:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def read_jsonl(p):return [json.loads(x) for x in p.read_text().splitlines()]
def controls():
 # Exhaust all binary sequence pairs up to length four; every interval is checked against a brute equality-pattern definition.
 cases=0
 for n in range(1,5):
  for m in range(1,5):
   for a in itertools.product(range(2),repeat=n):
    for b in itertools.product(range(2),repeat=m):
     for L in range(1,min(n,m)+1):
      for s in range(n-L+1):
       for t in range(m-L+1):
        h=dict(i=0,j=1,start=s,end=s+L,other_start=t,other_end=t+L)
        truth=all((a[s+x]==a[s+y])==(b[t+x]==b[t+y]) for x in range(L) for y in range(L))
        try: valid([a,b],h,False);got=True
        except AssertionError:got=False
        assert got==truth;cases+=1
 # Independent physical 3/4/5 sets, including negative, zero, positive, repeated offsets and a second pair.
 S=[list(range(20)),list(range(20,40)),list(range(40,60))]
 def passage(i,j,s,t):return dict(i=i,j=j,start=s,end=s+1,other_start=t,other_end=t+1)
 H=[passage(0,1,5,t) for t in (3,4,5,6,7)]+[passage(0,1,5,3),passage(0,2,4,4)]
 for n in (3,4,5):
  row={'id':'fixture','trial':458000000+n,'language':'en','S':S,'H':H[:n]+H[5:]};z=result(row,False);assert z['max']==n and z['floors']['5']==(n==5)
 assert result({'id':'fixture','trial':458000010,'language':'fi','S':S,'H':[]},False)['max']==0
 assert reduce_direct(S,H,False)==reduce_inverse(S,H,False)
 for key,value in [('other_start',20),('offset',99),('j',2)]:
  h=copy.deepcopy(H[0]);h[key]=value
  if key=='j':h['arrows']=[[999,999]]
  try:valid(S,h,False);raise RuntimeError('corruption accepted')
  except (AssertionError,IndexError):pass
 return {'exhaustive_intervals':cases,'physical_3_4_5':True,'signed_duplicate_pairs_inverse_empty':True,'invalid_coordinates_sign_identity_rejected':True}
def render(t):
 lines=['| Family / language | n | cardinality histogram | ≥3 | ≥4 | ≥5 |','|---|---:|---|---:|---:|---:|']
 for k,v in t.items():
  n=v['n']; p=lambda x: f'{x}/{n} ({100*x/n:.1f}%)' if n else 'undefined (0)'
  lines.append(f"| {k} | {n} | {json.dumps(v['hist'],sort_keys=True)} | {p(v['floors']['3'])} | {p(v['floors']['4'])} | {p(v['floors']['5'])} |")
 return '\n'.join(lines)+'\n'
def main():
 stage=sys.argv[1]; clock(stage+'_start'); expected=jobs();G.mkdir(exist_ok=True)
 if stage=='controls':
  c=controls();dump(R/'CONTROLS.json',c)
  # serialized empty rebuild including corruption of count, family, missing/duplicate, and report.
  rr=[]
  for f in FAMS:
   S=[list(range(12)),list(range(12,24))];H=[dict(i=0,j=1,start=5,end=6,other_start=t,other_end=t+1) for t in range(3,8)]
   rr.append({'id':f,'trial':458000000+len(rr),'language':'en','S':S,'H':H})
  write_jsonl(G/'fixture.jsonl',rr);rr=read_jsonl(G/'fixture.jsonl');res=[result(x,False) for x in rr];t=table(res); report=render(t);dump(G/'fixture_table.json',t);(G/'fixture_report.md').write_text(report)
  assert json.loads((G/'fixture_table.json').read_text())==table([result(x,False) for x in read_jsonl(G/'fixture.jsonl')]);assert (G/'fixture_report.md').read_text()==render(t)
  for mutation in ('count','family','missing','duplicate','report'):
   z=copy.deepcopy(res); r=report
   if mutation=='count':z[0]['max']+=1
   if mutation=='family':z[0]['id']='wrong'
   if mutation=='missing':z.pop()
   if mutation=='duplicate':z.append(z[0])
   if mutation=='report':r+='wrong'
   try:
    assert z==[result(x,False) for x in read_jsonl(G/'fixture.jsonl')] and r==render(table(z))
    raise RuntimeError('semantic corruption accepted')
   except AssertionError: pass
  print(c)
 elif stage=='pilot':
  start=time.monotonic();rows=project(expected); chosen=[]
  for f in FAMS:
   for lang in ('en','fi'):
    x=next(x for x in rows if x['id']==f and x['language']==lang);chosen.append(x)
  write_jsonl(G/'pilot_projection.jsonl',chosen);z=[result(x) for x in read_jsonl(G/'pilot_projection.jsonl')];a=table(z);dump(G/'pilot_table.json',a);assert render(a)==render(table([result(x) for x in read_jsonl(G/'pilot_projection.jsonl')]))
  elapsed=time.monotonic()-start; forecast=2*elapsed*448/14+1200;dump(R/'PILOT.json',{'groups':14,'elapsed_s':elapsed,'double_forecast_plus_reserve_s':forecast,'cap_s':10800,'pass':forecast<10800});assert forecast<10800
  print('pilot',elapsed,forecast)
 elif stage=='main':
  rows=project(expected);write_jsonl(G/'projection.jsonl',rows);results=[result(x) for x in read_jsonl(G/'projection.jsonl')];assert len(results)==448
  for fam in FAMS:
   assert collections.Counter(x['language'] for x in results if x['id']==fam)=={'en':32,'fi':32}
  write_jsonl(G/'sealed_results.jsonl',results);dump(R/'SEAL.json',{'results_sha256':digest(G/'sealed_results.jsonl'),'projection_sha256':digest(G/'projection.jsonl'),'groups':len(results),'jobs_sha256':JHASH,'carrier_sha256':PHASH,'code_sha256':digest(Path(__file__))});print('sealed',len(results))
 elif stage=='rebuild':
  seal=json.loads((R/'SEAL.json').read_text());assert digest(G/'sealed_results.jsonl')==seal['results_sha256']; rows=project(expected);results=[result(x) for x in rows];assert results==read_jsonl(G/'sealed_results.jsonl'); t=table(results);dump(R/'TABLES.json',t);(R/'TABLES.md').write_text(render(t));print(render(t))
 clock(stage+'_checkpoint')
if __name__=='__main__':main()
