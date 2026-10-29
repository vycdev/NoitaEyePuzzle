"""Saved-source preparation; no fresh source IDs."""
import json,hashlib,time
from pathlib import Path
from atlas import Atlas
from measure import direct,stream
p=Path(__file__).parent; saved=[json.loads(x) for x in (p/'generated/saved8.jsonl').read_text().splitlines()]
start=time.monotonic(); results=[]
for base in saved:
    k=base['key']; pos=[0]*83
    for i,c in enumerate(k['deck']):pos[c]=i
    for seq,ct in zip(base['pt'],base['S']):
        loc=pos[:];out=[]
        for a in seq:
            out.append(loc.index(k['read'][a])); u=k['actions'][a];inv=[0]*83
            for i,x in enumerate(u):inv[x]=i
            loc=[inv[x] for x in loc]
        assert out==ct
    s=direct(base['S']);assert all(s[k]==v for k,v in stream(base['S']).items())
    assert s['S2']==base['values']['S2'] and abs(s['b']-base['values']['b'])<1e-9 and abs(s['C6']-base['values']['C6'])<1e-9
    for model in ('AC3','DC3'):
        key={'id':model,'trial':base['trial'],'deck':k['deck'],'read':k['read']};a=Atlas(key); output=[]
        for seq in base['pt']:
            ct,_,_=a.gather(seq);assert a.scatter(seq)==ct and a.scatter(ct,True)==seq
            assert all(x!=y for x,y in zip(ct,ct[1:]));output.append(ct)
        d=direct(output);assert all(d[k]==v for k,v in stream(output).items())
        results.append({'trial':base['trial'],'model':model,'scalars':d})
# Exact injected return shifts, with a matched unmodified copy, on synthetic arrays.
fixtures=0
for q in saved:
    S=q['S'];
    for k in range(4):
        # Construct a single pair with 1 common opening, a divergence, and an early hit
        # moved to a late lag. Other seven bodies have zero shared prefix.
        a=list(range(40));b=[0,82]+[81]*38;b[2]=a[2]
        control=[a,b]+[[50+i]*40 for i in range(7)]
        altered=[x[:] for x in control];altered[1][2]=80
        if k%2==0: altered[1][10]=a[10]
        x,y=direct(control),direct(altered)
        assert x['S2']==1 and y['S2']==(1 if k%2==0 else 0) and x['early']==1 and y['early']==0
        assert all(x[z]==v for z,v in stream(control).items()) and all(y[z]==v for z,v in stream(altered).items())
        fixtures+=1
assert fixtures==32
z={'saved_groups':len(saved),'tb3_replays':len(saved),'atlas_packets':len(results),'direct_stream_agreement':True,'measurement_fixtures':fixtures,'elapsed_seconds':time.monotonic()-start,'results':results}
(p/'PILOT_CODEC_SCALARS.json').write_text(json.dumps(z,indent=2)+'\n'); print(json.dumps({k:v for k,v in z.items() if k!='results'}))
