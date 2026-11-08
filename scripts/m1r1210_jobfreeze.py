"""Scheduling-only refit; preserve all scientific1206 settings and bytes."""
from m1r1210_common import *
def main():
 clock('stage1_freeze_job');assert disk('stage1_freeze_job');old=read(ROOT/'results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json');f=json.loads(json.dumps(old));relocations=[]
 def relocate(row):
  source=ROOT/row['path'];assert pin(source)==row
  if not row['path'].startswith('generated/bp1206/'):return row
  tail=Path(row['path']).relative_to('generated/bp1206');tail=Path(str(tail).replace('bp1206_solver3','m1r1210_bp_solver3'));dst=G/'basepre'/tail;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dst)
  if os.access(source,os.X_OK):dst.chmod(dst.stat().st_mode|0o100)
  q=pin(dst);assert(q['sha256'],q['bytes'])==(row['sha256'],row['bytes']);relocations.append(dict(original=row,copy=q));return q
 f['pins']=[relocate(p)for p in old['pins']];f['engine']=relocate(old['engine']);f['max_hours']=46;f['order']=['M1_BEATTY17','M1_STERN17','M1_COSTAS19'];ds={d['name']:d for d in old['designs']};f['designs']=[ds[n]for n in f['order']]
 f['Eye']['seeds_by_design']={n:[1206300000+100*old['order'].index(n)+i for i in range(4)]for n in f['order']}
 # This mapping preserves the actual frozen1206 driver's seeds despite reordering.
 for stem in ['models','selector','sources','stat','pilot','engine','engine3','readability','null','parent','gated_packet','standin','common','supervisor']:
  f['pins'].append(pin(ROOT/f'scripts/m1r1210_bp_{stem}.py'))
 f['pins'].append(pin(ROOT/'scripts/m1r1210_job.py'))
 src=read(ROOT/'results/basepre_1206_20261108/SOURCES1206.json')
 for book in src['books']:
  for k in ['raw','body']:
   if k in book and book[k]['path'].startswith('generated/bp1206/'):
    row=book[k];tail=Path(row['path']).relative_to('generated/bp1206');dst=G/'basepre'/tail
    if not dst.exists():dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/row['path'],dst)
    assert pin(dst)['sha256']==row['sha256'];book[k]=pin(dst)
 write(R/'basepre/SOURCES1206.json',src)
 freeze=dict(utc=utc(),original_freeze=pin(ROOT/'results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json'),runtime=f,scheduling_diff=dict(order=dict(before=old['order'],after=f['order']),max_hours=dict(before=old['max_hours'],after=46),workers=1,LONGJOB_WORKERS='Must equal1',reserve_seconds=3600,phase_admission='Full phase allocation before generating plants; every call must fit before cap minus1h',skipped='NOT_RUN_TIME',sequence='Complete qualification,pilot,gate,Eye for each design in frozen order'),artifact_relocations=relocations,decoder_math_inputs_null_law_owner_rule_unchanged=True,Eye_parent_seeds_preserved_from_original_driver=True,fresh_plants_generated=0,Eye_imports=0,adapter_scope='Import names and repository-local artifact paths only; original scientific sources and exact binary remain pinned')
 dump('FREEZE_JOB1210',freeze);checkpoint('stage1 scheduling freeze before fresh plants')
 print('FROZEN JOB 46h,1worker,BEATTY/STERN/COSTAS; zero fresh plants')
if __name__=='__main__':main()
