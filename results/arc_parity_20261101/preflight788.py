print('788_PREFLIGHT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common788 import *
out=[]
for p in sorted(D.glob('*.py')):compile(p.read_bytes(),str(p),'exec');out.append(dict(path=p.name,sha256=filehash(p)))
with(G/'syntax.log').open('wb')as f:rc=subprocess.run([str(G/'watch788'),'syntax','90',str(D/'nodeexec788.py'),str(D/'syntax788.cjs')],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
assert rc==0,(G/'syntax.log').read_text();write(D/'CODE_PREFLIGHT.json',dict(python=out,JS=True,log=(G/'syntax.log').read_text()));checkpoint('code_preflight')
