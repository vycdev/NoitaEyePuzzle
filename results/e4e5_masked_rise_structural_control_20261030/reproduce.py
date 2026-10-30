#!/usr/bin/env python3
"""Run after removing only this task's generated directory, from repository root."""
import json,time,subprocess
from pathlib import Path
import screen as m
m.G.mkdir(parents=True,exist_ok=False);m.clock('reproduction controls');m.controls();m.eye();bs=m.books();t=time.monotonic();p=m.generate(m.jobs(bs,8,576000000),'pilot');assert len(p)==16;m.save(m.P/'PILOT.json',{'groups':len(p),'seconds':time.monotonic()-t,'forecast_main_2x_seconds':(time.monotonic()-t)*32,'independent_physical_replay':True});m.save(m.G/'pilot_rows.json',m.compact(p));m.clock('reproduction pilot complete');assert (time.monotonic()-t)*32<9000
r=m.generate(m.jobs(bs,128,576100000),'main');m.save(m.G/'main_rows.json',m.compact(r));m.clock('reproduction main complete');f=m.factory();m.save(m.G/'factory_rows.json',f);a=m.summary(m.compact(r),f);m.save(m.P/'SUMMARY.json',a);m.clock('reproduction summary complete')
js=json.loads((m.G/'main_jobs.json').read_text());chosen=[];seen=set()
for j in js:
 if j['book'] not in seen:chosen.append(j);seen.add(j['book'])
for j in js:
 if len(chosen)==16:break
 if j not in chosen:chosen.append(j)
(m.G/'empty_replay').mkdir();rr=m.compact(m.generate(chosen,'empty_replay/replay'));orig={x['seed']:x for x in m.compact(r)};assert m.canon(rr)==m.canon([orig[x['seed']] for x in rr]);assert m.canon(a)==m.canon(m.summary(json.loads(json.dumps(m.compact(r))),json.loads(json.dumps(f))));m.save(m.P/'REPLAY.json',{'groups':16,'books':sorted(seen),'canonical_json_equal':True,'full_table_rebuild_equal':True,'empty_directory_replay':True});m.clock('reproduction replay complete')
