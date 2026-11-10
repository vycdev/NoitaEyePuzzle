"""Lift a displayed window-split pattern to shared physical puncture cells."""
from cr1257_common import *

def lift(atoms,removed,base):
 removed=set(removed);forbidden={tuple(c)for ab in base for c in ab}
 for a,v in enumerate(atoms):
  if a not in removed:forbidden.update(map(tuple,(v['left'],v['right'])))
 chosen=[];todo=set(removed)
 while todo:
  cover=collections.defaultdict(set)
  for a in todo:
   for c in map(tuple,(atoms[a]['left'],atoms[a]['right'])):
    if c not in forbidden:cover[c].add(a)
  if not cover:return dict(status='NO_EXACT_PHYSICAL_LIFT',remaining_window_cells=sorted(todo))
  c=min(cover,key=lambda x:(-len(cover[x]),x));chosen.append(c);todo-=cover[c]
 actual={a for a,v in enumerate(atoms)if any(tuple(c)in chosen for c in (v['left'],v['right']))}
 assert actual==removed and not set(chosen)&{tuple(c)for ab in base for c in ab}
 return dict(status='VERIFIED_UPPER_BOUND_FOR_THIS_PATTERN',physical_punctures=[list(c)for c in sorted(chosen)],count=len(chosen),window_split_units=len(removed),scope='This is a checked physical-cell realization of the displayed window-split pattern. It does not prove the globally minimum physical-edit price or a complete legal puzzle key.')

def run():
 from cr1257_solver import Instance
 clock('physical_cell_lifts_before');ws,c=geometry();rows=[]
 for stage,tag in itertools.product(('close','comm'),('S3','U')):
  p=G/f'eye_final_{tag}_{stage}_False.json'
  if not p.exists():continue
  fit=read(p)
  if 'removed'not in fit:continue
  inst=Instance(eye(),ws[:18 if tag=='S3'else 29],c[tag]['background']);cert=lift(inst.atoms,fit['removed'],inst.base);rows.append(dict(stage=stage,tag=tag,window_status=fit['status'],window_price_lower=fit['lower'],window_price_upper=fit['upper'],**cert))
 dump('CELL_LIFTS',dict(rows=rows));clock('physical_cell_lifts_complete',rows=len(rows))
if __name__=='__main__':run()
