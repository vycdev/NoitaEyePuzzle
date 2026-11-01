print('786_SYNTAX_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import ast,pathlib,json,datetime
D=pathlib.Path(__file__).resolve().parent
files=sorted(D.glob('*.py'))
for p in files:ast.parse(p.read_text(),filename=str(p))
(D/'SYNTAX_CHECK.json').write_text(json.dumps(dict(passed=True,python_files=len(files),files=[p.name for p in files],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),sort_keys=True,indent=2)+'\n')
print('786_SYNTAX_PASS',len(files),flush=True)
