#!/usr/bin/env python3
import sys,json,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import runner329 as R,measure329 as M
R.clock('post-seal guard diagnosis start');f=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon20_mergeable_decks_20261029/generated/screen_packets.jsonl');manifest=json.loads((R.ROOT/'results/marathon20_mergeable_decks_20261029/GENERATED_MANIFEST.json').read_text());p=next(v for v in manifest['files'] if v['path']==str(f));import hashlib;b=f.read_bytes();assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256'];old={(q['id'],q['trial']):q for q in map(json.loads,b.splitlines())};new=R.load(R.G/'original_packets.jsonl',json.loads((R.P/'FREEZE.json').read_text())['group_ids']);rows=[];examples=[]
for q in new:
 if q['id']!='CG8':continue
 k=q['key'];read=k['read'];witness=next(({'previous_letter':a,'reader_site':r,'prior_reader_site':read[a]} for a,u in enumerate(k['actions']) for r in read if u[r]==read[a]),None);assert witness;examples.append({'trial':q['trial'],**witness});tr,_,_=M.physical(q);prior=old[q['id'],q['trial']]
 for i,row in enumerate(tr):
  spare=next(x for x in range(len(k['deck'])) if x not in read);bank=sum(z['guard'] for z in row);changed=sum(z['guard'] and z['pos'][z['cipher']]==spare for z in row);expected=prior['trace'][i]['guards'];assert changed==expected;rows.append({'trial':q['trial'],'message':i,'bank_guards':bank,'changed_emissions':changed,'historical_guards':expected})
R.write(R.P/'GUARD_DIAGNOSIS.json',{'scope':'Post-seal explanation of all 144 CG8 trace discrepancies; no regrading or alteration of sealed outputs.','bank_guard_events':sum(r['bank_guards'] for r in rows),'changed_emissions':sum(r['changed_emissions'] for r in rows),'historical_trace_matches_changed_emissions':len(rows),'counterexamples_to_universal_inactivity':examples,'per_message':rows});R.clock('guard diagnosis checkpoint');print(json.dumps({'rows':len(rows),'bank_events':sum(r['bank_guards'] for r in rows),'altered_emissions':sum(r['changed_emissions'] for r in rows)}))
