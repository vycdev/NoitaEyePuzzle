print('764_STAGE0',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common764 import *
def main():
 t=time.monotonic();clock('stage0_before');native()
 paths=['results/map_corner_redteam_20261031/'+n for n in ['source759.py','run759.py','stages759.py','decision759.py','core759.cpp','keys759.cjs']]+['results/cross_body_surface_20261031/FROZEN_common760_precohort.py','results/key_selected_return_20261031/boot754.py','results/flat_arm_redteam_20261030/core751.cpp']
 pins={p:sha(ROOT/p)for p in paths};assert sha(ROOT/'results/cross_body_surface_20261031/EYE_CROSS.json')=='7a7cf5fc5b027be8bc0eff6d3b862bd921ca03663b8d8b4bb05ae62040fbed18'
 for z in load(ROOT/'results/map_corner_redteam_20261031/CONSTRUCTOR_PINS.json'):
  p=pathlib.Path(z['path']);p=ROOT/p.relative_to('/Users/vycdev/code/NoitaEyePuzzle-lane2')if str(p).startswith('/Users/vycdev/code/NoitaEyePuzzle-lane2/')else p
  assert sha(p)==z['sha256'],str(p);pins[str(p)]=z['sha256']
 save('PINS.json',dict(files=pins,Eye_receipt_sha256=sha(ROOT/'results/cross_body_surface_20261031/EYE_CROSS.json'),late760_imported=False))
 save('START.json',dict(start=START.isoformat(),deadline=datetime.datetime.fromtimestamp(END,datetime.timezone.utc).isoformat(),delivery_reserve_seconds=1500,namespace=764000000,workers=1,python='/Users/vycdev/eyeloop/venv/bin/python',bootstrap='results/key_selected_return_20261031/boot754.py',awake='UTC elapsed, owner-described never-sleeping Mac'))
 save('REPAIRS.json',dict(preblock_no_value=[],postblock_no_value=[],wrong_value_logic=[],formatting=[],bookkeeping=[]))
 # Eight balanced saved source objects, not new draws.
 regen=[]
 for old in stream(SAVED759/'sources.jsonl'):
  if old['w']!=2:continue
  new=S.generate(old['trial'],old['index'],2);assert digest(new)==digest(old),(old['trial'],set(new)^set(old));regen.append(dict(trial=old['trial'],object_sha256=digest(new)))
  if len(regen)==8:break
 assert len(regen)==8
 old={(r['trial'],r['id']):r for r in stream(SAVED759/'rows.jsonl')};recount=[]
 for p in stream(SAVED759/'packets.jsonl'):
  if p.get('control'):continue
  r=R.score(p['S']);v=old[p['trial'],p['id']]
  for f in r:
   if f in v:assert canon(r[f])==canon(v[f]),(p['trial'],p['id'],f)
  assert r['gates']==R.gates(v)['gates'];recount.append(dict(trial=p['trial'],id=p['id'],row_sha256=digest(r),CM=r['CM']))
  if len(recount)==32:break
 assert len(recount)==32
 oldsurf={(r['stream'],r['trial'],r['id']):r for r in stream(ROOT/'results/cross_body_surface_20261031/generated/surface_rows.jsonl')};sr=[]
 for p in stream(MAP/'packets.jsonl'):
  if p.get('control'):continue
  z=V.surface(p['S'],hits(p['S']));v=oldsurf['MAP',p['trial'],p['id']]
  for f in z:assert canon(z[f])==canon(v[f]),(p['trial'],p['id'],f)
  sr.append(dict(trial=p['trial'],id=p['id'],surface_sha256=digest(z)))
  if len(sr)==8:break
 save('STAGE0_CONTROLS.json',dict(status='PASS',source_objects=regen,CM_rows=recount,surface_blocks=sr,all_CM_gates=True,counter='unedited FROZEN_common760_precohort.surface',generator='unedited source759.generate',scorer='unedited run759.score',null='unedited stages759.null_packet; code pinned here, exercised prepilot',keys='unedited keys759.cjs and dependency pins'))
 names={'counter_CM':'VERDICT','counter_surface':'DESCRIPTIVE','reducer_CM':'VERDICT','reducer_surface':'DESCRIPTIVE','join_parent_hash':'VERDICT','NO_DOUBLE_KILL':'VERDICT','BAND_KILL':'VERDICT','MAP_KILL':'VERDICT','FLOOR_KILL':'VERDICT','GAP_KILL':'VERDICT','label_all_branches':'VERDICT','finalizer':'VERDICT','renderer':'VERDICT','validator_rows':'VERDICT','physical_codec':'VERDICT','BFS_slow':'VERDICT','Lc_slow':'DESCRIPTIVE','seed_replay':'VERDICT','empty_rebuild':'VERDICT','instrument':'VERDICT','power':'VERDICT','Stage1_tables':'DESCRIPTIVE'}
 save('CONTROL_CHECKLIST.json',dict(items={n:dict(role=r,status='DONE'if n in ('counter_CM','counter_surface')else'PENDING',receipt='STAGE0_CONTROLS.json'if n in ('counter_CM','counter_surface')else None)for n,r in names.items()},rule='All applicable consumers DONE with receipts before first Stage5; late/failed descriptive is LATE_DESCRIPTIVE, no verdict effect.'))
 checkpoint('stage0',t,status='PASS',regenerated=8,rows=32,surfaces=8)
if __name__=='__main__':main()
