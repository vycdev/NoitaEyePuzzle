"""Task-local copies of frozen readability and parent-null assets."""
import json,shutil
from cr1197_common import *

ASSETS=BULK/'assets'
def prepare():
    ASSETS.mkdir(exist_ok=True)
    sources=['generated/m104_1193/null_938_943.dylib','generated/mg1189/lm27.npy',
             'generated/mg1189/books/TRAIN11.txt','generated/mg1189/books/TRAIN84.txt']
    rows=[]
    for s in sources:
        src=ROOT/s;dst=ASSETS/src.name;shutil.copyfile(src,dst)
        rows.append(dict(source=pin(src),copy=pin(dst)));assert rows[-1]['source']['sha256']==rows[-1]['copy']['sha256']
    old=json.loads((ROOT/'results/m1gate_1189_20261108/READABILITY1189.json').read_text())
    assert pin(ASSETS/'lm27.npy')['sha256']==old['table']['sha256']
    for x in old['training']:assert pin(ASSETS/Path(x['path']).name)['sha256']==x['sha256']
    dump('ASSETS1197',dict(utc=utc(),copies=rows,readability_rule=old['rule_sha256'],
           code=[pin(ROOT/'scripts'/n) for n in ['efrt959_nulls.py','m62_null_kernel.cpp','m62_null_detect.cpp','fs1076_readability.py','m74g_1014_v3.py']]))
if __name__=='__main__':prepare()
