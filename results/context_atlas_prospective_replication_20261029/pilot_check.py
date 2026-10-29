"""Mechanical gate only: no score selection, threshold or pilot effects."""
import datetime,hashlib,json,time
from pathlib import Path
from audit import audit
P=Path(__file__).parent;g=P/'generated';d=g/'pilot';sel=json.loads((P/'SELECTOR.json').read_text());start=time.monotonic()
pack=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];scores=[json.loads(x) for x in (d/'scores.jsonl').read_text().splitlines()];bases=[json.loads(x) for x in (g/'pilot_source.jsonl').read_text().splitlines()];assert len(pack)==len(scores)==48 and [q['trial'] for q in bases]==sel['pilot']
lookup={x['trial']:x for x in bases}
for q in pack:assert q['pt']==lookup[q['trial']]['pt'] and q['book']==lookup[q['trial']]['book']
result=audit(pack,scores,True)
complete=json.loads((d/'COMPLETE.json').read_text());assert complete['packets']==48
for name,h in complete['sha256'].items():assert hashlib.sha256((d/name).read_bytes()).hexdigest()==h
stage=json.loads((P/'PILOT_STAGE.json').read_text());elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,29,19,2,45,tzinfo=datetime.timezone.utc)).total_seconds();remaining=10800-elapsed
# Four times pilot production, four times pilot full audit, plus a 3x safety factor and 20m delivery reserve.
forecast=3*(4*stage['seconds']+4*(time.monotonic()-start)+300);assert remaining>forecast+1200,(remaining,forecast)
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','mechanical_only':True,'audit':result,'production_seconds':stage['seconds'],'audit_seconds':time.monotonic()-start,'conservative_forecast_seconds':forecast,'remaining_seconds':remaining,'delivery_reserve_seconds':1200}
(P/'PILOT_GATE.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
