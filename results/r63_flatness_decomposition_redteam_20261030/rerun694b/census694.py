#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,time,pathlib,collections,math,hashlib
from instrument694 import counts,terms,oracle,match,dump
from pilot694 import scan,sha,physical,MAIN
from report694 import report
from rebuild694 import reconstruct,compare
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';START=int(os.environ.get('STEP694_START','1793361624'))

def now(label):
 remaining=10800-(time.time()-START)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'remaining_seconds':remaining})+'\n')
 if remaining<1200:raise RuntimeError('delivery reserve reached')

def main():
 now('census_begin');t=time.monotonic();jobs=json.loads((MAIN/'jobs.json').read_text());js={}
 for q in jobs:
  if q['id'] not in ('R_6_3','K0'):continue
  k=q['trial'],q['id'];assert k not in js and q['stage']=='main' and q['null']==(q['id']=='R_6_3');js[k]=q
 assert len(js)==8192 and len({t for t,a in js})==4096
 rr={}
 for r in scan('rows.jsonl'):
  if r['id'] not in ('R_6_3','K0') or r['control']:continue
  k=r['trial'],r['id'];assert k not in rr and k in js and r['stage']=='main';rr[k]=r
 assert rr.keys()==js.keys(); own=[];pair={};seen=set();selected=json.loads((D/'PILOT.json').read_text())['ids'];audit=set(selected[:8]+selected[9:17]);audit_counts=0;characters=0
 for p in scan('packets.jsonl'):
  if p['id'] not in ('R_6_3','K0') or p['control']:continue
  key=p['trial'],p['id'];assert key in js and key not in seen;seen.add(key);r=rr[key]
  assert p['stage']=='main' and p['null']==js[key]['null'] and p['language']==r['language'] and p['book']==r['book']
  assert [len(s) for s in p['S']]==[98,102,117,101,136,123,118,119,113] and [len(s) for s in p['pt']]==[98,102,117,101,136,123,118,119,113]
  assert p['source_hash']==sha(p['pt']) and p['key_hash']==sha(p['key']);physical(p);characters+=sum(map(len,p['pt']))
  sig=(p['pt'],p['source_hash'],p['book'],p['language'],p['key']['deck'])
  if p['trial'] in pair:assert pair.pop(p['trial'])==sig
  else:pair[p['trial']]=sig
  c=counts(p['S']);v=terms(c)
  if p['trial'] in audit:assert match(v,oracle(c));audit_counts+=1
  own.append({'trial':p['trial'],'arm':'R' if p['id']=='R_6_3' else 'K','corner':r['group_corner'],'language':p['language'],'book':p['book']['id'],'value':v,'counts':c.tolist()})
 assert seen==set(js) and not pair and len(own)==8192 and audit_counts==32
 with (G/'own_rows.jsonl').open('x') as f:
  for r in own:f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
 dump(D/'CENSUS.json',{'status':'COMPLETE','original_packets':len(own),'paired_trials':len(js)//2,'physical_roundtrips':len(own),'characters':characters,'independent_rational_packets':audit_counts,'audit_trials':sorted(audit),'source_key_hashes':'all checked','same_source_book_language_initial_deck':'all 4096 pairs checked; full actions not asserted','seconds':time.monotonic()-t});now('census_checkpoint')
 t=time.monotonic();out=report(own,G/'census_report',2000);now('summary_checkpoint');rebuilt=reconstruct(own,G/'census_rebuild',2000);compare(out,rebuilt);assert (G/'census_report/details.md').read_bytes()==(G/'census_rebuild/details.md').read_bytes();dump(D/'REBUILD.json',{'summary_and_intervals':'agree abs 1e-9 / rel 1e-11','independently_rendered_markdown':True,'bootstrap_seed':6941030,'bootstrap_note':'own NumPy PCG64 stream; no byte-equality claim with historical stream','seconds':time.monotonic()-t});now('rebuild_checkpoint')
 # All comparisons occur after own rows and summary are saved.
 err=0
 for r in own:
  original=rr[r['trial'],'R_6_3' if r['arm']=='R' else 'K0']['b'];err=max(err,abs(original-r['value']['b']))
 s=out['all/all']['arms'];d=s['K']['b']-s['R']['b'];ds=sum(s['K']['self'])-sum(s['R']['self']);dc=sum(s['K']['pairs'])-sum(s['R']['pairs']);owncorner=out['all/own']['arms'];both=out['all/both']['arms'];mR=owncorner['R']['b_nearest_rank_025_50_975'][1];mK=owncorner['K']['b_nearest_rank_025_50_975'][1]
 targets={'b_difference':d,'self_difference':ds,'cross_difference':dc,'own_R_n':owncorner['R']['n'],'own_K_n':owncorner['K']['n'],'both_n':both['R']['n'],'R_median':mR,'K_median':mK,'max_archived_b_abs_error':err}
 assert err<1e-8 and abs(d-283.106443)<1e-6 and abs(ds-49.036282)<1e-6 and abs(dc-234.070161)<1e-6 and (owncorner['R']['n'],owncorner['K']['n'],both['R']['n'])==(758,128,26)
 assert abs(mR-84.563926941)<1e-9 and abs(mK-135.917808219)<1e-9
 dump(D/'COMPARISON.json',targets);now('comparison_checkpoint')
if __name__=='__main__':main()
