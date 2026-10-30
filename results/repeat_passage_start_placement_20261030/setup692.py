#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,shutil,hashlib,json,datetime
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; C=G/'closure'; OLD=pathlib.Path('results/repeat_map_delay_tension_20261030'); LANE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/public')
C.mkdir(parents=True,exist_ok=True)
shutil.copytree(OLD/'reused611',C/'reused611',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
shutil.copy2(OLD/'worker661.cjs',C/'worker661.cjs')
shutil.copy2(OLD/'PROTOCOL.json',C/'PROTOCOL.json')
shutil.copytree(LANE,C/'public',dirs_exist_ok=True)
for x in ('tmp','cache'): (G/x).mkdir(exist_ok=True)
files=[]
for p in sorted(C.rglob('*')):
 if p.is_file():
  h=hashlib.sha256(p.read_bytes()).hexdigest();files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=h))
(D/'CLOSURE_MANIFEST.json').write_text(json.dumps(dict(finished=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=files),indent=2)+'\n')
print('owned closure files',len(files))
