"""Replay the independent recursive graph control performed before the pilot."""
import json,pathlib,time
import audit,reducer
D=pathlib.Path(__file__).resolve().parent;ps=[json.loads(x) for x in (D/'generated/controls/packets_final.jsonl').read_text().splitlines()];t=time.monotonic()
for p in ps:
 r=reducer.score(p);q=audit.graph(p['S'],p['H']);assert all(r[k]==v for k,v in q.items());assert audit.raw(p['S'])==(r['lag_counts'],r['opportunities'])
(D/'PREFLIGHT_GRAPH.json').write_text(json.dumps({'status':'PASS','packets':len(ps),'seconds':time.monotonic()-t},indent=2)+'\n')
