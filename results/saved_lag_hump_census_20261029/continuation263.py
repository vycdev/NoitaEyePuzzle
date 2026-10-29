import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json,hashlib,datetime,time,collections,pathlib
import numpy as np
from scipy.special import betaincinv
from scipy.stats import beta
import census263 as C
import audit263 as A
P=C.P;G=C.G/'continuation';G.mkdir(exist_ok=True)
def clock(s,**kw):C.clock('continuation: '+s,**kw)
def encoded(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def writeclosed(path,rows):
 body=b''.join(encoded(x) for x in rows);footer={'_footer':{'count':len(rows),'sha256':hashlib.sha256(body).hexdigest()}};path.write_bytes(body+encoded(footer));return C.sha(path)
def readclosed(path,expected):
 lines=path.read_bytes().splitlines(keepends=True);assert lines;footer=json.loads(lines[-1]);assert set(footer)=={'_footer'};body=b''.join(lines[:-1]);f=footer['_footer'];assert f['sha256']==hashlib.sha256(body).hexdigest() and f['count']==len(lines)-1
 rows=[json.loads(x) for x in lines[:-1]];C.checkrows(rows,expected);return rows
def saved_compare(current,historical):
 # Require identical keys, exact lag vectors and binned values.
 return A.compare(current,historical)
def table2(rows):
 out=[]
 for cohort in sorted({r['cohort'] for r in rows}):
  for lang in ('all','en','fi'):
   g=[x for x in rows if x['cohort']==cohort and (lang=='all' or x['language']==lang)];n=sum(x['hump'] is not None for x in g);h=sum(x['hump'] is True for x in g);lo=float(betaincinv(h,n-h+1,.025)) if h else 0.;hi=float(betaincinv(h+1,n-h,.975)) if h<n else 1.
   out.append(dict(cohort=cohort,language=lang,n=len(g),valid=n,missing=len(g)-n,humped=h,interval95=[lo,hi] if n else [None,None]))
 return out
def tablecheck(rows):
 a=C.tables(rows);b=table2(rows);assert a==b;return a
def prep():
 # Exercise the real row writer, embedded-footer reader, table exporter and historical comparator.
 fixtures=C.fixtures();c,o=C.direct([[0]*67,[0,1]+[1]*65]);cb,ob=C.bins(c),C.bins(o);rates,h=C.decision(cb,ob)
 row=dict(uid='263000000-fixture',cohort='fixture',language='en',trial=263000000,book={},key_hash=None,source_hash=None,baseline_source_hash=None,source_trial=None,key_trial=None,lag_counts=c,lag_opportunities=o,counts=cb,opportunities=ob,rates=rates,hump=h);expected=[row['uid']];file=G/'rehearsal_closed.jsonl';seal=writeclosed(file,[row]);rr=readclosed(file,expected);assert C.sha(file)==seal;tablecheck(rr)
 historical={row['uid']:dict(lag_counts=c,opportunities=o,counts=cb,bin_opportunities=ob)};assert not saved_compare({row['uid']:row},historical)
 corrupted=json.loads(json.dumps(historical));corrupted[row['uid']]['lag_counts'][0]+=1;assert saved_compare({row['uid']:row},corrupted)==expected
 detected=[]
 for kind in ('counts','predicate','missing','duplicate'):
  r=json.loads(json.dumps(row));rows=[r]
  if kind=='counts':r['counts'][0]+=1
  if kind=='predicate':r['hump']=not r['hump']
  if kind=='missing':rows=[]
  if kind=='duplicate':rows=[r,r]
  seal=writeclosed(file,rows);assert C.sha(file)==seal
  try:readclosed(file,expected)
  except AssertionError:detected.append(kind)
  else:raise AssertionError(kind)
 assert len(detected)==4
 for wrong in ({},{'x':next(iter(historical.values()))}):
  try:saved_compare({row['uid']:row},wrong)
  except AssertionError:pass
  else:raise AssertionError('comparator identity')
 # Actual full opportunity schedule, built as independent equality-string pairs.
 witness={}
 for name,target in [('hump',[3,12,23,46,5]),('flat',[4,4,8,16,32]),('monotone',[20,16,24,32,32])]:
  pairs=[[[0]*67,[0,1]+[1]*65] for _ in range(36)]
  for (lo,hi),want in zip(C.B,target):
   for i,k in [(i,k) for i in range(36) for k in range(lo+1,hi+1)][:want]:pairs[i][1][k+1]=0
  counts=[0]*64;opps=[0]*64
  for a,b in pairs:
   x,y=C.direct([a,b]);assert (x,y)==C.stream([a,b]);counts=[v+w for v,w in zip(counts,x)];opps=[v+w for v,w in zip(opps,y)]
  assert C.bins(counts)==target and C.bins(opps)==[144,144,288,576,1152];witness[name]=dict(pairs=pairs,counts=target,opportunities=C.bins(opps),hump=C.decision(target,C.bins(opps))[1])
 assert witness['hump']['hump'] and not witness['flat']['hump'] and not witness['monotone']['hump'];C.dump(G/'witnesses.json',witness)
 cap=C.capability();assert all(x['pass_'] for x in cap.values());rng=np.random.default_rng(263000001);O=np.array([144,144,288,576,1152]);null={}
 for n in (128,256):
  def draw():
   z=rng.binomial(O,.04,size=(2048,n,5));e=z[:,:,0];m=z[:,:,1:4].sum(axis=2);t=z[:,:,4];return ((e*1008<m*144)&(t*144<e*1152)&(t*1008<m*1152)).mean(axis=1)
  a=draw();b=draw();null[str(n)]=dict(mean_difference=float((a-b).mean()),fraction_ge_half=float(((a-b)>=.5).mean()),self_difference=0.)
 return dict(fixtures=fixtures,footer_semantic_corruptions_detected=detected,comparator_rehearsed=True,witnesses=C.sha(G/'witnesses.json'),capability=cap,flat_null=null)
def main():
 clock('before complete preparation');pre=prep();C.dump(P/'CONTINUATION_PREPARATION.json',pre);clock('preparation checkpoint')
 # Freeze the original selection and predicate, the full implementation closure, pilot selection and budget.
 deps=[P/'PROTOCOL.md',P/'SELECTION_PINS.json',P/'census263.py',P/'audit263.py',P/'continuation263.py',P/'CONTINUATION_PREPARATION.json']
 closure={p.name:C.sha(p) for p in deps};C.dump(P/'CONTINUATION_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),dependencies=closure,selection='172 original 3200 and 234 completed V2 TB3 256 only',pilot='first sorted trial per language per original cohort plus first eight sorted V2 TB3',budget='three hours from 2026-10-29T19:12:49Z, one worker; pilot projected time x4 plus 600s must fit remaining time',historical_exposure='All prior census results and other historical notes exposed; no blindness claim.',physical_closure='supplied deck, read, actions, TS4 fast; no key reconstruction'))
 clock('before complete pilot');t=time.monotonic();source=C.load();chosen=[]
 for k in sorted({x[1] for x in source}):
  rr=[x for x in source if x[1]==k]
  if k.startswith('234|'):chosen+=rr[:8]
  else:
   for lang in ('en','fi'):chosen.append(next(x for x in rr if x[2]['language']==lang))
 pilot=[C.score(*x) for x in chosen];pilot_ids=[x[0] for x in chosen];seal=writeclosed(G/'pilot.jsonl',pilot);assert C.sha(G/'pilot.jsonl')==seal and readclosed(G/'pilot.jsonl',pilot_ids)==pilot;tablecheck(pilot)
 assert all(C.score(*x,fn=C.stream)==r for x,r in zip(chosen,pilot));chars=sum(A.physical(x[2]) for x in chosen);secs=time.monotonic()-t;projection=secs*3456/46*4+600;remaining=10800-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-29T19:12:49+00:00')).total_seconds();assert projection<remaining
 C.dump(P/'CONTINUATION_PILOT.json',dict(n=len(pilot),characters_roundtripped=chars,seconds=secs,projected_seconds=projection,remaining_seconds=remaining,seal=seal,independent_counter=True,writer_footer_table_and_physical=True));clock('pilot checkpoint')
 for p in deps:assert C.sha(p)==closure[p.name]
 clock('before full census');rows=[C.score(*x) for x in source];ids=[x[0] for x in source];seal=writeclosed(G/'census.jsonl',rows);assert readclosed(G/'census.jsonl',ids)==rows;tab=tablecheck(rows);C.dump(P/'CONTINUATION_TABLES.json',tab)
 C.dump(P/'CONTINUATION_CLOSED_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=seal,tables=C.sha(P/'CONTINUATION_TABLES.json'),count=len(rows)));clock('full census sealed checkpoint')
 # Recount ciphertext independently and reconstruct every table in an owned clean directory.
 clock('before independent validation');clean=G/'clean';clean.mkdir(exist_ok=True);second=[C.score(*x,fn=C.stream) for x in source];assert second==rows;cleanseal=writeclosed(clean/'census.jsonl',second);assert readclosed(clean/'census.jsonl',ids)==second and cleanseal==seal;clean_table=table2(second);assert clean_table==tab;C.dump(clean/'tables.json',clean_table);assert C.sha(clean/'tables.json')==C.sha(P/'CONTINUATION_TABLES.json')
 # Authenticate and then compare the historical targets only after seal.
 p1=C.ROOT/'generated/RESCORED.jsonl';p2=C.V/'generated/main_v2_scores.jsonl';manifest=json.loads((C.ROOT/'GENERATED_MANIFEST.json').read_text());m=next(x for x in manifest['files'] if x['path'].endswith('/generated/RESCORED.jsonl'));assert C.sha(p1)==dict(bytes=m['bytes'],sha256=m['sha256']);v2=json.loads((C.V/'CLOSED_OUTPUT_SEAL_V2.json').read_text());m=next(x for x in v2['files'] if x['path'].endswith('main_v2_scores.jsonl'));assert C.sha(p2)==dict(bytes=m['bytes'],sha256=m['sha256'])
 old1={r['uid']:r for r in map(json.loads,p1.open())};old2={}
 for r in map(json.loads,p2.open()):
  if r['id']=='TB3':
   k='234|main_v2|TB3|none|'+str(r['trial']);assert k not in old2;old2[k]=r
 now={x['uid']:x for x in rows};a={k:v for k,v in now.items() if not k.startswith('234|')};b={k:v for k,v in now.items() if k.startswith('234|')};diff=saved_compare(a,old1)+saved_compare(b,old2);assert not diff
 C.dump(P/'CONTINUATION_VALIDATION.json',dict(recounted=len(second),recount_differences=0,historical_compared=[len(old1),len(old2)],historical_differences=diff,clean_rows=cleanseal,clean_tables=C.sha(clean/'tables.json'),tables_independently_rebuilt=len(clean_table),physical_pilot_packets=len(chosen),physical_characters=chars,dependency_hashes=closure));clock('validation checkpoint')
if __name__=='__main__':main()
