"""Compact receipts and authenticate only this task's owned bulk."""
from cr1257_common import *
import importlib.metadata,platform

def replays():
 parts=[read(R/f'REPLAY_COMM_{tag}.json')for tag in ('S3','U')];assert all(x['all_passed']for x in parts)
 dump('REPLAY_COMM',dict(rows=[r for p in parts for r in p['rows']],unique_supported_cuts=sum(p['unique_supported_cuts']for p in parts),all_passed=True,scope='Independent Python replay of the sufficient lower certificates, all whole-window pair cuts and the positive commuting extensions. Full exploratory cuts remain authenticated bulk.'))

def summary():
 clock('stage4_summary_before');pilot=read(R/'PILOT.json');assert pilot['packets']==240 and pilot['physical_characters']==246480
 power=read(R/'PILOT_POWER.json');eyes=read(R/'EYE_FINAL.json');distributions=[]
 for r in power['distributions']:
  lo=[x for x,inf in zip(r['lower'],r.get('infinite',[False]*len(r['lower'])))if not inf];hi=[v for v in r['upper']if v is not None]
  distributions.append(dict(tag=r['tag'],drops_allowed=r['drops_allowed'],lang=r['lang'],kind=r['kind'],noise=r['noise'],n=r['n'],lower_min=min(lo)if lo else None,lower_max=max(lo)if lo else None,infinite_count=sum(r.get('infinite',[])),upper_min=min(hi)if hi else None,upper_max=max(hi)if hi and len(hi)==len(r['lower'])else None,finite_uppers=len(hi)))
 comparisons=[]
 for r in eyes['rows']:
  adm=next(a for a in power['admission']if (a['tag'],a['drops_allowed'])==(r['tag'],r['drops_allowed']));t=adm['frozen_threshold']['threshold']if adm['powered']else None
  if t is None:where='DESCRIPTIVE_ONLY_UNPOWERED'
  elif r['delta_upper']is not None and r['delta_upper']<=t:where='COMMUTING_SIDE_OF_FROZEN_THRESHOLD'
  elif r['delta_lower']>t:where='FREE_SIDE_OF_FROZEN_THRESHOLD'
  else:where='UNRESOLVED_INTERVAL'
  free=[x for x in distributions if (x['tag'],x['drops_allowed'],x['kind'],x['noise'])==(r['tag'],r['drops_allowed'],'free','edited')]
  comparisons.append(dict(tag=r['tag'],drops_allowed=r['drops_allowed'],c_close=r['c_close'],c_comm_lower=r['c_comm']['lower'],c_comm_upper=r['c_comm']['upper'],delta_lower=r['delta_lower'],delta_upper=r['delta_upper'],infinite=r['c_comm'].get('infinite',False),status=r['c_comm']['status'],b=r['c_comm'].get('extensions',{}).get('b',{}).get('status'),c=r['c_comm'].get('extensions',{}).get('c',{}).get('status'),threshold=t,comparison=where,free_plant_lower_band=[min((x['lower_min']for x in free if x['lower_min']is not None),default=None),max((x['lower_max']for x in free if x['lower_max']is not None),default=None)]))
 checks={n:read(R/(n+'.json'))for n in ('CORRECTNESS_SAT','REPLAY_CLOSE','REPLAY_COMM','DEADLINE_CONTROLS','NATIVE_ENCODE_CONTROLS','FIXED_BACKGROUND_CONTROLS','PLANT_VALIDATION')}
 assert all(v['all_passed']for v in checks.values())
 deps={p:importlib.metadata.version(p)for p in ('ortools','python-sat')}
 out=dict(eye_prices=comparisons,plant_distributions=distributions,power=power['admission'],pilot_packets=240,physical_characters=246480,correctness=dict(exhaustive_tiny_instances=20,edit_subsets=1280,optimisations=80,full_size_oracle_comparisons=60,closure_supports=checks['REPLAY_CLOSE']['unique_supported_cuts'],commutation_supports=checks['REPLAY_COMM']['unique_supported_cuts'],deadline_controls=8,native_encoder_characters=30810,fixed_background_controls=6,plant_pair_certificates=758,plant_positive_extensions=83,plant_infinite_background_packets=4),source='Pinned1252 projected English/Finnish A27 prose; final S3 seed1257260000, U seed1257760000; target edited window/physical counts6/13 at exclusive cells.',readable_eye_text=False,eye_decoder_run=False,full_eye_puzzle_key_fit=False,recovery_gate_credit=False,long_job_requested=False,python=sys.version,platform=platform.platform(),dependencies=deps,utc=dt.datetime.now(dt.timezone.utc).isoformat(),charged_awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds())
 dump('SUMMARY',out);print(json.dumps(dict(eye_prices=comparisons,power=out['power']),indent=2));clock('stage4_summary_complete')

def manifest():
 clock('bulk_manifest_before');files=[pin(p,False)for p in sorted(G.rglob('*'))if p.is_file()and not p.is_symlink()];dump('BULK_MANIFEST',dict(files=files,count=len(files),bytes=sum(p['bytes']for p in files),regeneration='REPRODUCE.md; seeds and exact saved outputs authenticated here. All bulk belongs to generated/cr1257 only.'))
 source=[pin(p,False)for p in sorted((ROOT/'scripts').glob('cr1257_*'))if p.is_file()];dump('FINAL_SOURCE_PINS',dict(files=source));clock('bulk_manifest_complete',files=len(files),bytes=sum(p['bytes']for p in files))

def pins():
 p=read(R/'PINS.json')
 for r in p['pins']:assert pin(ROOT/r['path'],False)['sha256']==r['sha256'],('HISTORICAL_PIN_CHANGED',r['path'])
 if (R/'EYE_FINAL.json').exists():
  eye_data=read(R/'EYE_FINAL.json');r=eye_data['input_pin'];assert pin(ROOT/r['path'],False)['sha256']==r['sha256'];t=eye_data['pilot_threshold_pin'];assert pin(ROOT/t['path'],False)['sha256']==t['sha256']
 print('Historical1251/1252 and public Eye input pins preserved.',flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
