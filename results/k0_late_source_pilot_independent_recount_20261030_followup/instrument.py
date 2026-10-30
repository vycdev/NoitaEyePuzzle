#!/usr/bin/env python3
"""Supplemental post-pilot abstract sensitivity exercise; cannot amend the frozen protocol."""
import importlib.util, json, hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'k0_late_source_pilot_independent_recount_20261030/recount.py'
spec=importlib.util.spec_from_file_location('frozen413',SOURCE);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert m.digest(SOURCE)==m.load(SOURCE.parent/'FREEZE.json')['code']
G=HERE/'generated';G.mkdir(exist_ok=True)
def batch(S,H):
 out=[]
 for trial,language in ((413000001,'en'),(413000002,'fi')):
  for a in m.AR:
   for suffix in ('','_NULL'):
    q=dict(trial=trial,id=a+suffix,language=language,S=S,H=H)
    out.append(m.measure(q))
 return out
def run(label,S,H):
 rows=batch(S,H);path=G/(label+'.jsonl');m.write_rows(path,rows);rows=m.read_rows(path)
 tables=m.summaries(rows);m.save(G/(label+'_tables.json'),tables)
 # Use the frozen comparator on the serialized carrier and then the actual prose renderer.
 producer=[dict(x,triangle_agreements=x['max_support'],triangle_failures=x['conflicts']) for x in rows]
 mismatches=m.compare(rows,producer);comp=dict(verdict=m.verdict(64,mismatches),field_mismatches=len(mismatches),mismatches=mismatches)
 # This artificial batch has sixteen rows, so frozen completeness correctly says INCOMPLETE.
 report=m.prose(comp,tables);(G/(label+'_report.md')).write_text(report)
 return tables['NAT:all'],report
# A visible return moves from lag 8 to 9, preserving the 1..32 denominator.
a=[0,1]+list(range(10,20));b=[0,2]+list(range(30,40));b[9]=a[9]
x,rx=run('lag8',[a,b],[]);b[9]=39;b[10]=a[10]
y,ry=run('lag9',[a,b],[])
assert x['median_S2']==y['median_S2']==1 and x['median_E8']==1 and y['median_E8']==0
assert x['windows'][1]['hits']==2 and y['windows'][1]['hits']==0 and y['windows'][2]['hits']==2 and rx!=ry
# Identical geometries with 26 positions, but 24 versus 25 realized labels.
def triangle(n):
 seq=list(range(n))+[0]*(26-n);S=[seq[:] for _ in range(3)];H=[]
 for i,j in ((0,1),(1,2),(0,2)):
  H.append(dict(i=i,j=j,start=0,end=26,other_start=0,other_end=26,offset=0,arrows=[[k,k] for k in range(n)]))
 return S,H
s,h=triangle(24);u,ru=run('support24',s,h)
s,h=triangle(25);v,rv=run('support25',s,h)
assert u['median_support']==24 and v['median_support']==25 and 'repeated_label_long_overlap' in ru and 'support_at_least_25' in rv and ru!=rv
files=[]
for f in sorted(G.iterdir()):
 b=f.read_bytes();files.append(dict(path=str(f.relative_to(HERE)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
(HERE/'RECEIPT.json').write_text(json.dumps(dict(status='PASS supplemental only',frozen_code=m.digest(SOURCE),lag8=dict(S2=x['median_S2'],E8=x['median_E8']),lag9=dict(S2=y['median_S2'],E8=y['median_E8']),support24=u['median_support'],support25=v['median_support'],files=files),indent=2)+'\n')
print('PASS: serialized synthetic lag 8 to 9 and support 24 to 25 both change frozen numerical prose; original protocol remains incomplete')
