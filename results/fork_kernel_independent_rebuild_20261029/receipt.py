import json,hashlib,csv,datetime
from pathlib import Path
R=Path(__file__).resolve().parent;G=R/'generated';orig=R.parent/'fork_relative_source_kernel_20261029';source=json.load(open(orig/'INPUTS.json'))['files'];checks=[]
for x in source:
 p=Path(x['path']);h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1<<20):h.update(b)
 checks.append({'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest(),'matches_260':p.stat().st_size==x['bytes'] and h.hexdigest()==x['sha256']})
for a,b in [(0,4),(1,5),(2,6),(3,6)]:
 files=json.load(open(source[b]['path']))['files'];matches=[x for x in files if x['path'].endswith(Path(source[a]['path']).name)];assert matches and all(x['bytes']==source[a]['bytes'] and x['sha256']==source[a]['sha256'] for x in matches);checks[a]['producer_manifest_matches']=len(matches)
assert all(q['matches_260'] for q in checks)
(R/'INPUT_AUDIT.json').write_text(json.dumps({'status':'PASS','files':checks},indent=2)+'\n')
e=json.load(open(G/'evaluation.json'));a=json.load(open(G/'clean_aggregates.json'))
with (R/'CELLS.csv').open('w',newline='') as f:
 fields=['cell','n','observed_S2','predicted_S2','observed_E8','predicted_E8','S2_pass','E8_pass','both'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
 for cell,v in sorted(a['external'].items(),key=lambda x:int(x[0])):w.writerow({'cell':cell,'n':v['n'],'observed_S2':v['S2']['observed']['median'],'predicted_S2':v['S2']['predicted']['median'],'observed_E8':v['E8']['observed']['median'],'predicted_E8':v['E8']['predicted']['median'],'S2_pass':v['S2_within20'],'E8_pass':v['E8_within05'],'both':v['both']})
(R/'HELDOUT.json').write_text(json.dumps({k:v for k,v in a['heldout_and_train'].items() if k.startswith('heldout')},indent=2,sort_keys=True)+'\n')
(R/'RESULT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verdict':e['verdict'],'S2_pass':e['s2_pass'],'E8_pass':e['e8_pass'],'both_pass':e['both_pass'],'required':22,'physical_packets':e['physical_packets'],'characters':e['characters'],'opportunities':e['opportunities'],'oracle_max_abs':e['oracle_max_abs'],'fit':json.load(open(G/'fit.json')),'calibration_rows':36},indent=2)+'\n')
files=[]
for p in sorted(G.iterdir()):
 if p.is_file():files.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'GENERATED_MANIFEST.json').write_text(json.dumps({'status':'SEALED','files':files,'regeneration':'See report exact commands; outputs are informed synthetic reconstructions.'},indent=2)+'\n')
