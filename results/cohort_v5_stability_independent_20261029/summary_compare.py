#!/usr/bin/env python3
"""Prepare full-cohort values and compare summary schemas only after output seal."""
import json,sys
from engine import *
from historical_compare import BASE,flatten,hashfile

def full():
 groups=load();r={c:Compiled(groups[c]).score(list(range(len(groups[c])))) for c in COHORTS}
 p=ROOT/'generated/full_cohort.json';p.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps({'cohorts':len(r),'path':str(p)}));return r

def compare():
 if not (ROOT/'OUTPUT_SEAL.json').exists() or not (ROOT/'VALIDATION_SEAL.json').exists():raise ValueError('both output and validation seals required')
 pairs=[('full_cohort',ROOT/'generated/full_cohort.json',BASE/'FULL_COHORT.json'),('tables',ROOT/'VALIDATION_SEAL.json',BASE/'TABLES.json')];report={}
 for name,ours,old in pairs:
  a=flatten(json.loads(ours.read_text()));b=flatten(json.loads(old.read_text()));diff=[]
  for k in sorted(a.keys()|b.keys()):
   if k not in a:diff.append({'path':'/'.join(k),'kind':'historical_only','historical':b[k]})
   elif k not in b:diff.append({'path':'/'.join(k),'kind':'independent_only','ours':a[k]})
   elif a[k]!=b[k] or type(a[k]) is not type(b[k]):diff.append({'path':'/'.join(k),'kind':'different','ours':a[k],'historical':b[k]})
  report[name]={'historical_sha256':hashfile(old),'common_paths':len(a.keys()&b.keys()),'differences':diff}
 (ROOT/'SUMMARY_COMPARISON.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:{'common_paths':v['common_paths'],'differences':len(v['differences'])} for k,v in report.items()}))
if __name__=='__main__':
 if sys.argv[1]=='prepare':full()
 elif sys.argv[1]=='compare':compare()
 else:raise ValueError(sys.argv[1])
