#!/usr/bin/env python3
import census as C,json,hashlib
path=C.O/'generated/seed_replay.jsonl';groups=[json.loads(x) for x in path.open()];selected=json.loads((C.O/'SEED_SELECTION.json').read_text())['groups'];assert [{k:g[k] for k in ('stage','language','trial')} for g in groups]==selected
for g in groups:
 originals=[q for q in C.load(g['stage']) if not q['control'] and q['trial']==g['trial']];assert len(originals)==len(g['arms'])
 for a in g['arms']:
  q=next(q for q in originals if q['id']==a['id']);assert g['pt']==q['pt'] and g['book']==q['book'] and g['base_key_hash']==q['base_key_hash'] and a['key_hash']==q['key_hash'] and a['key']==q['key'] and a['S']==q['S'] and a['trace']==q['trace']
receipt=json.loads((C.O/'SEED_REPLAY.json').read_text());assert receipt['seed_replay_sha256']==hashlib.sha256(path.read_bytes()).hexdigest();print('PASS',len(groups),'groups',sum(len(g['arms']) for g in groups),'packets')
