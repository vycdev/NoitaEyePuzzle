"""Execute a task script and record actual Python import files, including lazy imports."""
import sys,runpy,pathlib,json,hashlib,subprocess,shutil,datetime,time,random,collections,math,itertools,importlib.util,os
p=pathlib.Path('results/tc_repeat_crib_sequenced_20261029'); script=sys.argv[1];sys.argv=sys.argv[1:]
runpy.run_path(script,run_name='__main__')
files={}
for mod in list(sys.modules.values()):
 path=getattr(mod,'__file__',None)
 if path and pathlib.Path(path).is_file():
  path=str(pathlib.Path(path).resolve());files[path]=hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
frozen=p/'RUNTIME_IMPORTS.json'
if frozen.exists():
 allowed=json.loads(frozen.read_text());bad={k:v for k,v in files.items() if allowed.get(k)!=v};assert not bad,('unexpected or changed Python import',bad)
else:
 with (p/'generated'/'rehearsal_imports.jsonl').open('a') as f:f.write(json.dumps(files,sort_keys=True)+'\n')
