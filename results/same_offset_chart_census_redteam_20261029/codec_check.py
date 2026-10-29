#!/usr/bin/env python3
import hashlib,importlib.util,json,pathlib,subprocess
import census,codec,precheck
root=pathlib.Path(__file__).resolve().parent
pins=json.loads((precheck.ROOT/'results/same_offset_chart_census_20261029/FINAL_CHECKS.json').read_text())['codec_source_pins']
for p in pins:assert precheck.digest(p['path'])==p['sha256']
spec=importlib.util.spec_from_file_location('producer141',pins[2]['path']);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
chosen=[]
for p in census.records():
 if sum(q['_cohort']==p['_cohort'] for q in chosen)>=2:continue
 for pt,ct in zip(p['pt'],p['S']):
  assert codec.scatter(p['key'],pt)==ct and codec.scatter(p['key'],ct,True)==pt
  if p['_cohort']=='141':assert mod.encode(p['key'],pt)==ct and mod.decode(p['key'],ct)==pt
 chosen.append(p)
r=subprocess.run(['node',str(root/'producer.cjs')],input=''.join(json.dumps(p)+'\n' for p in chosen if p['_cohort']!='141'),text=True,capture_output=True,check=True)
print(json.dumps({'packets':len(chosen),'characters':sum(len(s) for p in chosen for s in p['pt']),'producer_checks':r.stdout.splitlines(),'codec_pins':pins},indent=2))
