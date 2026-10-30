import json, hashlib, itertools, math, sys, datetime
from pathlib import Path
from scipy.stats import beta
P=Path('results/k0_postfork_lag_profile_20261030'); G=P/'generated'
RAW=Path('results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl')
EYE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def save(p,o):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def checkpoint(stage):
 with (P/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def pair(a,b):
 n=min(len(a),len(b));d=0
 while d<n and a[d]==b[d]:d+=1
 hit=[0]*64;opp=[0]*64
 if 0<d<n:
  for k in range(1,65):
   if d+k<n:opp[k-1]=1;hit[k-1]=int(a[d+k]==b[d+k])
 return hit,opp
def count(b):
 out=[]
 for i,j in itertools.combinations(range(len(b)),2):
  h,o=pair(b[i],b[j]);out.append({'i':i,'j':j,'h':h,'o':o})
 return out
def sums(rows):return [[sum(r[k][i] for r in rows) for i in range(64)] for k in ('h','o')]
def binval(h,o,a,b):return [sum(h[a-1:b]),sum(o[a-1:b])]
def controls():
 # Expected values are fixed before evaluation; lags of every opportunity are checked.
 tests=[('known_returns',[0,1]+list(range(2,22)),[0,99]+[x if k in (1,6,20) else x+100 for k,x in enumerate(range(2,22),1)],[1,6,20],list(range(1,21))),('no_prefix',[0,1,2],[9,1,2],[],[]),('short_censored',[0,1,2,3],[0,9,2,8,7], [1],[1,2])]
 result=[]
 for name,a,b,eh,eo in tests:
  h,o=pair(a,b);got_h=[i+1 for i,v in enumerate(h) if v];got_o=[i+1 for i,v in enumerate(o) if v]
  result.append(dict(name=name,expected_hits=eh,expected_opportunities=eo,observed_hits=got_h,observed_opportunities=got_o));assert (got_h,got_o)==(eh,eo),result[-1]
 save(P/'CONTROLS.json',{'tests':result,'fixes':[],'status':'PASS'});checkpoint('controls')
def eye():
 raw=EYE.read_bytes();assert sha(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'
 h,o=sums(count(json.loads(raw)));bins=[binval(h,o,*x) for x in BINS];expected=[[4,144],[11,144],[17,288],[34,576],[17,1152]]
 assert bins==expected and sum(h[:32])==66 and sum(h[:8])==15,(bins,sum(h[:32]),sum(h[:8]))
 save(P/'EYE_CONTROL.json',{'sha256':sha(raw),'expected_bins':expected,'observed_bins':bins,'expected_S2':66,'observed_S2':sum(h[:32]),'expected_E8':[15,66],'observed_E8':[sum(h[:8]),sum(h[:32])],'status':'PASS','fixes':[]});checkpoint('eye_control')
def q(v):
 a=sorted(v);return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None
def run(dest):
 raw=RAW.read_bytes();assert sha(raw)=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'
 data=[json.loads(x) for x in raw.splitlines()];assert len(data)==384 and len({x['trial'] for x in data})==384
 rows=[]
 for x in data:
  assert [len(z) for z in x['S']]==[98,102,117,101,136,123,118,119,113]
  pairs=count(x['S']);h,o=sums(pairs)
  rows.append({'trial':x['trial'],'language':x['language'],'book':x['book']['id'],'h':h,'o':o,'pairs':pairs})
 assert all(all(v==36 for v in r['o']) for r in rows)
 H=[sum(r['h'][k] for r in rows) for k in range(64)];O=[sum(r['o'][k] for r in rows) for k in range(64)]
 lag=[{'lag':k+1,'pooled':[H[k],O[k]],'group_quantiles_025_50_975':q([r['h'][k]/r['o'][k] for r in rows if r['o'][k]])} for k in range(64)]
 bins=[{'lags':[a,b],'pooled':binval(H,O,a,b),'group_quantiles_025_50_975':q([sum(r['h'][a-1:b])/sum(r['o'][a-1:b]) for r in rows])} for a,b in BINS]
 diff=[sum(r['h'][4:8])/sum(r['o'][4:8])-sum(r['h'][:4])/sum(r['o'][:4]) for r in rows];n=sum(d>0 for d in diff);N=len(diff)
 rise={'count':n,'n':N,'fraction':n/N,'cp95':[float(beta.ppf(.025,n,N-n+1)) if n else 0,float(beta.ppf(.975,n+1,N-n)) if n<N else 1],'difference_quantiles_025_50_975':q(diff),'differences':diff,'ties':sum(d==0 for d in diff)}
 pairtable=[]
 for idx,(i,j) in enumerate(itertools.combinations(range(9),2)):
  hh,oo=sums([r['pairs'][idx] for r in rows]);pairtable.append({'roles':[ROLES[i],ROLES[j]],'1-4':binval(hh,oo,1,4),'5-8':binval(hh,oo,5,8)})
 def split(rs):
  hh,oo=sums(rs);s=sum(hh[:32]);return {'groups':len(rs),'lag_1':hh[0],'lag_2':hh[1],'lag_3_4':sum(hh[2:4]),'lag_5_8':sum(hh[4:8]),'numerator':sum(hh[:8]),'S2':s,'E8':sum(hh[:8])/s if s else None}
 total=split(rows);A=total['numerator'];D=total['S2']; excess=A-.227*D
 order=sorted(range(8),key=lambda k:(-H[k],k));removed=[];v=0
 for k in order:
  if (A-v)/(D-v)<=.227:break
  removed.append(k+1);v+=H[k]
 assert (A-v)/(D-v)<=.227 and (len(removed)==1 or (A-(v-H[removed[-1]-1]))/(D-(v-H[removed[-1]-1]))>.227)
 short=(H[0]+H[1])/excess
 decomp={'total':total,'language':{x:split([r for r in rows if r['language']==x]) for x in ['en','fi']},'book':{str(x):split([r for r in rows if r['book']==x]) for x in sorted({r['book'] for r in rows})},'minimal_lags_removed':removed,'removed_returns':v,'E8_after_removing_lag_opportunities_and_returns':(A-v)/(D-v),'excess_returns_over_0227':excess,'short_lag_share_of_excess':short,'verdict':'E8_EXCESS_SHORT_LAG' if short>=.6 else 'E8_EXCESS_BROAD','method':'Remove all returns at selected lags from both E8 numerator and S2 denominator; descending counts gives minimum cardinality.'}
 save(dest/'GROUPS.json',rows);save(dest/'PROFILE.json',{'lags':lag,'bins':bins,'rise':rise});save(dest/'PAIRS.json',pairtable);save(dest/'DECOMPOSITION.json',decomp)
if __name__=='__main__':
 if sys.argv[1]=='eye':eye()
 elif sys.argv[1]=='controls':controls()
 elif sys.argv[1]=='main':run(G/'main');checkpoint('main_A_B_C')
 elif sys.argv[1]=='rebuild':
  d=G/'rebuild';assert not d.exists();run(d)
  fs=['GROUPS.json','PROFILE.json','PAIRS.json','DECOMPOSITION.json']
  for f in fs:
   a=json.loads((G/'main'/f).read_text());b=json.loads((d/f).read_text());assert json.dumps(json.loads(json.dumps(a)),sort_keys=True)==json.dumps(json.loads(json.dumps(b)),sort_keys=True)
  save(P/'REBUILD.json',{'status':'PASS','comparison':'JSON round-trip and sorted dumps','files':{f:sha((d/f).read_bytes()) for f in fs}});checkpoint('empty_rebuild')
