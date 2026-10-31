import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
from validate750 import bfs_shape
clock('stage0_before');t0=time.monotonic()
save('START.json',dict(utc=START.isoformat(),cap_seconds=14400,delivery_reserve=1500,workers_max=2,python=PY,bootstrap='results/key_selected_return_20261031/boot754.py -I -S -B',namespace=756000000,forbidden_steps=[753,755]))
pins={}
for origin in (O/'CODE_MANIFEST.json',O/'AUTHENTICATION.json',Q/'CODE_MANIFEST.json',Q/'AUTHENTICATION.json'):
 x=load(origin)
 for k in ('files','inherited_files'):
  entries=x.get(k,[])
  if isinstance(entries,dict):entries=[dict(v,path=str((origin.parent/n).relative_to(ROOT)))for n,v in entries.items()]
  for h in entries:
   p=ROOT/h['path'];assert sha(p)==h['sha256'],h['path'];pins[h['path']]=h
save('AUTHENTICATION.json',dict(status='PASS',files=list(pins.values()),boot754_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py'),unedited_imports=['generator750','generator747','K0','R_6_3','FRAME_PRODUCT_c32','scorer750','detector','own_null']))
alljobs=load(Q/'generated/main/jobs.json');ts=list(dict.fromkeys(q['trial']for q in alljobs))[:8];jobs=[q for q in alljobs if q['trial']in ts];d=G/'saved8';d.mkdir(exist_ok=True)
with (d/'sources.jsonl').open('w')as f:
 for q in jobs:f.write(json.dumps(dict(**q,source=S.generate(q['trial'],q['w'],q['placement'])),separators=(',',':'))+'\n')
if not (d/'packets.jsonl').exists():run_node(O/'worker750.cjs',d/'sources.jsonl',d/'packets.jsonl',600)
old={(p['trial'],p['id']):objsha(p)for p in stream(Q/'generated/main/packets.jsonl')if p['trial']in ts}
new={(p['trial'],p['id']):objsha(p)for p in stream(d/'packets.jsonl')};assert old==new
stored={(r['trial'],r['id']):r for r in itertools.islice(stream(Q/'generated/main/rows.jsonl'),32)};audit=[]
for p in itertools.islice(stream(Q/'generated/main/packets.jsonl'),32):
 r=A.score(p);oldrow=stored[p['trial'],p['id']];assert all(v==oldrow[k]for k,v in r.items());assert r['CM']==all(gates(r).values());assert sorted(r['component_sizes'])==bfs_shape(p['H']);audit.append(dict(trial=r['trial'],id=r['id'],CM=r['CM'],gates=gates(r)))
save('SAVED_REPLAY.json',dict(status='PASS',blocks=8,packet_objects=len(new),object_hashes=objsha(sorted((str(k),v)for k,v in new.items())),rows=32,CM_gates=audit))
save('REPAIRS.json',dict(preblock_no_value=['Pin parser extended for the752 dictionary manifest; saved-row comparator excludes752 added gate-audit metadata. Both fixed before Stage0 passed and before new draws.'],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
checkpoint('stage0',t0,status='PASS',pins=len(pins),saved_blocks=8,recounted_rows=32,checklist_due_before_stage5=True)
