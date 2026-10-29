import datetime as dt,hashlib,json,math,os,subprocess,time
from pathlib import Path
O=Path(__file__).resolve().parent;P=json.loads((O/'PROTOCOL.json').read_text());G=O/'generated'
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[v]='1'
def dump(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def clock(s):
 t=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(P['start_utc'])).total_seconds();q={'stage':s,'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'charged_seconds':t}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(q,flush=True)
 if t>11700:raise RuntimeError('reserve')
def seed(stage,i):return int.from_bytes(hashlib.sha256(json.dumps([104000000,stage,i,'key'],separators=(',',':')).encode()).digest()[:8],'big')
def run(n,m,s,i,physical=False,secs=240):
 out=G/f'tiny_{i}_{int(physical)}.json';subprocess.run([str(G/'tiny'),str(n),str(m),str(s),str(seed('tiny',i)),str(secs),'100000000',str(int(physical)),str(out)],check=True,timeout=secs+60);r=json.loads(out.read_text());r['case']=i
 return r
clock('stage2_before');begin=time.monotonic();valid=[]
for i in range(20):
 a=run(5,1+i%2,(i//2)%2,104200000+i,secs=60);b=run(5,1+i%2,(i//2)%2,104200000+i,True,60)
 assert a['status']==b['status']=='EXACT' and a['prior']==b['prior'] and a['consistent']==b['consistent']
 valid.append({'case':a['case'],'n':5,'m':a['m'],'S_type':a['S_type'],'prior':a['prior'],'counts_exact':True,'K_E_U_all_1_2_4_8_counts':True})
 clock(f'stage2_validation_{i}_checkpoint')
dump('TINY_SECOND_IMPLEMENTATION.json',{'pass':True,'complete_cases':20,'independent':'explicit two physical decks and brute hidden-letter enumeration versus Delta-only equation recursion','rows':valid})
rows=[];cells=[(n,m,s) for m in [1,2] for n in [5,7,9,11,13] for s in [0,1]]+[(n,m,2) for n in [5,7] for m in [1,2]]
for i,(n,m,s) in enumerate(cells):
 clock(f'stage2_cell_{n}_{m}_{s}_before');remaining=2400-(time.monotonic()-begin)
 if remaining<15:rows.append({'n':n,'m':m,'S_type':s,'status':'NOT_RUN_stage_budget'});continue
 r=run(n,m,s,104210000+i,secs=min(240,remaining-5))
 if r['status']=='EXACT':
  assert r['enumerated_keys']==r['prior'] and all(v>0 for a in r['consistent'].values() for v in a)
  r['bits']={mode:[math.log2(r['prior']/v) for v in vals] for mode,vals in r['consistent'].items()}
 rows.append(r);dump('TINY_CHECKPOINT.json',{'rows':rows});clock(f'stage2_cell_{n}_{m}_{s}_checkpoint')
# Scaling is deliberately limited to complete same-prior cells.
import numpy as np
fits=[]
for m in [1,2]:
 for s in [0,1]:
  rs=[r for r in rows if r.get('status')=='EXACT' and r['m']==m and r['S_type']==s]
  if len(rs)<3:continue
  x=np.array([[1,math.log2(r['n'])] for r in rs])
  for mode in 'KEU':
   for j,k in enumerate([1,2,4,8]):
    y=np.array([r['bits'][mode][j] for r in rs]);b=np.linalg.lstsq(x,y,rcond=None)[0];pred=float(b@[1,math.log2(83)])
    fits.append({'m':m,'S_type':s,'mode':mode,'pairs':k,'n_values':[r['n'] for r in rs],'intercept':float(b[0]),'log2_n_slope':float(b[1]),'n83_extrapolation_bits':pred,'in_sample_RMSE':float(np.sqrt(np.mean((x@b-y)**2))),'warning':'conditional on known read map, 3letters, four postfork symbols and this uniform distinct-action prior; no full83letter/key information estimate'})
dump('TINY.json',{'pair_counts':[1,2,4,8],'rows':rows,'scaling_fits':fits,'complete_cases':sum(r['status']=='EXACT' for r in rows),'second_implementation_cases':20,'seconds':time.monotonic()-begin,'censoring':'UNKNOWN counts are incomplete and carry no information-bit claim; prior can exceed state cap without enumerating any key','prior_scope':'uniform distinct exact-m transposition products, conditional canonical read map and known S or allS; not uniform ordered swap histories'})
clock('stage2_after')
