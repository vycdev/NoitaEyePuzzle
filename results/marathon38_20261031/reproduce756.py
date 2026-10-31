"""Regenerate the756 menu into an empty owned directory; preserve frozen receipts."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study756 import *
d=pathlib.Path(sys.argv[1]).resolve();assert d.is_relative_to(G.resolve())and not d.exists();d.mkdir(parents=True)
arms=load(P/'PROTOCOL.json')['menu_candidates']+BASES
with(d/'sources.jsonl').open('w')as f:
 for t in balanced(756100000,64):f.write(json.dumps(dict(trial=t,stage='menu',machines=arms,null=False,source=strict_source(t)),separators=(',',':'))+'\n')
run_node(P/'worker756.cjs',d/'sources.jsonl',d/'packets.jsonl',600);r=[]
with(d/'rows.jsonl').open('w')as f:
 for p in stream(d/'packets.jsonl'):
  verify(p);z=score(p);r.append(z);f.write(json.dumps(z,separators=(',',':'))+'\n')
validate(r,stage='menu');z=tables(r);assert objsha(z)==objsha(load(P/'MENU_TABLES.json'));assert markdown(z)==(P/'MENU_TABLES.md').read_text();save('MENU_TABLES.json',z,d)
receipt=dict(status='PASS',packets_sha256=sha(d/'packets.jsonl'),rows_sha256=sha(d/'rows.jsonl'),canonical_tables_equal=True,whole_block_resamples=2000,rows=len(r));assert receipt['packets_sha256']==load(P/'MENU_RUN.json')['packets_sha256'];assert receipt['rows_sha256']==load(P/'MENU_RUN.json')['rows_sha256'];save('REPRODUCTION.json',receipt,d);print(json.dumps(receipt),flush=True)
