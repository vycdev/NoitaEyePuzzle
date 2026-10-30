"""Separate timing receipts for both formerly late validators, before pilot."""
import json,time,copy,hashlib,datetime
import run,verify,measures as M,physical,sources
P,G=run.P,run.G;run.ck('before_final_preflight');bs=run.generate('fresh_control_namespace',run.jobs(653900000,2),True);times={'source':0.,'physical':0.,'alternate_lag_and_run':0.,'literal_map':0.,'slow_discovery':0.};maps=0
for b in bs:
 start=time.monotonic();sources.audit(b,run.BOOKS);times['source']+=time.monotonic()-start
 for c in b['carriers']:
  start=time.monotonic();physical.physical(c);times['physical']+=time.monotonic()-start;r=M.row(b,c)
  start=time.monotonic();a,o,cov=verify.alternate(c['S'],c['pt']);assert a==r['lag_counts'] and o==r['opportunities'] and cov==r['coverage'];times['alternate_lag_and_run']+=time.monotonic()-start
  start=time.monotonic();maps+=verify.maps(c);times['literal_map']+=time.monotonic()-start
  start=time.monotonic();assert verify.slow_discover(c['S'])==sorted(map(verify.hkey,c['H']));times['slow_discovery']+=time.monotonic()-start
# Real passage-map corruption, with a one-arrow deficit, reaches the actual checker.
c=next(c for b in bs for c in b['carriers'] if c['H']);z=copy.deepcopy(c);z['H'][0]['arrows'].pop()
try:verify.maps(z);caught=False
except AssertionError:caught=True
assert caught
run.save('PREPILOT_VALIDATOR_TIMING.json',{'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'fresh_trials':[b['trial'] for b in bs],'packets':10,'maps':maps,'independent_timings_seconds':times,'literal_map_mutant':{'missing_arrows':1,'caught':caught},'before_pilot':True})
files={}
for p in sorted(P.iterdir()):
 if p.suffix in ('.py','.cjs') or p.name in ('FREEZE.json','CONTROLS.json','AUTHENTICATION.json','PREPILOT_VALIDATOR_TIMING.json','BOOK_NORMALIZATION.json'):
  b=p.read_bytes();files[p.name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
run.save('PREPILOT_IMPLEMENTATION.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files,'chronology':'All source/mask/lag/run/map/discovery/graph reducers, consumers, controls, pilot/main/regeneration/report code complete and exercised before pilot. No blindness claim or seal requirement; this receipt records chronology.'})
run.ck('final_preflight_complete',times=times)
