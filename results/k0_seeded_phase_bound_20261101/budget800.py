print('800_BUDGET_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
import contextlib,io,runpy
entry('artifact_budget',reserve=False);require_controls()
if len(sys.argv)>1 and sys.argv[1]=='prepare':
    watch=read(G/'delivery.watch.json');assert watch['collected'] and watch['exit']==0
    close=read(D/'WORKER_CLOSEOUT.json');close['watches']['delivery']=watch
    close['delivery_group_collected']=True;write(D/'WORKER_CLOSEOUT.json',close)
    write(D/'FINAL_CODE_PINS.json',dict(hashes={p.name:sha(p) for p in sorted(D.iterdir()) if p.is_file() and p.suffix in ('.py','.cpp','.cjs','.md')},bootstrap_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
    checkpoint('delivery_group_collection_verified',collected=True)
else:
    capture=io.StringIO()
    with contextlib.redirect_stdout(capture):
        try:runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
        except SystemExit as e:assert e.code==0
    output=capture.getvalue();print(output,flush=True);(D/'ARTIFACT_CHECK.txt').write_text(output)
    checkpoint('artifact_budget_complete',passed=True)
