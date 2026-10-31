import ast,json,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
files=sorted(D.glob('*.py'))
for p in files:ast.parse(p.read_text(),filename=str(p))
subprocess.run(['node','--single-threaded','--v8-pool-size=1','--check',str(D/'stream755.cjs')],check=True)
(D/'SYNTAX_CHECK.json').write_text(json.dumps({'status':'DONE','python_files':[p.name for p in files],'node':'stream755.cjs','mode':'AST parse and Node syntax check, no scientific execution'},sort_keys=True,indent=2)+'\n')
print('SYNTAX_DONE',len(files))
