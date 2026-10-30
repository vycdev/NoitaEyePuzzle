import json,hashlib,pathlib,shutil,datetime,time
R=pathlib.Path(__file__).resolve().parents[2];P=pathlib.Path(__file__).resolve().parent;G=P/'generated';M=G/'mirror'
OLD=R/'results/repeat_erased_total_coverage_calibration_20261030'
LANE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7')
def pin(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def copy(src,dst,expected=None):
 v=pin(src)
 if expected:assert all(v[k]==expected[k] for k in v),(src,v,expected)
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);return dict(source=str(src),destination=str(dst.relative_to(R)),**v)
rows=[]
for x in json.loads((OLD/'INPUT_CLOSURE.json').read_text())['files']:
 rel=pathlib.Path(x['path']);src=LANE/'results/repeat_erased_total_coverage_calibration_20261030/generated/mirror'/rel
 if not src.exists():src=R/rel
 rows.append(copy(src,M/rel,x))
for name in ['source.cjs','core.cjs','k0.cjs','tc109.cjs','worker489.cjs','factory498.cjs','detector.cjs']:
 src=OLD/name;rows.append(copy(src,M/'results/repeat_erased_total_coverage_calibration_20261030'/name))
for src,name in [(OLD/'detector.cjs','detector.cjs'),(OLD/'study498b.py','correction498b.py'),(OLD/'rerun/CALIBRATION.json','CORRECTION_CALIBRATION.json'),(OLD/'rerun/MAIN.json','DOSE_CURVE.json'),(R/'results/lf4_core_strength_dose_curve_20261030/encoders.cjs','lf4_tc6.cjs')]:
 rows.append(copy(src,P/name))
(P/'INPUT_PINS.json').write_text(json.dumps(rows,indent=2)+'\n')
(P/'START.json').write_text(json.dumps(dict(start_utc='2026-10-30T05:56:34Z',start_unix=1793339794,hard_seconds=10800,delivery_reserve_seconds=1200,clock='UTC elapsed conservatively charged as awake on never-sleeping Mac',workers=1,trial_namespace=524000000,Eye_read=False),indent=2)+'\n')
print('copied',len(rows),'exact pinned files; no Eye read')
