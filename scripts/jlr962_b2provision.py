"""Verify957 pushed B2 package; copy only pinned public books to962 storage."""
from pathlib import Path
import json,subprocess,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_longrun_962_20261103';G=R/'generated/B2_CACHE';G.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def blob(p):return subprocess.check_output(['git','show','origin/main:'+p])
draft=json.loads(blob('results/a27_eye_run_957_20261103/REQUEST_DRAFT_B2.json'));pins=[]
for path,h in draft['owned_launcher_pins'].items():
 b=blob(path);assert hashlib.sha256(b).hexdigest()==h;pins.append(dict(path=path,sha256=h))
package=blob('results/a27_speed_20261102/PACKAGE_FREEZE_B2.json');assert hashlib.sha256(package).hexdigest()==draft['package_sha256'];fr=json.loads(package)
for path,h in fr['files'].items():
 b=blob(path);assert hashlib.sha256(b).hexdigest()==h
 local=ROOT/path;assert local.exists()and sha(local)==h,('local frozen946 differs',path)
 pins.append(dict(path=path,sha256=h))
assert hashlib.sha256(blob('results/a27_speed_20261102/GATE_CONFIG_B2.json')).hexdigest()==draft['config_sha256']
rows=[];missing=[];clones=[ROOT,ROOT.parent/'NoitaEyePuzzle']+[ROOT.parent/f'NoitaEyePuzzle-lane{k}'for k in range(2,16)]
for row in draft['books']:
 target=G/row['name'];found=None
 for clone in clones:
  for rel in ['results/a27_eye_run_957_20261103/generated/books','results/a27_speed_20261102/generated/books','results/small_key_longjob_20261102/generated/pins/books']:
   p=clone/rel/row['name']
   if p.is_file()and p.stat().st_size==row['bytes']and sha(p)==row['sha256']:found=p;break
  if found:break
 if not found:missing.append(row);continue
 shutil.copyfile(found,target);assert sha(target)==row['sha256'];rows.append(dict(name=row['name'],sha256=sha(target),bytes=target.stat().st_size,read_only_source=str(found)))
(R/'STAGE_G_PINS.json').write_text(json.dumps(dict(label='PASS',pins=pins,package_sha256=draft['package_sha256'],draft_sha256=hashlib.sha256(blob('results/a27_eye_run_957_20261103/REQUEST_DRAFT_B2.json')).hexdigest()),indent=2)+'\n');(R/'STAGE_G_PROVISION.json').write_text(json.dumps(dict(files=rows,missing=missing,only_public_books_and_models=True),indent=2)+'\n');print(json.dumps(dict(pins=len(pins),public_files_found=len(rows),missing=[x['name']for x in missing])))
# Save pushed wrappers only under owned filenames; no957 file is changed.
source=blob('scripts/a27_eye957_slotcommon.py').decode();source=source.replace("os.environ['NOITA_EYE957_SLOT_ROOT']","os.environ['JLR962_B2_ROOT']").replace("ROOT/'results/a27_eye_run_957_20261103/generated'","ROOT/'results/joint_longrun_962_20261103/generated'")
(ROOT/'scripts/jlr962_b2common.py').write_text(source)
(ROOT/'scripts/jlr962_b2v3collect.py').write_bytes(blob('scripts/a27_eye957_v3collect.py'))
