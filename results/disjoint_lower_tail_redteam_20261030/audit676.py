import json,hashlib,pathlib,subprocess,collections as C
from rebuild676 import *
clock('identity_closure_before');inp=json.loads((OLD/'INPUTS.json').read_text());design=json.loads((D/'DESIGN.json').read_text());manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());pinmap={x['path']:x for x in manifest['files']};res={}
for s,d in design.items():
 paths=inp['studies'][s]['files'];sp=next(pathlib.Path(x['path']) for x in paths if x['path'].endswith('/scores.json') or x['path'].endswith('/scores.jsonl'))
 scores=json.loads(sp.read_text()) if sp.suffix=='.json' else [json.loads(x) for x in sp.open() if x.strip()];selected=[x for x in scores if x['id'] in ARMS[s]];index={(x['trial'],x['id']):x for x in selected};qs=list(load_packets(s));assert len(index)==len(selected)==len(qs)==d['expected_carriers']
 for q in qs:
  a=index[q['trial'],q['id']];assert all(q[k]==a[k] for k in ('language','book'));assert q['stage']==('confirmation' if s=='632' else 'main');assert q['language']==q['book']['language'];assert q['control']==q['id'].endswith('_NULL')
 by=C.defaultdict(list)
 for q in qs:by[q['trial']].append(q)
 for t,items in by.items():
  assert {q['id'] for q in items}==set(ARMS[s]);assert len({q['source_hash'] for q in items})==1 and len({json.dumps(q['book'],sort_keys=True) for q in items})==1
 copies=json.loads((G/'replay'/s/'COPIED_CLOSURE.json').read_text());matches=0
 for x in copies:
  historical=str(OLD/'generated'/'replay'/s/'vendor'/x['relative']);expected=pinmap.get(historical);assert expected is not None,(s,x['relative']);assert expected['sha256']==x['sha256'] and expected['bytes']==x['bytes'];matches+=1
 res[s]={'identities':len(index),'score_metadata':'PASS','pair_source_book':'PASS','closure_files_compared_to_652_generated_manifest':matches}
save('IDENTITY_CLOSURE_AUDIT.json',{'status':'PASS','studies':res,'limitations':'Shared source factory/detector definitions; hash checks authenticate exact bytes and do not prove source law correctness.'});clock('identity_closure_checkpoint')
