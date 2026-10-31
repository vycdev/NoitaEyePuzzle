print('777_SYNTAX_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,json,hashlib,datetime,time
D=pathlib.Path(__file__).resolve().parent;checks=[]
for p in sorted(D.glob('*.py')):
 data=p.read_bytes();compile(data,str(p),'exec');checks.append(dict(name=p.name,sha256=hashlib.sha256(data).hexdigest(),passed=True))
(D/'SYNTAX.json').write_text(json.dumps(dict(passed=True,files=checks,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),own_cpu_seconds=time.process_time(),scientific_modules_executed=False),sort_keys=True,indent=2)+'\n')
print('777_SYNTAX_PASS',len(checks),time.process_time(),flush=True)
