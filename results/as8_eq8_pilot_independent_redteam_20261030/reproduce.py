#!/usr/bin/env python3
"""Rebuild the sealed, discrepant m=8 census into a new owned directory."""
import json,os,pathlib,subprocess,sys
from reducer import table,prose
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[1];GEN=HERE/'generated';tag=sys.argv[1]
if not tag or not all(c.isalnum() or c in '-_' for c in tag):raise ValueError('simple fresh tag required')
out=GEN/('reproduce_'+tag);out.mkdir(parents=True,exist_ok=False)
trials=['386100000','386100003','386100001','386100004','386100002','386100005','386100009','386100006'];env=os.environ.copy();env.update(EDIT_NAMESPACE='271000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1');py='/Users/vycdev/eyeloop/venv/bin/python'
def run(cmd):subprocess.run(cmd,cwd=ROOT,env=env,check=True)
run(['node','--single-threaded','--v8-pool-size=1',str(HERE/'generate.cjs'),str(out/'raw.json'),*trials]);run([py,str(HERE/'score.py'),str(out/'raw.json'),str(out/'scores.json')]);scores=json.loads((out/'scores.json').read_text())['scores'];tab=table(scores);(out/'table.json').write_text(json.dumps(tab,sort_keys=True,indent=2)+'\n');(out/'prose.md').write_text(prose('SEALED',tab));
for n in ('raw.json','raw.json.IO.json','scores.json','table.json','prose.md'):assert (out/n).read_bytes()==(GEN/'census'/n).read_bytes(),n
run([py,str(HERE/'compare.py'),str(out/'raw.json'),str(out/'scores.json'),'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon23_late_returns_no_reader_20261030',str(ROOT/'results/marathon23_late_returns_no_reader_20261030/GENERATED_MANIFEST.json'),str(out/'comparison.json')]);assert (out/'comparison.json').read_bytes()==(GEN/'comparison.json').read_bytes()
run([py,str(HERE/'diagnose.py'),str(out/'raw.json'),str(out/'scores.json'),str(out/'diagnostic.json')]);assert (out/'diagnostic.json').read_bytes()==(GEN/'diagnostic.json').read_bytes()
run([py,str(HERE/'delivery_report.py'),str(out/'diagnostic.json'),str(out/'delivery.md')]);assert (out/'delivery.md').read_bytes()==(ROOT/'notes/AS8_EQ8_PILOT_INDEPENDENT_REDTEAM_20261030.md').read_bytes()
print('PASS: sealed physical inputs, both counters, support, tables, comparison, diagnosis and delivery reconstructed')
