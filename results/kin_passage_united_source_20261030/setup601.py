import pathlib,json,hashlib,shutil,datetime
P=pathlib.Path(__file__).resolve().parent
D=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/kin_pair_source_law_20261030')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(P/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
files=['PROTOCOL.json','DIAL.json','LAYOUT.json','PLACEMENT_AUDIT.json','FACTORY_PINS.json','REPRODUCE.md','generate581.cjs','encoders581.cjs','graph581.py','closures581.cpp','counters581.py']
pins=[]
for n in files:
 p=D/n;pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
 if n.endswith('.json'):shutil.copyfile(p,P/('DEPENDENCY_'+n))
 else:shutil.copyfile(p,P/('archived_'+n))
factory=P/'generated/factory'
for x in json.loads((D/'FACTORY_PINS.json').read_text())['files']:
 src=D/'generated/factory'/x['path'];assert src.stat().st_size==x['bytes'] and sha(src)==x['sha256'],src
 dest=factory/x['path'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
shutil.copyfile(D/'LAYOUT.json',P/'LAYOUT.json')
save('INPUT_PINS.json',dict(completed_dependency=str(D),files=pins,factory='DEPENDENCY_FACTORY_PINS.json',allowed_archived_packet=str(D/'generated/main/raw.jsonl'),scope='Named completed dependencies only; no raw Eye/projection/historical detector reads. IDEAS/map exact KIN terms checked locally and lane3; no matching folded entry. L=2 frozen, no calibration.'))
# Initial setup only: never reset an existing research clock.
clock_path=P/'CLOCK.jsonl'
if not clock_path.exists():clock_path.write_text(json.dumps(dict(stage='start',utc='2026-10-30T08:45:35+00:00',elapsed_awake_seconds=0))+'\n')
