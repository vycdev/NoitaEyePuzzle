print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,ast
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import validate760 as V
# Reuse the actual validation adapter verbatim, stopping before power/finalization.
tree=ast.parse((V.P/'validate760.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main')
ix=next(i for i,x in enumerate(fn.body)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='empty'for t in x.targets))
fn.name='preflight';fn.body=fn.body[:ix]+ast.parse("checkpoint('prevalidation',t,status='PASS',blocks=len(receipts))").body
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(V.P/'validate760.py'),'exec'),V.__dict__);V.preflight()
