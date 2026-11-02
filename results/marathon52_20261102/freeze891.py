from runtime891 import *
clock('freeze_before');assert read(D/'CONTROLS.json')['passed'];assert read(D/'NULLS.json')['passed']
rows={}
for line in(G/'null_preflight.jsonl').open():
 z=json.loads(line);s=z['source'];rows.setdefault(s['law'],[]).append(dict(depth=depths(s['pt']),forecast=forecast(s['pt']),MAPW=maprow(s)['MAPW']))
ar={law:dict(n=len(v),MAPW=sum(r['MAPW']for r in v),depth4plus=[statistics.mean(sum(r['depth'][b][4:])for r in v)for b in range(5)],forecast={m:dict(S2=statistics.median(sum(r['forecast'][m][:4])for r in v),bins=[statistics.median(r['forecast'][m][b]for r in v)for b in range(5)])for m in ['I_ARC','K_N1']})for law,v in rows.items()}
write(D/'PREPILOT_ARITHMETIC.json',ar)
pins={p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ['.py','.cpp']or p.name in ['PROTOCOL.md','PROPOSALS.md','SELECTION.json','BUDGET.json','NULLS.json']}
native={str(p.relative_to(D)):sha(p)for p in sorted(G.glob('*.dylib'))}
write(D/'FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pins=pins,native=native,preflight_depth_arithmetic=ar,controls_sha=sha(D/'CONTROLS.json'),model='PROTOCOL.md',success_rule='owner-supplied marathon52 labels; no recovery gate',pilot_base=891400000,screen_base=891500000,source_seed_namespace=891,thresholds_moved=False))
checkpoint('freeze_complete',pins=len(pins),selected=read(D/'SELECTION.json')['selected'])
