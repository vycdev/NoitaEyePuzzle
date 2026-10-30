#!/usr/bin/env python3
import json,time,shutil
import run as r
R=r.R;G=r.G
r.clock('physical rebuild start');dest=G/'control_clean_rebuild';shutil.rmtree(dest,ignore_errors=True);dest.mkdir();rows=[]
for n,A,l,seed in [(4,2,4,392000001),(5,2,4,392000002),(6,3,12,392000003)]:
 for mode in ('K0','LF4'):
  p=r.packet(n,A,l,seed,mode,'plant');sets,raw,total=r.o.physical(n,p['cipher'],mode,p['reference'],A);row={'n':n,'A':A,'reader':mode,'keys':total,'levels':{}}
  for level in ('C1','C2'):
   original=G/f'control_{n}_{mode}_{level}';assert p==json.loads((original/'packet.json').read_text());x=r.route(dest/f'{n}_{mode}_{level}',p,level,120,4096);orig=json.loads((original/'output.json').read_text());assert x['status']==orig['status']=='EXHAUSTED' and x['classes']==orig['classes'] and {tuple(s) for s in x['classes']}==sets[level];row['levels'][level]=x['count']
  rows.append(row);print(row,flush=True)
r.dump(R/'CONTROL_REBUILD.json',rows);r.clock('physical rebuild checkpoint')
