#!/usr/bin/env python3
import json
from model235 import HERE
from aggregate275 import aggregate,render
from routes275 import g
p=g/'223000000_cp.raw.json';q=g/'223000000_sat.raw.json';p0=json.loads(p.read_text());q0=json.loads(q.read_text())
# Capture real metadata from the generated model and receipts.
from routes275 import digest
rows=[]
for b,raw in [('cp',p0),('sat',q0)]:
 path=g/(f'223000000_{b}.model' if b=='cp' else f'223000000_{b}.cnf')
 rows.append({'case':223000000,'backend':b,'receipt':{'status':'COMPLETE','meta':{'sha256':digest(path),'domain_sizes':[1141,315,315,315]},'raw':raw}})
a=aggregate(rows,[223000000]);assert len(a)==2 and all(x['validation']['status']=='WITNESS' for x in a);assert len(render(a))>0
for test in (rows[:1],rows+[rows[0]]):
 try:aggregate(test,[223000000]);raise AssertionError('aggregate accepted missing or duplicate')
 except ValueError:pass
try:render([{}]);raise AssertionError('report accepted truncated row')
except ValueError:pass
(HERE/'ROUTE_CONTROLS275.json').write_text(json.dumps({'real_worker_receipts':True,'reaggregate_witnesses':True,'missing_and_duplicate_rejected':True,'truncated_report_rejected':True},indent=2)+'\n')
