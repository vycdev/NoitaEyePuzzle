"""Regenerate deterministic cohorts into a fresh ignored task-local directory.

This is an administrative runner. It resets only output paths and the replay
clock, not scientific definitions, random seeds, sources, law or sample sizes.
"""
import sys,datetime,shutil
from pathlib import Path
import common876 as c
original=c.D
target=Path(sys.argv[1]).resolve()if len(sys.argv)>1 else c.G/'regeneration'
assert c.G.resolve()in target.parents,'reproduction must stay under this task generated/'
assert not target.exists(),'preserve all previous regeneration outputs'
target.mkdir(parents=True);(target/'generated/tmp').mkdir(parents=True);(target/'generated/cache').mkdir()
for name in ['PROTOCOL.json','PROTOCOL_PIN.json']:
 shutil.copy2(original/name,target/name)
c.D=target;c.G=target/'generated';c.START=datetime.datetime.now(datetime.timezone.utc)
(c.G/'native876.dylib').symlink_to(original/'generated/native876.dylib')
import study876 as study
study.controls()
for stage in ['pilot','main']:
 for screen in ['A','B']:study.run(screen,stage)
canonical_original=c.canon
study.canon=lambda x:canonical_original(c.json.loads(c.json.dumps(x,allow_nan=False)))
study.validate()
for stage in ['PILOT','MAIN']:
 for screen in ['A','B']:
  assert c.read(target/(stage+'_'+screen+'.json'))==c.read(original/(stage+'_'+screen+'.json'))
print('All four deterministic report objects equal historical outputs.',flush=True)
