#!/usr/bin/env python3
import json
from pathlib import Path
from diagnostic596 import replay,masks,triangles,fixed_segments,digest
P=Path(__file__).resolve().parent/'generated';out=[]
for name,pos,expected in [('physical_plant',16,'F'),('physical_plant_second',17,'G')]:
    p=json.loads((P/(name+'.json')).read_text()); d='physical_detection_second.json' if name.endswith('second') else 'physical_detection.json'; H=[json.loads((P/d).read_text())['H'][i] for i in (0,2,5)]
    T=[]
    for a,c in zip(p['pt'],p['S']):z,t=replay(p['key'],a);assert z==c;T.append(t)
    ms=[]
    for h in H:
        a,b=h['i'],h['j'];ms.append(masks(p['pt'][a],p['pt'][b],T[a],T[b],3,h['offset'],True))
    F=any(pos in m['F'] for m in ms);G=any(pos in m['G'] for m in ms);assert (F,G)==((True,False) if expected=='F' else (False,True))
    base=triangles(p['S'],H)['support'];f=fixed_segments(p['S'],H,{i:m['F'] for i,m in enumerate(ms)})[0]['support'];g=fixed_segments(p['S'],H,{i:m['G'] for i,m in enumerate(ms)})[0]['support'];assert (base,f,g)==(45,44,42)
    out.append({'packet':name,'characters':sum(map(len,p['pt'])),'coordinate':pos,'signature':expected+'_only','baseline':base,'F_censored':f,'G_censored':g,'ciphertext_hash':digest(p['S'])})
print(json.dumps({'cases':out,'relationship':'second packet is a label conjugate; sensitivity, not independence'},sort_keys=True))
