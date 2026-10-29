#!/usr/bin/env python3
"""Regenerate in a new task-local directory. Requires the pinned lane5 input checkout."""
import datetime,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;root=H/'generated';D=root/(sys.argv[1] if len(sys.argv)>1 else 'reproduction')
if D.parent.resolve()!=root.resolve() or D.exists():raise SystemExit('choose a new simple directory name under generated/')
D.mkdir();G=D/'generated';G.mkdir();(G/'tmp').mkdir()
files=['prepare.py','export_named.py','checks.py','enumerate.cpp','prefix.cpp','prefix_aggregate.py','source.py','analyze.py','vector_check.py','finalize.py','run_main.py','complete.py','compare_historical.py','supplement.py','tiny_oracle.py','authenticate.py']
for f in files:shutil.copyfile(H/f,D/f)
# Only the awake-clock epoch is changed; all scientific code stays byte-identical.
now=datetime.datetime.now(datetime.timezone.utc);script=D/'run_main.py';s=script.read_text().replace('2026-10-29T19:28:35+00:00',now.isoformat()).replace('2026-10-29T22:03:35Z',(now+datetime.timedelta(seconds=9300)).isoformat());script.write_text(s)
E=os.environ.copy();E.update(TMPDIR=str(G/'tmp'),PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
def call(*args,check=True):return subprocess.run([str(a) for a in args],env=E,check=check)
P=sys.executable
for name in ('enumerate','prefix'):call('clang++','-O3','-std=c++17',D/f'{name}.cpp','-o',G/name)
call(P,D/'prepare.py');call(P,D/'export_named.py');call(P,D/'tiny_oracle.py');call(P,D/'finalize.py')
S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_scaling_20261029');p=S/'generated/posterior/case197450001.input';m={x['path']:x for x in json.loads((S/'GENERATED_MANIFEST.json').read_text())['files']}['generated/posterior/case197450001.input'];assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'];(G/'pilot.input').write_bytes(p.read_bytes());call(P,D/'checks.py')
call(G/'enumerate',G/'pilot.input',G/'pilot.keys');call(P,D/'analyze.py',G/'pilot.input',G/'pilot.keys',G/'pilot.json');call(P,D/'vector_check.py')
call(G/'prefix','5',G/'prefix5.tsv');call(P,D/'prefix_aggregate.py','5',G/'prefix5.tsv',G/'prefix5.json')
p=call(P,D/'run_main.py',check=False)
if p.returncode and 'IndexError' not in (D/'INCOMPLETE.json').read_text():raise SystemExit('main incomplete for a reason other than frozen label-completion defect')
call(P,D/'complete.py');call(P,D/'compare_historical.py');call(P,D/'supplement.py');call(P,D/'authenticate.py')
print('reproduction complete:',D)
