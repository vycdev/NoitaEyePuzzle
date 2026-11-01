print('786_EXTRA_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import cipher786 as C,reduce786 as V

def run():
 clock('stage0_additional_before');C.init();checks=[]
 for kind,A,d in [('K0',27,0),('K0',41,0),('IRREG',30,3),('IRREG',41,3),('RAIL',27,3),('RAIL',41,3)]:
  R=list(range(0,2*A,2));S=[(p+1)%83 for p in range(83)];k=dict(kind=kind,read=R,deck=list(range(83)),S=S,actions=[S[:] for _ in range(A)],d=d)
  # Algebraic adapter witnesses exercise all units, delay queues and rotating banks.
  p=[(j*j+7*j)%A for j in range(350)]+list(range(A));ct=C.codec(k,p);assert C.codec(k,ct,True)==p;C.physical(dict(key=k,pt=[p],S=[ct]));assert all(a!=b for a,b in zip(ct,ct[1:]));checks.append(dict(kind=kind,A=A,d=d,units=len(p),roundtrip=True))
 boundaries=[];s=dict(state(),controls_done=True,failed_control=False,complete=True,instrument=True,powered=True);folder=G/'power_boundary';seal(s,folder)
 for n in [1024,2048]:
  for w in range(0,25):
   for l in range(0,25):
    if w+l>n:continue
    rowsa=[dict(trial=786950000+i,index=i,stage='fixture',book=1,language='en',control=False,E=i<w) for i in range(n)]
    rowsb=[dict(trial=786950000+i,index=i,stage='fixture',book=1,language='en',control=False,E=w<=i<w+l) for i in range(n)]
    p=V.pair(rowsa,rowsb,'E');assert math.isclose(p['p'],(sum(math.comb(w+l,j) for j in range(w,w+l+1))/2**(w+l) if w+l else 1.),rel_tol=1e-13,abs_tol=1e-16)
    z=dict(stage='fixture',cells={'K41_WP':dict(n=n,reference_p=p['p'],null_p=p['p'],shape=dict(E8=False),corners=w)})
    label=V.finalize(z,folder);assert label==('WORD_PARTIAL' if p['p']<.002 else 'WORD_NONE')
    boundaries.append([n,w,l,label])
 assert 2**-8>=.002 and 2**-9<.002
 save('POWER_BOUNDARY_CONTROLS.json',dict(status='DONE',n=[1024,2048],exhaustive_w_l_0_24=len(boundaries),rows_hash=digest(boundaries),minimum_favourable_no_losses=9,actual_functions=['pair','finalize'],adapter_witnesses=checks))
 checklist=read(D/'CONTROL_CHECKLIST.json')
 for n in ['encoder','decoder','settling','power_boundary']:checklist['entries'][n]['receipt']='POWER_BOUNDARY_CONTROLS.json'
 save('CONTROL_CHECKLIST.json',checklist);checkpoint('stage0_additional',status='DONE')
if __name__=='__main__':run()
