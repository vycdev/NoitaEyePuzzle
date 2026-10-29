#!/usr/bin/env python3
"""Informed step 280: frozen fork-history measurement and pipeline."""
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import collections,datetime,hashlib,itertools,json,math,sys,time,functools
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy.special import betaincinv
from scipy.optimize import brentq
from scipy.stats import beta,binom
import instrument280 as I
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029')
V=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029')
H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/saved_lag_hump_census_20261029')
B=I.B; K=I.K; TH=(0,1,2,4,8,16,32); START=1793303663 # replaced below by ISO timestamp
START=datetime.datetime.fromisoformat('2026-10-29T19:54:23+00:00').timestamp();CAP=10800;RESERVE=1200
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def remaining():return START+CAP-time.time()
def clock(stage,**kw):
 assert remaining()>0,'awake cap exhausted'
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now(),remaining_seconds=remaining(),**kw),sort_keys=True)+'\n')
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def enc(o):return (json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def filehash(p):
 h=hashlib.sha256();size=0
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return dict(bytes=size,sha256=h.hexdigest())
def assert_pin(path, entry):assert filehash(path)=={'bytes':entry['bytes'],'sha256':entry['sha256']},str(path)
def load_selection():
 pins=json.load(open('results/saved_lag_hump_census_20261029/SELECTION_PINS.json'))
 for x in pins:assert_pin(x['path'],x)
 inv=json.load(open(ROOT/'COHORT_INVENTORY.json')); identities={x['uid']:x for x in json.load(open(G/'IDENTITIES.json'))};assert len(identities)==3456
 index={}; paths={}
 for e in inv:
  if e['source']=='marathon13':path=next(x['path'] for x in pins if 'marathon13_20261029/generated/'+e['stage']+'_packets' in x['path'])
  else:path=next(x['path'] for x in pins if x['role'] in ('original saved input','166 exact original saved input') and Path(x['path']).parts[-3].startswith(e['source']+'_20261029'))
  for t in e['trials']:
   key=(path,e['arm'],e['control'],t);assert key not in index;index[key]=e['cohort']
  paths[path]=1
 out=[]
 for path in paths:
  with open(path) as f:
   for line in f:
    q=json.loads(line);key=(path,q['id'],q.get('control'),q['trial'])
    if key in index:
     cohort=index[key];uid=cohort+'|'+str(q['trial']);assert uid in identities
     out.append((identities[uid],q))
 with open(pins[-1]['path']) as f:
  for line in f:
   q=json.loads(line)
   if q['stage']=='main_v2' and q['id']=='TB3':
    uid='234|main_v2|TB3|none|'+str(q['trial']);assert uid in identities;out.append((identities[uid],q))
 assert len(out)==3456 and {r[0]['uid'] for r in out}==set(identities)
 return sorted(out,key=lambda r:(r[0]['cohort'],r[0]['trial']))
def physical(q):
 k=q['key'];n=len(k['deck']);acts=[]
 for perm in k['actions']:
  assert sorted(perm)==list(range(n));forward=[0]*n
  for to,old in enumerate(perm):forward[old]=to
  acts.append(forward)
 def run(seq,dec):
  pos=[0]*n
  for p,label in enumerate(k['deck']):pos[label]=p
  last=None;history=[];out=[]
  for item in seq:
   sites=k['read'][:]
   if k.get('id')=='TS4':
    for x in history:sites=[k['fast'][x][p] for p in sites]
   assert len(set(sites))==len(sites)
   if last is not None and pos[last] in sites:
    assert k.get('id')=='TS4';target=next(p for p in range(n) if p not in sites);other=pos.index(target);pos[last],pos[other]=target,pos[last]
   if dec:label=item;a=sites.index(pos[label]);out.append(a)
   else:a=item;label=pos.index(sites[a]);out.append(label)
   pos=[acts[a][p] for p in pos];history=(history+[a])[-4:];last=label
  return out
 assert len(q['S'])==len(q['pt'])==9
 for s,p in zip(q['S'],q['pt']):assert run(s,True)==p and run(p,False)==s
 return sum(map(len,q['S']))
def pair(a,b,x,y,method):
 # Output includes each lag so historical vectors need no source-length truncation.
 tup=(I.direct if method=='direct' else I.streaming)(a,b,x,y)
 reason,d,dp,avail,fork,post,bins=tup
 if method=='stream':
  # Independent location validation; I's functions otherwise share a helper.
  diffs=[j for j,(aa,bb) in enumerate(zip(a,b)) if aa!=bb];sp=[j for j,(aa,bb) in enumerate(zip(x,y)) if aa!=bb]
  dd=diffs[0] if diffs else None;ee=sp[0] if sp else None
  rr=('no_positive_prefix' if dd==0 else 'fork') if dd is not None else ('identical' if len(a)==len(b) else 'strict_prefix')
  if rr=='fork' and dd>=min(len(x),len(y)):rr='missing_source'
  assert (d,dp,reason)==(dd,ee,rr)
 if d is None or d==0:lagc=lago=[0]*64
 else:
  lagc=[int(d+t<min(len(a),len(b)) and a[d+t]==b[d+t]) for t in range(1,65)]
  lago=[int(d+t<min(len(a),len(b))) for t in range(1,65)]
 return dict(reason=reason,cipher_fork=d,plaintext_fork=dp,available=avail,fork_mismatch=fork,post=list(post) if post is not None else [None]*4,including=[None if p is None else p+fork for p in post] if post is not None else [None]*4,bins=[list(z) for z in bins] if bins is not None else None,lag_returns=lagc,lag_opportunities=lago)
def score(identity,q,method='direct'):
 assert len(q['S'])==len(q['pt'])==9
 pairs=[]
 for a,b in itertools.combinations(range(9),2):
  z=pair(q['S'][a],q['S'][b],q['pt'][a],q['pt'][b],method);z.update(i=a,j=b);pairs.append(z)
 return {'identity':identity,'pairs':pairs}
def validate_row(row,source=None):
 assert set(row)=={'identity','pairs'} and len(row['pairs'])==36
 assert [(p['i'],p['j']) for p in row['pairs']]==list(itertools.combinations(range(9),2))
 for p in row['pairs']:
  assert p['reason'] in ('fork','missing_source','identical','strict_prefix','no_positive_prefix')
  assert len(p['post'])==len(p['including'])==4 and len(p['lag_returns'])==len(p['lag_opportunities'])==64
  assert all(x in (0,1) for x in p['lag_returns']+p['lag_opportunities']) and all(c<=o for c,o in zip(p['lag_returns'],p['lag_opportunities']))
  if p['bins'] is not None:
   assert len(p['bins'])==5
   for (lo,hi),z in zip(B,p['bins']):
    assert len(z)==5 and z[0]+z[1]==z[2] and 0<=z[3]<=z[4] and z[4]==sum(p['lag_opportunities'][lo-1:hi]) and z[3]==sum(p['lag_returns'][lo-1:hi])
   for k,post,inc in zip(K,p['post'],p['including']):
    assert (post is None)==(p['available']<k)
    if post is not None:assert 0<=post<=k and inc==post+p['fork_mismatch']
  else:assert all(v is None for v in p['post']+p['including'])
 if source is not None:assert row==score(row['identity'],source,'stream')
def writeclosed(path,rows):
 h=hashlib.sha256()
 with open(path,'wb') as f:
  for r in rows:
   b=enc(r);h.update(b);f.write(b)
  f.write(enc({'_footer':{'count':len(rows),'sha256':h.hexdigest()}}))
 return filehash(path)
def readclosed(path,expected,source=None):
 with open(path,'rb') as f:lines=f.readlines()
 assert lines and lines[-1].endswith(b'\n');foot=json.loads(lines[-1]);assert set(foot)=={'_footer'}
 body=b''.join(lines[:-1]);assert foot['_footer']=={'count':len(lines)-1,'sha256':hashlib.sha256(body).hexdigest()}
 rows=[json.loads(x) for x in lines[:-1]];ids=[r['identity']['uid'] for r in rows];assert len(ids)==len(set(ids)) and set(ids)==set(expected)
 for r in rows:validate_row(r,None if source is None else source[r['identity']['uid']])
 return rows
@functools.lru_cache(maxsize=None)
def ci(x,n):
 if n==0:return [None,None]
 a=float(beta.ppf(.025,x,n-x+1)) if x else 0.;b=float(beta.ppf(.975,x+1,n-x)) if x<n else 1.
 # Independent numerical inversion of binomial tails.
 aa=brentq(lambda p:binom.sf(x-1,n,p)-.025,0,1,xtol=1e-14) if x else 0.
 bb=brentq(lambda p:binom.cdf(x,n,p)-.025,0,1,xtol=1e-14) if x<n else 1.
 assert abs(a-aa)<1e-11 and abs(b-bb)<1e-11
 return [a,b]
def fr(v):return [v.numerator,v.denominator]
def extras(rs,idx,field):
 pairs=[p for r in rs for p in r['pairs']];v=sorted(p[field][idx] for p in pairs if p[field][idx] is not None);n=len(v)
 pv=[]
 for r in rs:
  values=[p[field][idx] for p in r['pairs'] if p[field][idx] is not None]
  if values:pv.append(Fraction(sum(values),len(values)))
 pv.sort();m=len(pv);median=lambda a: Fraction(a[len(a)//2]) if len(a)%2 else (Fraction(a[len(a)//2-1])+Fraction(a[len(a)//2]))/2
 return {'pair_valid':n,'pair_sum':sum(v),'pair_median':fr(median(v)) if n else None,'pair_rank_range':[v[0],v[-1]] if n else None,'pair_cdf':[{'threshold':t,'count':sum(x<=t for x in v),'n':n} for t in TH], 'pair_right_censored':sum(p['reason']=='fork' and p['available']<K[idx] for p in pairs),'pair_ineligible':sum(p['reason']!='fork' for p in pairs),'packet_valid':m,'packet_missing':len(rs)-m,'packet_mean':fr(sum(pv,Fraction())/m) if m else None,'packet_median':fr(median(pv)) if m else None,'packet_rank_range':[fr(pv[0]),fr(pv[-1])] if m else None,'packet_cdf':[{'threshold':t,'count':sum(x<=t for x in pv),'n':m,'interval95':ci(sum(x<=t for x in pv),m)} for t in TH]}
def table(rows):
 groups=collections.defaultdict(list)
 for r in rows:
  identity=r['identity'];groups[(identity['cohort'],'all')].append(r);groups[(identity['cohort'],identity['language'])].append(r)
 result=[]
 for (cohort,lang),rs in sorted(groups.items()):
  pairs=[p for row in rs for p in row['pairs']];reasons=dict(collections.Counter(p['reason'] for p in pairs));bs=[[sum(p['bins'][i][j] for p in pairs if p['bins'] is not None) for j in range(5)] for i in range(5)]
  bins=[{'source_agree':z[0],'source_disagree':z[1],'source_opportunities':z[2],'cipher_returns':z[3],'cipher_opportunities':z[4], 'pooled_source_disagreement_ratio':fr(Fraction(z[1],z[2])) if z[2] else None,'pooled_cipher_return_ratio':fr(Fraction(z[3],z[4])) if z[4] else None} for z in bs]
  stats={}
  for idx,k in enumerate(K):
   vs=[p['post'][idx] for p in pairs if p['post'][idx] is not None];pv=[]
   for r in rs:
    w=[p['post'][idx] for p in r['pairs'] if p['post'][idx] is not None]
    if w:pv.append(Fraction(sum(w),len(w)))
   sv=sorted(pv);mid=len(sv)//2;median=(sv[mid] if len(sv)%2 else (sv[mid-1]+sv[mid])/2) if sv else None
   cdf=[]
   for th in TH:
    count=sum(v<=th for v in pv);cdf.append({'threshold':th,'count':count,'n':len(pv),'interval95':ci(count,len(pv))})
   stats[str(k)]={'pair_valid':len(vs),'pair_censored_or_ineligible':len(pairs)-len(vs),'pair_sum':sum(vs),'pair_mean':fr(Fraction(sum(vs),len(vs))) if vs else None,'packet_valid':len(pv),'packet_missing':len(rs)-len(pv),'packet_mean':fr(sum(pv,Fraction())/len(pv)) if pv else None,'packet_median':fr(median) if median is not None else None,'packet_rank_range':[fr(sv[0]),fr(sv[-1])] if sv else None,'cdf':cdf}
  result.append(dict(cohort=cohort,language=lang,packets=len(rs),pairs=len(pairs),reasons=reasons,bins=bins,full_k=stats,post_detail={str(k):extras(rs,j,'post') for j,k in enumerate(K)},including_fork_detail={str(k):extras(rs,j,'including') for j,k in enumerate(K)}))
 return result
def vectors(row):
 return {'lag_counts':[sum(p['lag_returns'][j] for p in row['pairs']) for j in range(64)],'opportunities':[sum(p['lag_opportunities'][j] for p in row['pairs']) for j in range(64)]}
def comparator(current,historical,schema):
 assert set(current)==set(historical)
 bad=[]
 for uid in sorted(current):
  a=vectors(current[uid]);b=historical[uid]
  for field in ('lag_counts','opportunities'):
   oldfield='lag_opportunities' if schema=='263' and field=='opportunities' else field
   if oldfield not in b or a[field]!=b[oldfield]:bad.append({'uid':uid,'schema':schema,'field':field,'current':a[field],'historical':b.get(oldfield)})
  for field,base in (('counts','lag_counts'),('bin_opportunities','opportunities')):
   oldfield='opportunities' if schema=='263' and field=='bin_opportunities' else field
   if oldfield in b:
    z=[sum(a[base][lo-1:hi]) for lo,hi in B]
    if z!=b[oldfield]:bad.append({'uid':uid,'schema':schema,'field':field,'current':z,'historical':b[oldfield]})
 return bad
def finalize(rows,tables,expected,source=None):
 if len(rows)!=len(expected) or {r['identity']['uid'] for r in rows}!=set(expected):return {'status':'INCOMPLETE'}
 try:
  for r in rows:validate_row(r,None if source is None else source[r['identity']['uid']])
  assert tables==table(rows)
 except (AssertionError,KeyError,ValueError):return {'status':'DISCREPANCY'}
 return {'status':'PASS','rows':len(rows),'tables':len(tables)}
def report_fixture(rows,tables,status):
 # Same report builder is used by rehearsal and production.
 return {'status':status['status'],'packet_count':len(rows),'pair_count':sum(len(r['pairs']) for r in rows),'table_count':len(tables),'reason_totals':dict(collections.Counter(p['reason'] for r in rows for p in r['pairs']))}
def fixture():
 rng=np.random.default_rng(280000001);cases=[]
 for t in range(3):
  c=[];p=[]
  for i in range(9):
   length=38+i*3;common=[0,0,0];tail=rng.integers(0,4,length-3).tolist();c.append(common+tail);p.append(common+rng.integers(0,4,length-3).tolist())
  # Force explicit reasons, independent source and cipher boundaries.
  if t==0:c[1]=c[0][:];c[2]=c[0][:20];p[3]=p[3][:4]
  if t==1:c[1][0]=1
  if t==2:p[2]=p[2][:2]
  identity={'uid':f'fixture|{280000000+t}','cohort':'fixture','language':'en' if t!=1 else 'fi','trial':280000000+t,'book':{'id':0},'stage':'fixture'}
  cases.append((identity,{'S':c,'pt':p}))
 return cases
def hand_counted_reference():
 # Five versus four distinct bodies: 20 crossing pairs, 64 equal positions after fork.
 bodies=[[0,1+(i%2)]+[0]*64 for i in range(9)]
 ident={'uid':'fixture|280000003','cohort':'fixture_reference','language':'en','trial':280000003,'book':{'id':0},'stage':'fixture'}
 row=score(ident,{'S':bodies,'pt':bodies});uid=ident['uid'];expected={'lag_counts':[20]*64,'opportunities':[20]*64}
 assert vectors(row)==expected
 binned=[80,80,160,320,640]
 assert comparator({uid:row},{uid:{**expected,'counts':binned,'bin_opportunities':binned}},'172')==[]
 assert comparator({uid:row},{uid:{**expected,'counts':binned,'bin_opportunities':binned}},'234')==[]
 assert comparator({uid:row},{uid:{'lag_counts':[20]*64,'lag_opportunities':[20]*64,'counts':binned,'opportunities':binned}},'263')==[]
 return {'uid':uid,'crossing_pairs':20,'returns_per_lag':20,'opportunities_per_lag':20,'binned':binned}
def rehearse():
 clock('before complete pipeline rehearsal');reference=hand_counted_reference();cases=fixture();source={i['uid']:q for i,q in cases};ids=list(source)
 rows=[score(i,q) for i,q in cases];other=[score(i,q,'stream') for i,q in cases];assert rows==other
 p=G/'fixture_closed.jsonl';seal=writeclosed(p,rows);read=readclosed(p,ids,source);assert read==rows
 tabs=table(read);assert independent_table(read)==tabs;final=finalize(read,tabs,ids,source);assert final['status']=='PASS';report=report_fixture(read,tabs,final);assert report['packet_count']==3
 old={r['identity']['uid']:vectors(r) for r in rows};cur={r['identity']['uid']:r for r in rows};assert comparator(cur,old,'172')==[]
 old263={uid:{'lag_counts':z['lag_counts'],'lag_opportunities':z['opportunities'],'counts':[sum(z['lag_counts'][lo-1:hi]) for lo,hi in B],'opportunities':[sum(z['opportunities'][lo-1:hi]) for lo,hi in B]} for uid,z in old.items()}
 assert comparator(cur,old263,'263')==[] and comparator(cur,old,'234')==[]
 bad=json.loads(json.dumps(old));bad[ids[0]]['lag_counts'][0]+=1;assert len(comparator(cur,bad,'172'))==1
 routes=[]
 for kind in ('missing','duplicate','truncated','semantic_pair','semantic_lag','semantic_identity'):
  q=json.loads(json.dumps(rows))
  if kind=='missing':q.pop()
  if kind=='duplicate':q.append(q[0])
  if kind=='semantic_pair':
   z=next(p for p in q[0]['pairs'] if p['post'][0] is not None);z['post'][0]=(z['post'][0]+1)%5;z['including'][0]=z['post'][0]+z['fork_mismatch']
  if kind=='semantic_lag':
   z=next(p for p in q[0]['pairs'] if p['bins'] is not None and p['lag_opportunities'][0]);z['lag_returns'][0]=1-z['lag_returns'][0];z['bins'][0][3]=sum(z['lag_returns'][:4])
  if kind=='semantic_identity':q[0]['identity']['book']['id']=999
  writeclosed(p,q)
  if kind=='truncated':p.write_bytes(p.read_bytes()[:-8])
  try:
   z=readclosed(p,ids,source)
   # Identity fields require expected identity comparison separately from content.
   assert [r['identity'] for r in z]==[i for i,_ in cases]
   assert finalize(z,table(z),ids,source)['status']=='PASS'
  except (AssertionError,KeyError,ValueError,json.JSONDecodeError,TypeError):routes.append(kind)
  else:raise AssertionError('undetected '+kind)
 assert finalize(rows[:-1],table(rows[:-1]),ids)['status']=='INCOMPLETE'
 wrong=json.loads(json.dumps(tabs));wrong[0]['packets']+=1;assert finalize(rows,wrong,ids)['status']=='DISCREPANCY'
 assert len(routes)==6
 writeclosed(p,rows);assert readclosed(p,ids,source)==rows
 out={'utc':now(),'fixture_ids':ids,'routes_detected':routes,'actual_routes':['writer','reader','source_semantic_recount','table','independent_table','two_endpoint_interval','finalizer_PASS_INCOMPLETE_DISCREPANCY','report','comparator_172_234_263'],'fixture_seal':filehash(p),'hand_counted_reference':reference,'fixture_report':report,'status':'PASS'}
 dump(R/'REHEARSAL.json',out);clock('rehearsal checkpoint');return out
def freeze():
 pre=json.load(open(R/'PREFLIGHT.json'));assert pre['exhaustive_quadruples']==50625 and all(x['pass'] for x in pre['power'].values())
 rh=rehearse();deps=[R/'pipeline280.py',R/'instrument280.py',R/'identity280.py',R/'PREFLIGHT.json',R/'IDENTITY_CHECKPOINT.json',R/'REHEARSAL.json',R/'GENERATED_MANIFEST.json',Path('results/saved_lag_hump_census_20261029/SELECTION_PINS.json'),Path('results/saved_lag_hump_census_20261029/PROTOCOL.md')]
 out={'utc':now(),'dependencies':{str(p):filehash(p) for p in deps},'identity_generated':{str(p):filehash(p) for p in (G/'IDENTITIES.json',G/'REUSE.json')},'seed':280000000,'fixture_seed':280000001,'source_and_cipher_clock':'first positive ciphertext fork, separate source and ciphertext availability','k':list(K),'lag_bins':list(B),'thresholds':list(TH),'interval':'two-sided 95% exact CP, beta quantile independently checked by binomial inversion tolerance 1e-11','unit':'packet for CDF and intervals; pairs for counts only','runtime_multiplier':4,'reserve_seconds':RESERVE,'budget_end_utc':'2026-10-29T22:54:23+00:00','pilot_selection':'first EN and FI trial in each of 19 original cohorts and first eight V2 TB3 trials','historical_exposure':'step 277 numerical scorer exposure and two post-seal comparisons retained; informed repeat','status':'PASS'}
 dump(R/'FREEZE.json',out);clock('freeze checkpoint');return out
def checkfreeze():
 f=json.load(open(R/'FREEZE.json'));assert f['status']=='PASS'
 for p,expected in {**f['dependencies'],**f['identity_generated']}.items():assert filehash(p)==expected,p
 assert remaining()>RESERVE
 return f
def pilot():
 clock('before pilot');checkfreeze();t=time.monotonic();source=load_selection();groups=collections.defaultdict(list)
 for i,q in source:groups[i['cohort']].append((i,q))
 chosen=[]
 for name,rr in sorted(groups.items()):
  if name.startswith('234|'):chosen.extend(rr[:8])
  else:
   for lang in ('en','fi'):chosen.append(next((i,q) for i,q in rr if i['language']==lang))
 assert len(chosen)==46;ids=[i['uid'] for i,q in chosen];src={i['uid']:q for i,q in chosen}
 chars=sum(physical(q) for i,q in chosen);rows=[score(i,q) for i,q in chosen];assert rows==[score(i,q,'stream') for i,q in chosen]
 path=G/'pilot.jsonl';seal=writeclosed(path,rows);r=readclosed(path,ids,src);assert [x['identity'] for x in r]==[i for i,q in chosen];tabs=table(r);status=finalize(r,tabs,ids,src);assert status['status']=='PASS';rep=report_fixture(r,tabs,status)
 assert hand_counted_reference()['returns_per_lag']==20
 fixture_cases=fixture();fx=[score(i,q) for i,q in fixture_cases];hist={r['identity']['uid']:vectors(r) for r in fx};assert comparator({r['identity']['uid']:r for r in fx},hist,'172')==[]
 secs=time.monotonic()-t;estimate=secs*3456/46*4;available=remaining()-RESERVE;passed=estimate<available
 out={'utc':now(),'packets':len(rows),'characters_roundtripped':chars,'seal':seal,'seconds':secs,'forecast_seconds_multiplier_4':estimate,'remaining_after_reserve_seconds':available,'correctness':'PASS','forecast':'PASS' if passed else 'FAIL','status':'PASS' if passed else 'FAIL','report':rep}
 dump(R/'PILOT.json',out);clock('pilot checkpoint',status=out['status']);assert passed
 return out
def main_census():
 clock('before full census');checkfreeze();p=json.load(open(R/'PILOT.json'));assert p['status']=='PASS';source=load_selection();ids=[i['uid'] for i,q in source];rows=[score(i,q) for i,q in source]
 path=G/'ROWS.jsonl';seal=writeclosed(path,rows);r=readclosed(path,ids);assert [x['identity'] for x in r]==[i for i,q in source];tabs=table(r);status=finalize(r,tabs,ids);assert status['status']=='PASS';dump(R/'TABLES.json',tabs);dump(R/'CLOSED_SEAL.json',{'utc':now(),'rows':seal,'tables':filehash(R/'TABLES.json'),'status':status,'report':report_fixture(r,tabs,status)});clock('full census sealed checkpoint')
def independent_extras(rs,idx,field):
 counts=collections.Counter(); packets=[];censored=invalid=0
 for row in rs:
  numerator=denominator=0
  for pair in row['pairs']:
   v=pair[field][idx]
   if v is not None:counts[v]+=1;numerator+=v;denominator+=1
   elif pair['reason']=='fork':censored+=1
   else:invalid+=1
  if denominator:packets.append(Fraction(numerator,denominator))
 ordered=sorted(v for v,n in counts.items() for _ in range(n));packets.sort();n=len(ordered);m=len(packets)
 def med(xs):
  if not xs:return None
  middle=len(xs)//2
  return Fraction(xs[middle]) if len(xs)%2 else (Fraction(xs[middle-1])+Fraction(xs[middle]))/2
 def ranks(xs):return [fr(Fraction(xs[0])),fr(Fraction(xs[-1]))] if xs else None
 paircdf=[{'threshold':t,'count':sum(count for value,count in counts.items() if value<=t),'n':n} for t in TH]
 packetcdf=[]
 for t in TH:
  successes=sum(1 for x in packets if x<=t);packetcdf.append({'threshold':t,'count':successes,'n':m,'interval95':ci(successes,m)})
 return {'pair_valid':n,'pair_sum':sum(value*count for value,count in counts.items()),'pair_median':fr(med(ordered)) if n else None,'pair_rank_range':[ordered[0],ordered[-1]] if n else None,'pair_cdf':paircdf,'pair_right_censored':censored,'pair_ineligible':invalid,'packet_valid':m,'packet_missing':len(rs)-m,'packet_mean':fr(sum(packets,Fraction())/m) if m else None,'packet_median':fr(med(packets)) if m else None,'packet_rank_range':ranks(packets),'packet_cdf':packetcdf}
def independent_table(rows):
 # Rebuild the full table through packet-first accumulators and rational ranks.
 out=[]
 for cohort in sorted({r['identity']['cohort'] for r in rows}):
  for lang in sorted({'all'}|{r['identity']['language'] for r in rows if r['identity']['cohort']==cohort}):
   subset=[r for r in rows if r['identity']['cohort']==cohort and (lang=='all' or r['identity']['language']==lang)];n=len(subset);reasons=collections.Counter();bins=[[0]*5 for _ in B];ps=[[] for k in K];av=[[] for k in K]
   for row in subset:
    for z in row['pairs']:
     reasons[z['reason']]+=1
     if z['bins']:
      for j in range(5):
       for l in range(5):bins[j][l]+=z['bins'][j][l]
    for j in range(4):
     vals=[z['post'][j] for z in row['pairs'] if z['post'][j] is not None];ps[j].extend(vals)
     if vals:av[j].append(Fraction(sum(vals),len(vals)))
   bj=[]
   for a,b,c,d,e in bins:bj.append({'source_agree':a,'source_disagree':b,'source_opportunities':c,'cipher_returns':d,'cipher_opportunities':e,'pooled_source_disagreement_ratio':fr(Fraction(b,c)) if c else None,'pooled_cipher_return_ratio':fr(Fraction(d,e)) if e else None})
   stat={}
   for j,k in enumerate(K):
    v=ps[j];a=sorted(av[j]);m=len(a);median=(a[m//2] if m%2 else (a[m//2-1]+a[m//2])/2) if m else None
    stat[str(k)]={'pair_valid':len(v),'pair_censored_or_ineligible':36*n-len(v),'pair_sum':sum(v),'pair_mean':fr(Fraction(sum(v),len(v))) if v else None,'packet_valid':m,'packet_missing':n-m,'packet_mean':fr(sum(a,Fraction())/m) if m else None,'packet_median':fr(median) if m else None,'packet_rank_range':[fr(a[0]),fr(a[-1])] if m else None,'cdf':[{'threshold':t,'count':sum(x<=t for x in a),'n':m,'interval95':ci(sum(x<=t for x in a),m)} for t in TH]}
   out.append({'cohort':cohort,'language':lang,'packets':n,'pairs':36*n,'reasons':dict(reasons),'bins':bj,'full_k':stat,'post_detail':{str(k):independent_extras(subset,j,'post') for j,k in enumerate(K)},'including_fork_detail':{str(k):independent_extras(subset,j,'including') for j,k in enumerate(K)}})
 return sorted(out,key=lambda x:(x['cohort'],x['language']))
def audited_file(path,manifest,suffix):
 ent=next(x for x in manifest['files'] if x['path'].endswith(suffix));assert_pin(path,ent)
def audit():
 clock('before clean regeneration and historical comparison');checkfreeze();sealed=json.load(open(R/'CLOSED_SEAL.json'));assert filehash(G/'ROWS.jsonl')==sealed['rows'] and filehash(R/'TABLES.json')==sealed['tables'];source=load_selection();ids=[i['uid'] for i,q in source];primary=readclosed(G/'ROWS.jsonl',ids)
 clean=G/'clean';clean.mkdir(exist_ok=True);other=[score(i,q,'stream') for i,q in source];path=clean/'ROWS.jsonl';cleanhash=writeclosed(path,other);assert cleanhash==sealed['rows'];assert readclosed(path,ids)==primary==other
 a=json.load(open(R/'TABLES.json'));b=independent_table(other);assert a==b;dump(clean/'TABLES.json',b);assert filehash(clean/'TABLES.json')==filehash(R/'TABLES.json')
 # Historical numeric rows are opened only after both outputs were closed and sealed.
 p263=H/'generated/continuation/census.jsonl';s263=json.load(open(H/'CONTINUATION_CLOSED_SEAL.json'));assert filehash(p263)==s263['rows']
 p172=ROOT/'generated/RESCORED.jsonl';audited_file(p172,json.load(open(ROOT/'GENERATED_MANIFEST.json')),'/generated/RESCORED.jsonl')
 p234=V/'generated/main_v2_scores.jsonl';audited_file(p234,json.load(open(V/'CLOSED_OUTPUT_SEAL_V2.json')),'main_v2_scores.jsonl')
 def jsonl(path):
  with open(path) as f:
   for line in f:
    q=json.loads(line)
    if '_footer' not in q:yield q
 old263={r['uid']:r for r in jsonl(p263)};old172={r['uid']:r for r in jsonl(p172)};old234={'234|main_v2|TB3|none|'+str(r['trial']):r for r in jsonl(p234) if r['id']=='TB3'}
 allrows={r['identity']['uid']:r for r in primary};orig={k:v for k,v in allrows.items() if not k.startswith('234|')};v2={k:v for k,v in allrows.items() if k.startswith('234|')};assert (len(old263),len(old172),len(old234))==(3456,3200,256)
 discrepancies=comparator(allrows,old263,'263')+comparator(orig,old172,'172')+comparator(v2,old234,'234');dump(R/'DISCREPANCIES.json',discrepancies)
 allpairs=[p for r in primary for p in r['pairs']];reasons=dict(collections.Counter(p['reason'] for p in allpairs));eligible={str(k):sum(p['post'][j] is not None for p in allpairs) for j,k in enumerate(K)};censored={str(k):len(allpairs)-eligible[str(k)] for k in K}
 diff=collections.Counter((p['cipher_fork'],p['plaintext_fork']) for p in allpairs if p['reason'] in ('fork','missing_source') and p['cipher_fork']!=p['plaintext_fork']);dump(R/'CLOCK_DISCREPANCIES.json',[{'cipher_fork':a,'plaintext_fork':b,'pairs':c} for (a,b),c in sorted(diff.items(),key=lambda x:str(x[0]))])
 out={'utc':now(),'rows_rebuilt':len(other),'pairs_rebuilt':len(allpairs),'clean_rows':cleanhash,'clean_tables':filehash(clean/'TABLES.json'),'scientific_fields_different':0,'historical_rows_compared':{'263':len(old263),'172':len(old172),'234':len(old234)},'historical_discrepancies':len(discrepancies),'reason_counts':reasons,'full_k_eligible_pairs':eligible,'full_k_censored_or_ineligible_pairs':censored,'source_cipher_fork_discrepancy_pairs':sum(diff.values()),'historical_pins':{str(x):filehash(x) for x in (p263,p172,p234)},'status':'PASS' if not discrepancies else 'DISCREPANCY'}
 dump(R/'AUDIT.json',out);clock('clean regeneration and comparison checkpoint',status=out['status']);return out
if __name__=='__main__':
 stage=sys.argv[1]
 if stage=='freeze':print(json.dumps(freeze(),indent=2))
 elif stage=='pilot':print(json.dumps(pilot(),indent=2))
 elif stage=='census':main_census()
 elif stage=='audit':print(json.dumps(audit(),indent=2))
 else:raise ValueError(stage)
