"""Fresh replay of complete serialized source/physical/counter/report plus seeds."""
import json,pathlib,subprocess,sys,hashlib
from run_stage import G,HERE,js,py,check
name=sys.argv[1];d=G/name;out=G/(name+'_clean');out.mkdir();ids=json.loads((d/'ids.json').read_text());check(name+' clean replay')
py('source_audit.py',d/'sources.jsonl',out/'account.jsonl');js('physical.cjs',d/'packets.jsonl',out/'physical.jsonl',ids[0],ids[1]);py('measure.py',d/'packets.jsonl',d/'ids.json',out/'measure');py('audit_witness.py',out/'measure/pairs_stream.jsonl',out/'physical.jsonl',d/'ids.json');py('reducer.py',out/'measure/pairs_stream.jsonl',out/'aggregate.json');py('rebuild.py',out/'measure/pairs_direct.jsonl',out/'aggregate.json');py('report.py',out/'aggregate.json',out/'report.md')
for rel in ('account.jsonl','physical.jsonl','measure/pairs_direct.jsonl','measure/pairs_stream.jsonl','aggregate.json','report.md'):
 assert (d/rel).read_bytes()==(out/rel).read_bytes(),rel
(out/'seed_ids.json').write_text(json.dumps(ids[:2]));js('producer.cjs','source',out/'seed_ids.json',out/'seed_source.jsonl');py('source_audit.py',out/'seed_source.jsonl',out/'seed_account.jsonl')
sources=[json.loads(s) for s in open(out/'seed_source.jsonl')];expected=[json.loads(s) for s in open(d/'sources.jsonl') if json.loads(s)['trial'] in ids[:2]];assert sources==expected
(out/'seed_array.json').write_text(json.dumps(sources,separators=(',',':'),ensure_ascii=False));js('producer.cjs','encode',out/'seed_array.json',out/'seed_packets.jsonl')
p=[json.loads(s) for s in open(out/'seed_packets.jsonl')];expected=[json.loads(s) for s in open(d/'packets.jsonl') if json.loads(s)['trial'] in ids[:2]];assert p==expected
(out/'result.json').write_text(json.dumps({'source_rows':len(sources),'packets_regenerated':len(p),'all_serialized_replays_identical':True})+'\n')
