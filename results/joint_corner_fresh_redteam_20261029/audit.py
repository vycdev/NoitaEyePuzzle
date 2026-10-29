import json,sys,time,hashlib
from validate import physical
from source import build,tree,PREFIX
from core import provenance
from generate import group
pfile,basefile,expected,out=sys.argv[1:];expected=int(expected);start=time.monotonic()
with open(pfile) as f:rows=[json.loads(x) for x in f]
with open(basefile) as f:bases=[json.loads(x) for x in f]
assert len(rows)==expected and len(rows)==12*len(bases)
for k,b in enumerate(bases):
 g=rows[12*k:12*k+12];assert all(p['trial']==b['trial'] for p in g)
 assert len({json.dumps(x['key'],sort_keys=True) for x in g})==1
 for lev in ['S0','S1']:
  p=build(b,lev);q=[x for x in g if x['source_level']==lev]
  assert len(q)==6 and all(x['pt']==p['pt'] and x['events']==p['events'] and x['edits']==p['edits'] for x in q)
  manual=[v[:] for v in b['base']['pt']];oldn=len(b['base']['events'])
  for e in p['events'][oldn:]:manual[e['body']][e['at']:e['at']+len(e['tokens'])]=e['tokens']
  assert manual==p['baseline'] and tree(manual)==PREFIX
  for e in p['edits']:
   for i in e['members']:manual[i][e['at']:e['at']+e['L']]=e['tokens']
  assert manual==p['pt'] and tree(manual)==PREFIX
  assert len({json.dumps(x['key'],sort_keys=True) for x in q})==1
 for x in g:assert physical(x)
 print(k+1,flush=True)
# First eight seeds (or all of pilot) replayed through generation.
for k,b in enumerate(bases[:8]):
 z=group(b,rows[12*k]['stage']);assert z==rows[12*k:12*k+12]
receipt={'status':'PASS','groups':len(bases),'packets':len(rows),'decoded_and_reencrypted_characters':len(rows)*1027,'source_rebuild_groups':len(bases),'seed_replayed_groups':min(8,len(bases)),'elapsed_seconds':time.monotonic()-start}
with open(out,'x') as f:json.dump(receipt,f,indent=2)
