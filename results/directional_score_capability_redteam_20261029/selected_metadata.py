#!/usr/bin/env python3
import json,collections,hashlib
from pathlib import Path
b=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029');p=b/'generated'/'selected.jsonl';manifest=json.loads((b/'GENERATED_MANIFEST.json').read_text());pin=next(x for x in manifest['files'] if x['path'].endswith('/selected.jsonl'));d=p.read_bytes();assert len(d)==pin['bytes'] and hashlib.sha256(d).hexdigest()==pin['sha256'];co={'tc_late_onset|confirm|TB3|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original','aux155|O3'}
shapes=collections.Counter();counts=collections.Counter();keys=set()
for line in d.splitlines():
 x=json.loads(line)
 if x.get('cohort') not in co:continue
 shapes[tuple(sorted(x))]+=1;counts[x['cohort']]+=1;keys.add((x['cohort'],x['trial']))
r={'path':str(p),'sha256':hashlib.sha256(d).hexdigest(),'selected':len(keys),'cohort_counts':dict(counts),'field_shapes':[{'fields':list(k),'n':v} for k,v in shapes.items()],'pilot_selection_field_present':any(any('pilot' in f.lower() for f in shape) for shape in shapes)}
(Path(__file__).resolve().parent/'SELECTED_METADATA_AUDIT.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
