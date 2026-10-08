import hashlib,json
from pathlib import Path
root=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
out=root/'results/insertion_unknown_depth_review_v1/attempt_01'
src=root/'results/insertion_unknown_depth_v1/attempt_08'
files=['STARTED.json','EXECUTION.json','CONTROLS.json','RESULT.json','SELECTIONS.json','COMPILE.json']+[f'case_{i:02d}.txt' for i in range(6)]+[f'case_{i:02d}_search.json' for i in range(6)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
script=Path(__file__)
pins={f:sha(src/f) for f in files}
pins['solver.py']=sha(root/'results/fixed_insertion_exact_v2/solver.py')
pins['run.py']=sha(src/'run.py');pins['search.cpp']=sha(src/'search.cpp');pins['search.exe']=sha(src/'search.exe')
(out/'verify.py').write_text(script.read_text(encoding='utf-8'),encoding='utf-8')
record={'purpose':'Schema probe for saved synthetic unknown-depth controls only; do not rerun optimizer','pinned_files':pins,'verifier_sha256':sha(out/'verify.py'),'scope':'attempt_08 and fixed_insertion_exact_v2/solver.py only'}
(out/'STARTED.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
(out/'EXECUTION.json').write_text(json.dumps({'pinned_files':pins,'verifier_sha256':sha(out/'verify.py'),'status':'frozen before control-content reads'},indent=2)+'\n',encoding='utf-8')
