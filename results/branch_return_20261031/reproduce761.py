print('REPRODUCE761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
# Deterministic replay of sealed rows and eight seeded complete source/key blocks.
# No old clock gate, new experiment, source law, key selection or Eye extraction.
out=pathlib.Path(sys.argv[1]).resolve()if len(sys.argv)>1 else G/'standalone_replay';assert out.resolve().is_relative_to(G.resolve());out.mkdir(parents=True,exist_ok=False)
rows=list(stream(G/'fresh/rows.jsonl'));frame=list(stream(G/'frame_rows.jsonl'));summary,instrument,models,power=stage3_tables(rows,frame);place=eye_placement(rows,models,load(P/'EYE_RECOUNT.json'));verdict=finalizer(rows,place)
values={'FRESH_TABLES.json':summary,'INSTRUMENT.json':instrument,'MODELS.json':models,'POWER.json':power,'TRANSFER_ARITHMETIC.json':transfer_arithmetic(rows+frame),'EYE_PLACEMENT.json':place,'VERDICT.json':verdict}
for name,value in values.items():save(name,value,out);assert objsha(load(out/name))==objsha(load(P/name)),name
low=load(G/'low_keys.json');targets=load(P/'FRESH_VALIDATION.json')['seed_targets'];ts=sorted(set(z['trial']for z in targets));wanted={(z['trial'],z['arm']):z['packet_hash']for z in targets};count=0
with Machine()as M:
 for t in ts:
  b=SOURCE.strict_source(t);strict_check(b['pt']);k=low[b['language']][int(objsha([761000000,'LOW',t]),16)%len(low[b['language']])]['key']
  for p in M.call(dict(source=b,arms=ARMS,low=k)):
   assert objsha(p)==wanted[t,p['arm']];verify(p);count+=1
receipt=dict(status='PASS',tables=list(values),seeded_sources=len(ts),seeded_packets=count,Eye_reextractions=0,actual_unchanged_frozen_code=True)
save('REPRODUCTION.json',receipt,out);print(json.dumps(receipt),flush=True)
