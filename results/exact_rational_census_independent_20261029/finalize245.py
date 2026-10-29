#!/usr/bin/env python3
import json,hashlib,sys,datetime
from pathlib import Path
import census245 as c
import audit245 as a

def sha(p):
 h=hashlib.sha256(); size=0
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 return {'path':str(p),'bytes':size,'sha256':h.hexdigest()}
def seal_config():
 files=[c.ROOT/'census245.py',c.ROOT/'audit245.py',c.ROOT/'finalize245.py',c.ROOT/'reconcile245.py',c.ROOT/'PILOT.json',c.ROOT/'PILOT_AUDIT.json',c.ROOT/'PIN_CHECK.json',c.ALLOW,c.INV,c.WIT,c.BASE/'exact_rational_scalar_census_20261029/CONTRACT.md']
 c.dump(c.ROOT/'CONFIG_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[sha(p) for p in files],'membership':'all input inventory cohort/trial identities; 3200 rows, 19 cohorts','pilot':'first two sorted trial IDs per cohort and five predetermined witnesses','references':{k:c.encode(v) for k,v in c.REF.items()},'thresholds':{k:c.encode(v) for k,v in c.TH.items()},'validation':'direct centered fractions for each row, independent table and physical first-per-cohort plus five witnesses','budget':'3 hours UTC elapsed; conservative 90-minute census plus validation ceiling','footer':'membership exact, final newline, independent table equality before content hashes'})
def check_config():
 seal=json.load(open(c.ROOT/'CONFIG_SEAL.json'))
 for entry in seal['files']:
  if sha(entry['path'])!=entry:raise ValueError('config seal mismatch '+entry['path'])
def seal_output(dest):
 check_config();rows=a.check_file(dest,json.load(open(c.INV)))
 if len(rows)!=3200:raise ValueError('row count')
 c.dump(dest/'OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':len(rows),'cohorts':19,'membership_and_footer':'PASS','files':[sha(dest/'ROWS.jsonl'),sha(dest/'TABLES.json')]})
def verify_output(dest):
 x=json.load(open(dest/'OUTPUT_SEAL.json'))
 for p in x['files']:
  if sha(p['path'])!=p:raise ValueError('output seal mismatch')
 return a.check_file(dest,json.load(open(c.INV)))
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='config':seal_config()
 elif cmd=='check':check_config()
 elif cmd=='output':seal_output(Path(sys.argv[2]))
 elif cmd=='verify':verify_output(Path(sys.argv[2]))
