#!/usr/bin/env python3
import json,pathlib,sys,time,os
from diagnostic596 import load,authenticate
P=pathlib.Path(os.environ.get('STEP596_WORK',pathlib.Path(__file__).resolve().parent/'generated'))
mode=sys.argv[1];stage='pilot' if mode in ('sample','pilot') else 'main'
trials={582100002,582100000,582100003,582100001}; ids={'QT_K0_2','QT_TC6_2','QT_TC6_3','K0','LF4_TC6'}
t=time.monotonic();group={};rows=0;chars=0
for p,s in load(stage):
    if mode=='sample' and (p['trial'] not in trials or p['id'] not in ids):continue
    group.setdefault(p['trial'],[]).append((p,s))
with (P/(mode+'_input.jsonl')).open('x') as out, (P/(mode+'_baseline.jsonl')).open('x') as bout:
    for trial,entries in sorted(group.items()):
        k0=next(p for p,s in entries if p['id']=='K0')
        for p,s in entries:
            T,z=authenticate(p,s);chars+=sum(map(len,p['pt']));rows+=1
            assert p['source_hash']==k0['source_hash']
            out.write(json.dumps({'p':p,'k0':{'S':k0['S'],'H':k0['H']}},separators=(',',':'))+'\n')
            bout.write(json.dumps({'id':p['id'],'trial':trial,'language':p['language'],'support':z['support'],'conflicts':z['conflicts'],'triangles':z['triangles'],'baseline_ok':True},separators=(',',':'))+'\n')
print(json.dumps({'mode':mode,'groups':len(group),'rows':rows,'characters':chars,'seconds':time.monotonic()-t,'baseline_equal':True}))
