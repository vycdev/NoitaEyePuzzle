from pathlib import Path
import json,datetime
D=Path(__file__).resolve().parent;R=D.parents[1];G=D/'generated'
def cp(src,dst): (D/dst).write_text((R/src).read_text())
s=(R/'results/aligned_ancestry_20261102/common878.py').read_text().replace("2026-11-02T04:25:31+00:00","2026-11-02T06:57:02+00:00").replace('12600','10800').replace('3.5-hour','3-hour').replace('[878,*tags]','[885,*tags]')
s+='\nimport copy,subprocess,statistics\nBOOKPATH=Path("/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json")\n'
(D/'common885.py').write_text(s)
for name in ['law878.py','ancestry878.py','codec878.py','decoder878.py','census878.py','metrics878.py','counter878.py','recount878.py','pipeline878.py','sb878.py']:
 cp('results/aligned_ancestry_20261102/'+name,name)
for name in ['observer881.py','cycles881.cpp'] :cp('results/k0_redteam_dose_20261102/'+name,name)
for name in ['laws879.py','decoder879.py','native879.cpp','keys879.cjs']:cp('results/naming_window_20261102/'+name,name)
for name in ['source878.dylib','observe878.dylib','census878.dylib']:
 p=G/name
 if not p.exists():p.symlink_to(R/'results/aligned_ancestry_20261102/generated'/name)
p=G/'detect881.dylib'
if not p.exists():p.symlink_to(R/'results/k0_redteam_dose_20261102/generated/detect881.dylib')
p=G/'cycles881.dylib'
if not p.exists():p.symlink_to(R/'results/k0_redteam_dose_20261102/generated/cycles881.dylib')
(D/'FRAMES.json').write_text((R/'results/aligned_ancestry_20261102/FRAMES.json').read_text())
(D/'START.json').write_text(json.dumps(dict(start_utc='2026-11-02T06:57:02Z',setup_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),step=885,hard_awake_seconds=10800,workers=2,interruptions_charged=True),indent=2)+'\n')
