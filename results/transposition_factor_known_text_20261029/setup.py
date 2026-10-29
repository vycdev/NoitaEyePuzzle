from common import *
import sys,platform
OLD=R/'results/known_text_cdcl_ablation_20261029';TINY=R/'results/known_text_propagator_rung_20261029'
clock('before Stage1 input authentication and design')
old=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());pins=[]
for i in range(4):
 for name in (f'pilot_{i}.packet.json',f'components_{i}.json'):
  path=OLD/'generated'/name
  pin=next(x for x in old['files'] if x['path']=='generated/'+name)
  assert sha(path)==pin['sha256'] and path.stat().st_size==pin['bytes']
  (G/name).write_bytes(path.read_bytes());pins.append(dict(path=str(path.relative_to(R)),**{k:pin[k] for k in ('sha256','bytes')}))
manifest=json.loads((TINY/'GENERATED_MANIFEST.json').read_text())
for n,A,m in ((5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)):
 for bad in (0,1):
  label=f'tiny_n{n}_a{A}_m{m}_{bad}'
  for suffix in ('.txt','.brute.txt'):
   path=TINY/'generated'/(label+suffix);pin=next(x for x in manifest['files'] if x['path']=='generated/'+label+suffix)
   assert sha(path)==pin['sha256'] and path.stat().st_size==pin['bytes']
   (G/path.name).write_bytes(path.read_bytes());pins.append(dict(path=str(path.relative_to(R)),sha256=pin['sha256'],bytes=pin['bytes']))
save('STAGE0.json',dict(start_utc=START.isoformat(),limit_seconds=LIMIT,inputs=pins,components='Previously exported, authenticated step288 S/readers only. No evaluator or action answers read.',one_worker=True,threads=1,python=sys.version,platform=platform.platform(),nice=os.getpriority(os.PRIO_PROCESS,0),initial_revision=os.popen('git rev-parse HEAD').read().strip()))
clock('checkpoint Stage0 authenticated exact allowed inputs')
from compact import Compact
rows=[]
p=json.loads((G/'pilot_0.packet.json').read_text());fixed=json.loads((G/'components_0.json').read_text())
for enc in ('F1','F2'):
 clock('before Stage1 pre-solve size construction '+enc)
 c=Compact(p,enc,cap=600,fixed=fixed,count_only=True)
 rows.append(c.stats());c.s.delete();save('ENCODING_SIZES.json',dict(before_any_solving=True,N=83,m=8,A=27,known_characters=317,input='same step288 pilot_0, S/readers supplied',cases=rows))
 clock('checkpoint Stage1 size construction '+enc)
assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<2400
save('DESIGN_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),design_sha256=sha(O/'DESIGN.md'),code_sha256=sha(O/'compact.py'),exact_encodings=['F1','F2']))
clock('checkpoint Stage1 design and pre-solve sizes complete')
