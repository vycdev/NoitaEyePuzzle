print('785_AUTHCHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from laws785 import *
rows=read('generated/node_auth.json');out=[]
for row in rows:
 k=row['key'];p=dict(n=row['N'],a=row['A'],k=2 if row['N']==11 else 6,d=3,law=row['law']);key=dict(**p,deck=k['deck'],read=k['read'],B=k['rail'] if row['law']=='R' else k['read'],S=k['S'],actions=k['actions'],pairs=k['tapes']);assert legal(key,p) and encode(key,[row['word']])==[row['ct']] and positions(key,[row['word']])==[row['ct']] and positions(key,[row['ct']],True)==[row['word']];out.append(dict(n=p['n'],a=p['a'],law=p['law'],trial=row['trial'],key_sha=objsha(key),pass_=True))
save('CONSTRUCTOR_AUTHENTICATION.json',dict(rows=out,old_sources_streamed=True,node_flags=['--single-threaded','--v8-pool-size=1'],no_rejections=True))
from cnf_model785 import compiler
try:
 C=compiler('kissat404')(__import__('cnf_model785').direct.Model());C.sync();ok=C.solver.solve();C.solver.delete();save('BACKEND_PROBE.json',dict(kissat404=ok,kind='pysat'))
except Exception as e:save('BACKEND_PROBE.json',dict(kissat404=False,error=repr(e)))
