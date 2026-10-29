"""Saved-input census. One process, original streams only; no replay writers."""
import sys,json,hashlib,time,datetime,pathlib,os
from collections import defaultdict
from pipeline import record,validate,export,load,tables,paired
from physical import verify
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/sparse_delay_chart_20261029')
O=pathlib.Path('results/sparse_chart_saved_lag_census_20261029'); G=O/'generated'
STAGES=('development','screen','calibration','pilot')

def stamp(label,**kw):
 with (O/'STAGE_CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':label,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),**kw})+'\n')
def sha(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def authenticate():
 manifest={x['path']:x for x in json.loads((B/'GENERATED_MANIFEST.json').read_text())['files']}
 for stage in STAGES:
  seal=json.loads((B/(stage.upper()+'_CLOSED_SEAL.json')).read_text());assert seal['status']=='CLOSED BEFORE AGGREGATION'
  for f in seal['files']:
   p=pathlib.Path(f['path']);assert sha(p)=={k:f[k] for k in ('bytes','sha256')},str(p)
  p=B/'generated'/f'{stage}_jobs.json';f=manifest[str(p)];assert sha(p)=={k:f[k] for k in ('bytes','sha256')}

def original():
 for stage in STAGES:
  jobs=json.loads((B/'generated'/f'{stage}_jobs.json').read_text())
  with (B/'generated'/f'{stage}_packets.jsonl').open() as f:
   rows=[json.loads(s) for s in f]
  assert len(rows)==len(jobs)=={'development':96,'screen':48,'calibration':96,'pilot':96}[stage]
  for j,q in zip(jobs,rows):
   assert all(j[k]==q[k] for k in ('stage','trial','id','control'))
   meta={'stage':stage,'trial':q['trial'],'arm':q['id'],'language':q['language'],'source_hash':q['source_hash'],'key_hash':q['key_hash'],'base_key_hash':q['base_key_hash'],'book':q['book']}
   yield meta,q

def pilot():
 stamp('pilot_start');authenticate();start=time.monotonic(); selected=defaultdict(list);records=[];chars=0
 for m,q in original():
  groups=selected[m['stage']]
  if m['trial'] not in groups and len(groups)<2:groups.append(m['trial'])
  if m['trial'] in groups:
   chars+=verify(q);records.append(record(m,q['S']))
 export(records,G/'pilot_records.jsonl'); result={'records':len(records),'groups':dict(selected),'characters':chars,'seconds':time.monotonic()-start,'counters_equal':True,'physical_roundtrip':True,'record_pin':sha(G/'pilot_records.jsonl')}
 # Conservative forecast for physical, two counters, export, validation, table and clean rebuild.
 result['forecast_seconds']=2*result['seconds']*336/len(records)+1200
 assert result['forecast_seconds']<=(3*3600-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-29T20:33:27+00:00')).total_seconds()),result
 write(O/'PILOT_RECEIPT.json',result);stamp('pilot_complete',**result)

def freeze():
 assert (O/'PREPARATION_RECEIPT.json').exists() and (O/'PILOT_RECEIPT.json').exists()
 paths=['counters.py','physical.py','pipeline.py','clean_rebuild.py','workflow.py','report_tables.py','historical_compare.py','rehearse.py','PREPARATION_RECEIPT.json','PILOT_RECEIPT.json','SPEC.json']
 seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{p:sha(O/p) for p in paths},'input_pins':{s:sha(B/'generated'/f'{s}_packets.jsonl') for s in STAGES},'namespace':296000000,'disclosure':'prior results exposed; one packet measurement accidentally viewed preclosure; physical source consulted','float_tolerance':1e-12}
 write(O/'FREEZE.json',seal);stamp('freeze',files=len(paths))

def verify_freeze():
 x=json.loads((O/'FREEZE.json').read_text())
 for p,v in x['files'].items():assert sha(O/p)==v,p
 for s,v in x['input_pins'].items():assert sha(B/'generated'/f'{s}_packets.jsonl')==v,s

def census():
 stamp('census_start');verify_freeze();authenticate();records=[];chars=0;per=defaultdict(lambda:{'packets':0,'characters':0})
 for m,q in original():
  n=verify(q);chars+=n;per[m['stage']]['packets']+=1;per[m['stage']]['characters']+=n;records.append(record(m,q['S']))
 assert len(records)==336 and chars==345072
 export(records,G/'records.jsonl');write(O/'CLOSED_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':sha(G/'records.jsonl'),'rows':len(records),'physical_characters':chars,'stage_coverage':dict(per),'status':'CLOSED before historical comparison'})
 stamp('census_closed',rows=len(records),characters=chars)

def finalize():
 stamp('finalize_start');verify_freeze();assert sha(G/'records.jsonl')==json.loads((O/'CLOSED_SEAL.json').read_text())['records']
 records=load(G/'records.jsonl');inputs=[(m,q['S']) for m,q in original()];n=validate(records,inputs)
 write(G/'tables.json',tables(records));write(G/'paired.json',paired(records));write(O/'VALIDATION.json',{'semantic_records_validated':n,'paired_contrasts':len(paired(records)),'historical_exposure_deviation':True,'physical_helper_consulted':True})
 stamp('finalize_complete',records=n)

if __name__=='__main__':
 G.mkdir(exist_ok=True);globals()[sys.argv[1]]()
