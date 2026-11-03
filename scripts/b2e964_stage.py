"""Read-only B2 slot collector/provisioning. Never searches an Eye packet."""
from b2e964_own import *
import shutil,argparse
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-joint_longrun_962_20261103');BASE=JOB/'results/joint_longrun_962_20261103/generated/B2_SLOT/gate_B2'
def provision():
 draft=read(ROOT/'results/a27_eye_run_957_20261103/REQUEST_DRAFT_B2.json');rows=[]
 for row in draft['books']:
  p=JOB/'results/joint_longrun_962_20261103/generated/B2_CACHE'/row['name'];dst=G/'books'/row['name'];assert sha(p)==row['sha256']
  if not dst.exists():shutil.copyfile(p,dst)
  assert sha(dst)==row['sha256'];rows.append(dict(name=row['name'],sha256=sha(dst)))
 for name in ['OPENINGS.json','CALIBRATION.json']:
  src=ROOT/'results/a27_speed_20261102'/name;dst=G/name
  if not dst.exists():shutil.copyfile(src,dst)
  assert sha(dst)==sha(src)
 for stem in ['engine','source759']:
  src=BASE.parent/(stem+'.dylib');build=BASE.parent/(stem+'_BUILD.json')
  if src.exists()and build.exists():
   assert sha(src)==read(build)['binary']
   for f in [src,build]:
    dst=G/f.name
    if not dst.exists():shutil.copyfile(f,dst)
    assert sha(dst)==sha(f)
 save(R/'BOOK_PINS.json',dict(passed=True,rows=rows))
 return rows

def status():
 s=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip();result=BASE/'RESULT.json'
 row=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=s,base=str(BASE),complete=result.exists(),label='SLOT_COLLECTED'if result.exists()else'SLOT_STILL_RUNNING')
 if result.exists():row['result_sha256']=sha(result)
 save(R/'SLOT_STATUS.json',row);print(json.dumps(row));return row

def collect():
 checkpoint('stage1_collect_before');tic=time.monotonic();s=status();assert s['complete'],'SLOT_STILL_RUNNING'
 pins=read(ROOT/'results/joint_longrun_962_20261103/STAGE_G_PINS.json')['pins'];owned=read(ROOT/'results/joint_longrun_962_20261103/STAGE_G_FREEZE.json')['owned_files'];rows=[]
 for row in pins+[dict(path=p,sha256=h)for p,h in owned.items()]:
  assert sha(JOB/row['path'])==row['sha256'];rows.append(row)
 for row in read(ROOT/'results/joint_long_964_20261103/PINS.json')['rows']:
  if row['path'].endswith(('a27_eye947_gatecollect.py','a27_eye957_v3collect.py')):
   assert sha(Path(row['path']))==row['actual'];assert sha(JOB/Path(row['path']).relative_to(ROOT))==row['actual']
 save(R/'JOB_COPY_PINS.json',dict(passed=True,rows=rows))
 provision();setup()
 from a27_eye947_gatecollect import collect_job
 z=collect_job('B2',BASE);old=read(BASE/'RESULT.json')
 for field in ['rule','complete','gate_pass','plant_passes','null_passes','grades','manifest_sha256','seal_sha256']:assert z[field]==old[field],('INDEPENDENT_DISAGREEMENT',field)
 # Owner mandatory criteria are re-evaluated rather than trusting labels.
 plants=[r for r in z['grades']if r['kind']=='PLANT'];nulls=[r for r in z['grades']if r['kind']!='PLANT']
 eligible=[r['correct']>=1007 and r['all_keys_reencrypt']and r['equivalence_certified']and r['pass_record']for r in plants]
 passed=z['gate_pass']and len(plants)==4 and sum(eligible)>=3 and len(nulls)==5 and all(r['accepted_keys']==0 and r['all_keys_reencrypt']for r in nulls)
 z.update(label='A27_GATE_PASS'if passed else'GATE_FAILS',slot_label='SLOT_COLLECTED',frozen_result_sha256=sha(BASE/'RESULT.json'),independent_pass=passed,owner_eligible=eligible,v3_sha256=sha(ROOT/'results/a27_speed_20261102/READABILITY_V3.md'),v3_unchanged=True,job_base=str(BASE))
 assert z['v3_sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 save(R/'GATE_VERDICT_B2.json',z);save(R/'FROZEN_SLOT_RESULT_B2.json',old);save(R/'GATE_OUTPUT_SEAL_B2.json',read(BASE/'ALL_OUTPUTS_SEALED.json'))
 # Small frozen manifest only; no gate outputs or answers are mutated/copied.
 save(G/'gate_B2/MANIFEST.json',read(BASE/'MANIFEST.json'))
 charge('B2_independent957_collection',time.monotonic()-tic);checkpoint('stage1_collect_complete',label=z['label']);print(json.dumps(z))
if __name__=='__main__':
 mode=sys.argv[1];{'status':status,'provision':provision,'collect':collect}[mode]()
