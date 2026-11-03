"""Read-only job-copy adaptor for the frozen independent964 collector.
No imported module writes into the job copy; output must remain in this clone.
"""
import sys,json,hashlib,importlib.util,argparse
from pathlib import Path
sys.dont_write_bytecode=True
OWN=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--job-root',required=True);ap.add_argument('--output',required=True);a=ap.parse_args();job=Path(a.job_root).expanduser().resolve();d=job/'results/joint_long_964_20261103';freeze=json.loads((d/'CODE_FREEZE.json').read_text());core=OWN/'scripts/jl964_collect.py';assert sha(core)==freeze['files']['scripts/jl964_collect.py']
for name in ['scripts/jlp948_independent.py','scripts/arc_tied_935_check.py']:assert sha(job/name)==freeze['files'][name]
spec=importlib.util.spec_from_file_location('jl964_frozen_external_core',core);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.ROOT=job;m.D=d
result=m.collect(d/'generated');output=Path(a.output);output=output if output.is_absolute()else OWN/output;output=output.resolve();assert output.is_relative_to(OWN/'results/joint_long_964_20261103')
if job!=OWN:assert not output.is_relative_to(job)
output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(dict(passed=result['passed'],cubes=result['cubes'],keys=result['keys'],output=str(output))))
