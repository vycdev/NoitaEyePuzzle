from common750 import *
a=P/'SCREEN_TABLES.json';b=G/'screen_empty_rebuild/SCREEN_TABLES.json';x=load(a);y=load(b)
print('parsed_JSON_equal',x==y,flush=True);print('raw_JSON_equal',a.read_bytes()==b.read_bytes(),flush=True);print('markdown_equal',(P/'SCREEN_TABLES.md').read_bytes()==(G/'screen_empty_rebuild/SCREEN_TABLES.md').read_bytes(),flush=True)
if x!=y:
 print('differing_root_fields',[k for k in set(x)|set(y) if x.get(k)!=y.get(k)],flush=True)
assert x==y
save('COMPARISON_DIAGNOSIS.json',dict(status='PASS',parsed_JSON_equal=True,raw_JSON_equal=a.read_bytes()==b.read_bytes(),Markdown_equal=(P/'SCREEN_TABLES.md').read_bytes()==(G/'screen_empty_rebuild/SCREEN_TABLES.md').read_bytes(),original=pin(a),rebuilt=pin(b),cause='In-memory integer histogram keys versus JSON string keys change sorted canonical order before JSON round-trip; persisted measurements are identical.'))
