print('790_LAYOUT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common790 import *
clock('scope_before')
z={}
for s,paths in PATHS.items():
 z[s]={}
 for folder in paths:
  z[s][str(folder)]={}
  for n in ['rows.jsonl','packets.jsonl','sources.jsonl']:
   p=folder/n
   if not p.exists():z[s][str(folder)][n]={'MISSING':True};continue
   q=next(rows(p));z[s][str(folder)][n]=dict(bytes=p.stat().st_size,fields=list(q),header={k:v for k,v in q.items()if k not in ['S','pt','key','source','clauses','audit','plan','copied','requested','rejected','edges','uf'] and len(str(v))<180})
print(canon(z),flush=True);save('LAYOUT.json',z)
# Pin exact committed dependency and saved-data index, never any directory scan.
pins=[]
names=['results/fence_rail_parity_20261031/GENERATED_MANIFEST.json','results/fence_rail_parity_20261031/COHORT_COUNTS.json','results/fence_rail_parity_20261031/PINS.json','results/fence_rail_parity_20261031/base782.py','results/fence_rail_parity_20261031/reduce782.py','results/arc_family_20261031/GENERATED_MANIFEST.json','results/arc_family_20261031/MAIN_COMPACT_TABLES.json','results/arc_family_20261031/MAIN_PAIRED.json','results/arc_family_20261031/MAIN_COUNTS_PART0.json','results/arc_family_20261031/MAIN_COUNTS_PART1.json','results/arc_family_20261031/REPRODUCE.md','results/arc_family_20261031/VALIDATION.json','results/arc_family_20261031/adapter787.py','results/floor_multiplicity_20261031/reduce770.py','results/floor_multiplicity_20261031/common770.py','results/floor_multiplicity_20261031/walk770.cpp','results/flat_arm_redteam_20261030/core751.cpp','results/map_corner_redteam_20261031/run759.py','results/solver_portfolio_eye_20261031/watch765.cpp','results/key_selected_return_20261031/boot754.py','notes/FLOOR_MULTIPLICITY_20261031.md','notes/RESTART_ANATOMY_20261031.md','notes/NEAR_COPY_SOURCE_20261031.md','notes/FENCE_RAIL_PARITY_20261031.md','notes/ARC_FAMILY_20261031.md','notes/FAIR_BACK_TEXT_20261031.md']
for n in names:
 p=ROOT/n;pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
loc=[]
for s,p,base in [('782',P782,P782),('787',P787,B787)]:
 manifest=read(p/'GENERATED_MANIFEST.json')['files']
 for folder in PATHS[s]:
  for name in ['rows.jsonl','packets.jsonl','sources.jsonl']:
   f=folder/name;rel=str(f.relative_to(base));entry=next(x for x in manifest if x['path'] in [rel,str(f.relative_to(base.parent.parent))])
   assert f.stat().st_size==entry['bytes'];h=sha(f);assert h==entry['sha256'],str(f)
   loc.append(dict(study=s,path=str(f),bytes=f.stat().st_size,sha256=h,manifest=entry))
save('INPUT_PINS.json',dict(keys=dict(row=['study','stage','id','trial'],trial=['study','trial'],strata=['study','id','book','language'],source=['study','trial','source_hash'],parent=['study','trial','parent_hash==packet_hash']),bulk=loc,committed=pins,scope='Only authorized main primaries and corresponding saved parent nulls. Reports/pilots excluded. Header-only layout discovery preceded this key declaration, no verdict or rate computed.'))
clock('scope_checkpoint',files=len(loc))
