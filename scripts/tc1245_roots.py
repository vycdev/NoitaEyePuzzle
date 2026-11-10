"""Authorized structural literal-copy roots; never fits a puzzle key."""
from tc1245_common import *
from collections import deque
import heapq
from threading import Timer
from ortools.sat.python import cp_model
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from pysat.formula import IDPool
W=[]
defs('scripts/tk1231_completion.py',{'CaseCap','remaining','completion'},globals())
defs('scripts/tk1231_closure.py',{'runs','audit','hitting','solve','observations'},globals())
def root_windows():
 d=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json');ws=[dict(i=w['left'][0],start=w['left'][1],j=w['right'][0],other_start=w['right'][1],length=w['length']) for w in d['windows']]
 # Long prefixes are grouped so all their shared equal actions transport.
 es=[(tuple(a),tuple(b)) for a,b in d['opening']+d['mask']]
 for a,b in es:ws.append(dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1,protected=True))
 return ws
def main():
 clock('stage1_roots_begin');tick=time.monotonic();ws=root_windows();pool=sorted({(w['j'],w['other_start']+t) for w in ws if not w.get('protected') for t in range(w['length'])});rows=[]
 pins=read(ROOT/'results/cleanroom_1242_20261110/PINS1242.json')
 # These exact ciphertext-only cache copies were authenticated by1242 against1230.
 allowed={}
 for label in ['Eye']+['parent'+str(i) for i in range(8)]:
  meta=next(x for x in pins['raw'] if x['label']==label);p=ROOT/meta['local'];assert p.exists(),str(p);pp=pin(p);assert pp['bytes']==meta['bytes'] and pp['sha256']==meta['sha256'];allowed[label]=pp
 dump('ROOT_INPUTS1245',dict(utc=utc(),inputs=allowed,authorization='Task Stage1 expressly permits structural literal-copy root on Eye/eight1230parents; no fitted TC actions or naming.'))
 for label,pin0 in allowed.items():
  clock('root_'+label);p=ROOT/pin0['path'];assert pin(p)==pin0;d=read(p);ct=d['ct'] if 'ct' in d else d['ciphertext'];assert list(map(len,ct))==L
  obs=observations(ct,ws);literal=audit(obs,windows=ws);left=min(75,1200-(time.monotonic()-tick));assert left>0
  r=solve(obs,pool,left,windows=ws);tag='ROOT_'+label+'1245';write(G/f'outputs/{tag}.json',r)
  row=dict(label=label,literal_status=literal['status'],minimum=r['k_min'],lower=r['lower'],upper=r['upper'],status=r['status'],released_cells=r['V'],seconds=r['seconds'],output=pin(G/f'outputs/{tag}.json'),literal_certificate=literal.get('certificate'));rows.append(row);dump('ROOT_PROGRESS1245',dict(utc=utc(),rows=rows));print(label,row['literal_status'],row['status'],row['lower'],row['upper'],round(row['seconds'],3),flush=True)
 dump('DISCOVERY_ROOT1245',dict(utc=utc(),rows=rows,seconds=time.monotonic()-tick,root_scope='Exact completion of copied-word chart-transport relaxation; a contradiction excludes the literal-copy source premise under TC. A repaired chart witness is only a necessary relaxation, not a full TC key.',selection='Use original1231retained16windows/two releases for baseline. If discovery minimum proved, its repaired25window contract also receives a fresh K pilot.',windows=ws))
 checkpoint('Stage1 discovery literal roots')
if __name__=='__main__':main()
