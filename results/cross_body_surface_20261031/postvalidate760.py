print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib,os,ast
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
if(pathlib.Path(__file__).resolve().parent/'HOLD_FOR_S2_REPAIR').exists()and os.environ.get('RUN760_REPAIRED_CONTROLLER')!='1':
 print('DEFERRED_FOR_REPORT_ONLY_S2_REPAIR; no Eye read or scientific change',flush=True);sys.exit(0)
import validate760 as V
# Exact remaining production adapter; successful pre-Eye slow recount is reused.
assert V.load(V.P/'SLOW_VALIDATION.json')['status']=='PASS'
tree=ast.parse((V.P/'validate760.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main')
ix=next(i for i,x in enumerate(fn.body)if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='empty'for t in x.targets))
fn.name='delivery_rebuild';fn.body=ast.parse("t=time.monotonic();clock('postvalidation_before');rows=list(stream(G/'surface_rows.jsonl'))").body+fn.body[ix:]
exec(compile(ast.fix_missing_locations(ast.Module(body=[fn],type_ignores=[])),str(V.P/'validate760.py'),'exec'),V.__dict__);V.delivery_rebuild()
