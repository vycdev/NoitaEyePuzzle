"""Post-seal independent full packet validation and selected structure audit."""
import datetime,hashlib,json
from pathlib import Path
from audit import audit
from study import packet
P=Path(__file__).parent;g=P/'generated';seal=json.loads((P/'OUTPUT_SEAL.json').read_text())
for x in seal['files']:
 raw=(P/x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256']
sel=json.loads((P/'SELECTOR.json').read_text());pack=[json.loads(x) for x in (g/'main/packets.jsonl').read_text().splitlines()];scores=[json.loads(x) for x in (g/'main/scores.jsonl').read_text().splitlines()];bases=[json.loads(x) for x in (g/'main_source.jsonl').read_text().splitlines()]
assert len(pack)==len(scores)==192 and [x['trial'] for x in bases]==sel['main'];lookup={x['trial']:x for x in bases}
for q in pack:assert q['pt']==lookup[q['trial']]['pt'] and q['book']==lookup[q['trial']]['book']
allcheck=audit(pack,scores,False)
idx=set(sel['verification']);subset=[q for q in pack if q['trial'] in idx];subsc=[q for q in scores if q['trial'] in idx];assert len(subset)==len(subsc)==48
selected=audit(subset,subsc,True)
replay=[json.loads(x) for x in (g/'replay8.jsonl').read_text().splitlines()];assert [x['trial'] for x in replay]==sel['verification']
for q in replay:
 assert q==lookup[q['trial']]
 for arm in ('TB3','AC3','DC3'):
  for ctl in (False,True):assert packet(q,arm,ctl)==next(x for x in subset if x['trial']==q['trial'] and x['model']==arm and x['control']==ctl)
(g/'verification_packets.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in subset));(g/'verification_scores.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in subsc))
(P/'VALIDATION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','all':allcheck,'selected':selected,'replayed_source_key_atlas_groups':len(replay)},indent=2)+'\n');print('PASS',json.dumps(allcheck),json.dumps(selected))
