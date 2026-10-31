print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import pathlib,ast,json
P=pathlib.Path(__file__).resolve().parent
paths=sorted(P.glob('*.py'))
for p in paths:ast.parse(p.read_text(),filename=str(p))
print(json.dumps(dict(status='PASS',parsed_scripts=len(paths))),flush=True)
