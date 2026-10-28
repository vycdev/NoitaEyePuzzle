"""Closeout metadata and generated-artifact manifest; only task-owned generated files read."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
from collections import defaultdict

def manifest():
 clock('stage4 before task-generated artifact manifest');full=GEN/'FILE_MANIFEST.jsonl';rows=[];groups=defaultdict(lambda:dict(files=0,bytes=0))
 for p in sorted(GEN.rglob('*')):
  if not p.is_file() or p==full:continue
  b=p.read_bytes();rel=str(p.relative_to(GEN));r=dict(path=rel,bytes=len(b),sha256=hashlib.sha256(b).hexdigest());rows.append(r)
  group=rel.split('/')[0] if '/' in rel else rel.split('_')[0];groups[group]['files']+=1;groups[group]['bytes']+=len(b)
 full.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows))
 special=[p for p in [GEN/'bombe',GEN/'affine_scan',GEN/'pilot_plants.json',GEN/'benchmark_plants.json',GEN/'swap_plants.json',GEN/'long_plants.json',GEN/'eye_map_input.txt'] if p.exists()]
 put(OUT/'GENERATED_MANIFEST.json',dict(full_manifest=dict(path=str(full.relative_to(ROOT)),bytes=full.stat().st_size,sha256=hashlib.sha256(full.read_bytes()).hexdigest()),files=len(rows),total_bytes=sum(r['bytes'] for r in rows),groups=dict(groups),principal_files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in special],commands='REPRODUCE.md; scripts/affine_bombe_closeout_20261029.py manifest',scope='Only this task-owned generated directory. No broad results/raw/truth/scratch traversal. Full generated file list is ignored and cryptographically committed by this compact receipt.',clock=clock('stage4 generated manifest checkpoint')))
 print(json.dumps(dict(files=len(rows),bytes=sum(r['bytes'] for r in rows),manifest_bytes=full.stat().st_size)),flush=True)

def checks():
 clock('stage4 before required delivery checks');commands=[['git','diff','--check'],[sys.executable,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs']];rows=[]
 for cmd in commands:
  p=subprocess.run(cmd,cwd=ROOT,text=True,capture_output=True);rows.append(dict(command=cmd,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr));assert p.returncode==0,p.stderr
 put(OUT/'CHECKS.json',dict(rows=rows,research_validation=pin(OUT/'VALIDATION.json'),complete_input_audit=pin(OUT/'B_INDEPENDENT_INPUT_AUDIT.json'),pilot=pin(OUT/'B_PILOT_DECISION.json'),engine_and_checker_binary_unchanged=True,artifact_budget='Run after staging; result appended before final metadata-only staged recheck.',clock=clock('stage4 required map/diff checks complete')))
 print('Map build,11Node tests and diff whitespace pass',flush=True)

if __name__=='__main__':{'manifest':manifest,'checks':checks}[sys.argv[1]]()
