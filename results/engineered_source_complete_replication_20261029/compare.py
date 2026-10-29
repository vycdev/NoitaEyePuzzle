"""Read named historical results only after a fresh main output seal."""
import hashlib,json,pathlib,sys
R=pathlib.Path(__file__).parent
D=pathlib.Path(sys.argv[1])
seal=json.loads((D/'OUTPUT_SEAL.json').read_text());assert seal['stage']=='main' and seal['status']=='SEALED'
for file in seal['files']:
 p=D/file['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==file['sha256']
paths=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/PILOT.json'),pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/PILOT_CASES.csv')]
for p in paths:assert p.exists()
a=json.loads(paths[0].read_text())
(D/'HISTORICAL_ACCESS.json').write_text(json.dumps(dict(after_seal=True,files=[dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in paths],historical_top_level_keys=list(a),note='descriptive comparison only; independent draws share empirical library and informed producer exposure'),indent=2)+'\n')
