#!/usr/bin/env python3
"""Compare historical receipts only after the new closed table is sealed."""
import datetime,hashlib,json
from pathlib import Path
from model235 import HERE
old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/stalled_wrong_class_existence_20261029');new=json.loads((HERE/'CENSUS275.json').read_text());seal=json.loads((HERE/'SEAL275.json').read_text());assert hashlib.sha256((HERE/'generated/closed_case_table.json').read_bytes()).hexdigest()==seal['closed_table_sha256'];historical=json.loads((old/'CENSUS.json').read_text());supp=json.loads((old/'SUPPLEMENTAL_PROOF.json').read_text());ids=[223001000,223001001,223001002,223001003];past={x['case']:x['validation']['status'] for x in historical['results'] if x['case'] in ids};assert past=={i:'UNKNOWN' for i in ids};assert supp['case']==223000002 and supp['status']=='CERTIFIED_ZERO';rows=[]
for i in ids:
 now=[x for x in new['rows'] if x['case']==i];assert len(now)==2;rows.append({'case':i,'step235':past[i],'step275':{x['backend']:x['validation']['status'] for x in now}})
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seal_sha256':hashlib.sha256((HERE/'SEAL275.json').read_bytes()).hexdigest(),'historical_file_sha256':{name:hashlib.sha256((old/name).read_bytes()).hexdigest() for name in ('CENSUS.json','SUPPLEMENTAL_PROOF.json')},'cases':rows,'a4_zero_supplement':{'case':223000002,'status':supp['status'],'checker_seconds':supp['check_seconds']},'a4_original_status':'UNSAT_UNVERIFIED; supplemental checked proof certifies zero'};(HERE/'HISTORICAL_COMPARISON275.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print('Historical comparison complete after sealing.')
