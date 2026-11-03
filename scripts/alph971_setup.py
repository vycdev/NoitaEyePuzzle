"""Pin step969 without opening an Eye packet; create task-owned runtime copies."""
from pathlib import Path
import hashlib,json,subprocess,shutil,datetime,time
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/alphabet3_971_20261103'; OLD=ROOT/'results/alphabet2_969_20261103'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def main():
 checks=[]
 def check(p,h,source):
  actual=sha(ROOT/p);checks.append(dict(path=p,expected=h,actual=actual,source=source,ok=actual==h))
 hold=read(OLD/'EYE_HOLD_FREEZE.json')
 for key,name in [('coverage_sha256','COVERAGE.json'),('coverage_supplement_sha256','COVERAGE_SUPPLEMENT.json'),('gate_results_sha256','GATE_RESULTS.json'),('source_freshness_sha256','FRESHNESS_FINAL.json')]:check(str((OLD/name).relative_to(ROOT)),hold[key],'EYE_HOLD_FREEZE')
 core=['common.py','campaign.py','gate_source.py','source.py','shortmodel.py','shortnative.py','shortref.py','short.cpp','audit.py','audit.cpp','ring.py','ring.cpp','nulls.py','nullcheck.py','null_kernel.cpp','null_detect.cpp']
 for p in sorted(OLD.glob('GATE_FREEZE_*.json')):
  fr=read(p)
  for n in core:check('scripts/alph969_'+n,fr['files']['scripts/alph969_'+n],p.name)
  for n,h in fr['binaries'].items():check(str((OLD/'generated'/n).relative_to(ROOT)),h,p.name)
  for n in ['source_sha256','source_construction_sha256']:
   check(str((OLD/('SOURCES.json'if n=='source_sha256'else'SOURCE_CONSTRUCTION.json')).relative_to(ROOT)),fr[n],p.name)
 for p,h in read(OLD/'PINS.json')['files'].items():check(p,h,'969/PINS')
 # Tracked receipts and final auxiliary runner are pinned to the committed bytes.
 names=['CELL_STATUS.json','COVERAGE.json','COVERAGE_SUPPLEMENT.json','GATE_RESULTS.json','EYE_HOLD_FREEZE.json','EYE_RUN969.md','FRESHNESS_FINAL.json','PINS.json','CORE_PIN_AUDIT.json','SOURCES.json','SOURCE_FREEZE.json']
 paths=[str((OLD/n).relative_to(ROOT))for n in names]+['scripts/alph969_eye.py']
 paths += [str(p.relative_to(ROOT))for p in sorted(OLD.glob('GATE_RESULT_*.json'))]+[str(p.relative_to(ROOT))for p in sorted(OLD.glob('GATE_SEAL_*.json'))]
 for p in paths:check(p,hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT)).hexdigest(),'HEAD')
 for p in sorted(OLD.glob('GATE_SEAL_*.json')):
  for row in read(p)['rows']:check(row['path'],row['sha256'],p.name)
 pin=read(OLD/'PINS.json')['packet_sha256'];frame=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json')
 assert pin==frame['packet_sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 assert frame['label']=='FRAMING_SOUND' and all(frame['checks'].values())
 assert len(hold['cells'])==23
 for j,row in enumerate(hold['cells']):assert row['null_seeds']==[969900000+4*j+i for i in range(4)]
 write(R/'PINS971.json',dict(label='PASS'if all(c['ok']for c in checks)else'PIN_MISMATCH',checks=checks,framed_sha256=pin,Eye_packet_access=False,held_cells=hold['cells'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 assert all(c['ok']for c in checks),'PIN_MISMATCH: stop all stages'
 for n in ['common.py','gate_source.py','source.py','shortmodel.py','shortnative.py','shortref.py','audit.py','ring.py','nulls.py','nullcheck.py']:
  text=(ROOT/('scripts/alph969_'+n)).read_text().replace('alph969_','alph971_')
  if n=='common.py':
   text=text.replace('alphabet2_969_20261103','alphabet3_971_20261103').replace('2026-11-03T09:19:05+00:00','2026-11-03T10:28:50+00:00').replace('total<=9000','total<=10800').replace('elapsed<12600','elapsed<10800').replace('150 summed machine minutes','180 summed machine minutes').replace('3.5h awake cap','3h awake cap')
  (ROOT/('scripts/alph971_'+n)).write_text(text)
 for sub in ['tmp','cache','books','inputs','answers','outputs']:(R/'generated'/sub).mkdir(parents=True,exist_ok=True)
 for n in ['short969.dylib','audit969.dylib','ring969.dylib','null969.dylib']:shutil.copyfile(OLD/'generated'/n,R/'generated'/n)
 print(json.dumps(dict(label='PASS',checks=len(checks),packet_access=False)))
if __name__=='__main__':main()
