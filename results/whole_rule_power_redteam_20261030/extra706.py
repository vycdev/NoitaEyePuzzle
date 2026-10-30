"""Independent compact component and overlap census over retained outcomes."""
import json,collections
from pathlib import Path
import study706 as s
D=Path(__file__).resolve().parent
s.clock('component_census_before')
rows=[json.loads(line) for line in (D/'generated/outcomes.jsonl').read_text().splitlines()];out={}
for scenario in ('planning','negative','stress'):
 r=[x['result'] for x in rows if x['scenario']==scenario];n=len(r);out[scenario]={}
 for arm in s.ARMS:
  key='all:'+arm;parts=r[0]['parts'][key]
  out[scenario][arm]={'components':{p:sum(z['parts'][key][p] for z in r) for p in parts},'verdicts':dict(collections.Counter(z['arms']['all'][arm] for z in r)), 'component_failure_overlap':dict(collections.Counter(','.join(p for p in parts if p not in ('veto','candidate') and not z['parts'][key][p]) or 'none' for z in r)), 'n':n}
 out[scenario]['selection_when_either_candidate']={'either':sum('CANDIDATE' in z['arms']['all'].values() for z in r),'selected':sum(z['verdicts']['all']=='CANDIDATE' for z in r)}
s.save('COMPONENTS.json',out);s.clock('component_census_checkpoint')
