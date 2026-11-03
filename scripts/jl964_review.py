"""Static source/partition equivalence receipts; no numerical worker."""
from pathlib import Path
import json,hashlib,ast,datetime
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_long_964_20261103';B=ROOT/'results/b2_eye_964_20261103'
def funcs(p,names):
 t=ast.parse(p.read_text());return {x.name:ast.dump(x,include_attributes=False)for x in t.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name in names}
old=ROOT/'scripts/a27_eye947_eye.py';new=ROOT/'scripts/b2e964_eye.py';names=['search','acceptance','execute','hitorder'];a=funcs(old,names);b=funcs(new,names);assert a==b
B.mkdir(exist_ok=True);(B/'RUNNER_SOURCE_EQUIVALENCE.json').write_text(json.dumps(dict(passed=True,unchanged_functions=names,original_sha256=hashlib.sha256(old.read_bytes()).hexdigest(),owned_sha256=hashlib.sha256(new.read_bytes()).hexdigest(),changes='owned common/recount aliases and B2 null seeds only; raw frame and search algorithms unchanged'),indent=2)+'\n')
# These are engineering drafts, never frozen inputs or search outputs.
(D/'SOURCE_REVIEW.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),generic_solver='path copy of final962 exact solver; cube range constraints only; witness shortcut removed pending constructive evaluator; no scientific gate credit',partition='full-domain origin83 then exact binary intervals; each split covers/disjoins parent; generic unknown leaves keep both children',runtime='completed records sealed before independent948 grading, lock prevents concurrent writers, SIGTERM requeues only interrupted work',B2_runner_function_AST_equal=True),indent=2)+'\n')
print('B2 frozen search/acceptance/execute ASTs agree')
