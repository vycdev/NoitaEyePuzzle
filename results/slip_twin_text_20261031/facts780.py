print('780_FACTS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
z=read(D/'MAIN_TABLES.json');rp=read(D/'REPORT_TABLES.json');out={}
for a in PRIMARY:
 g=z['groups'][a+'/all'];out[a]=dict(scalars={f:g['scalar'][f]for f in ['S2','E8','R','J','M','largest','Omega','gaps_total64','b','F_early','F_late','slope']},within_corner={f:g['within_CMm5'][f]for f in ['R','J','M']},Omega_placement=g['Omega_two_sided_placement'],gap_placement=g['gap_total_two_sided_placement'],B15=g['B15'],corners_by_language={l:z['groups'][a+'/'+l]['events']['CMm5']for l in ['en','fi']})
print(canon(dict(primaries=out,comparisons={k:p for k,p in z['comparisons'].items()if k.endswith('/all')},report_n={k:g['n']for k,g in rp['groups'].items()})),flush=True)
save('FINAL_NUMERIC_FACTS.json',dict(primaries=out,report_n={k:g['n']for k,g in rp['groups'].items()}))
