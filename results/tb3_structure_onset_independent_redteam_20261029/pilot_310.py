import json, random, time, sys
from pathlib import Path
from inference_310 import FIELDS,inference,controls
from rebuild_310 import sufficient,direct,physical,scan,structure,tiny_controls
D=Path(__file__).parent/'generated'; start=time.monotonic()
assert controls()=='PASS' and tiny_controls()=='PASS'
results=[]
for q in map(json.loads,(D/'main_v2_packets.jsonl').open()):
    if q['id']!='TB3' or sum(r['language']==q['language'] for r in results)>=4:continue
    t=time.monotonic(); x=sufficient(q['S']); assert direct(q['S'])==(x['b'],x['C6']); chars=physical(q)
    windows=scan(q['S']); g=structure(q['S'],windows)
    results.append({'id':[q['trial'],q['source_trial'],q['key_trial']],'language':q['language'],'seconds':time.monotonic()-t,'characters':chars,'windows':len(windows),'closure':g['closure_status'],'certificates':len(g['closure_certificates'])})
    if len(results)==8:break
assert len(results)==8 and all(r['characters']==1027 for r in results)
(D/'rehearsal.json').write_text(json.dumps(results,indent=2)+'\n')
print('rehearsal',json.dumps(results),flush=True)
counts=[[0]*9,[0]*9]; anynull=0
for rep in range(64):
    rng=random.Random(310000000+rep)
    for mode in range(2):
        rows=[]
        for lang,k in [('en',5),('fi',6)]:
            for i in range(128):
                onset=i<k
                row={'language':lang,'onset':onset}
                for f in FIELDS[:6]:row[f]=int(rng.random() < (.95 if onset and mode==0 else .10))
                for f in FIELDS[6:]:row[f]=round(rng.gauss(2 if onset and mode==0 else 0,1),1)
                rows.append(row)
        decisions=inference(rows)
        reject=[decisions[f]['reject'] for f in FIELDS]
        counts[mode]=[a+b for a,b in zip(counts[mode],reject)]
        if mode==1:anynull+=any(reject)
    if rep%8==7:print('power',rep+1,flush=True)
assert min(counts[0])>=58
print(json.dumps({'power':counts,'null_any':anynull,'seconds':time.monotonic()-start}),flush=True)
(D/'pilot_power.json').write_text(json.dumps({'plant_rejections':counts[0],'null_rejections':counts[1],'null_any':anynull,'replicates':64,'namespace':310000000,'seconds':time.monotonic()-start},indent=2)+'\n')
