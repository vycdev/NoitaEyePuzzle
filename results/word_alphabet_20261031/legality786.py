print('786_LEGALITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
from census786 import trial_for
import cipher786 as C

def run():
 clock('stage2_legality_before');jobs=[dict(trial=trial_for(786030000,i),index=i,sources=[dict(id='WP41',law='BASELINE',V=41)],alphabets=[41]) for i in range(128)];path=node('legality',jobs,'legality128');counts=collections.Counter();orbits=collections.defaultdict(collections.Counter);inner=collections.defaultdict(list);witness=[]
 with (G/'legality_packets.jsonl').open('w') as f:
  for obj in rows(path):
   s=obj['sources']['WP41']
   for machine in ['K0','IRREG_R6_3','R_6_3']:
    k=obj['keys']['41'][machine];A=len(k['read']);assert A==41 and len(set(k['read']))==41
    if machine=='K0':assert all(all(u[p]!=k['read'][a] for p in k['read']) for a,u in enumerate(k['actions']))
    else:assert all(not set(u[p] for p in k['read'])&set(k['read']) for u in k['actions']+[k['S']])
    q=C.packet(s,k,machine,obj['trial'],obj['index'],'legality');assert all(a!=b for ct in q['S'] for a,b in zip(ct,ct[1:]));f.write(canon(q)+'\n');counts[machine]+=1
    parent=list(range(83))
    def root(x):
     while parent[x]!=x:x=parent[x]
     return x
    for u in k['actions']+[k['S']]:
     for x,y in enumerate(u):parent[root(x)]=root(y)
    orbit=sorted(collections.Counter(root(x) for x in range(83)).values());orbits[machine][canon(orbit)]+=1
    inner[machine].append(sum(k.get('core_attempts',[])))
    if obj['index']<2:
     P=[(17*x+31)%83 for x in range(83)];kk=copy.deepcopy(k);kk['deck']=[P[x] for x in k['deck']];assert [C.codec(kk,p) for p in s['pt']]==[[P[c] for c in ct] for ct in q['S']]
     common=[(j*j+3*j)%41 for j in range(48)];a=C.codec(k,[1,2,3,4,5]+common)[5:];b=C.codec(k,[6,7,8,9,10]+common)[5:];settle=0 if machine=='K0' else 3;mapping={};inv={}
     for x,y in zip(a[settle:],b[settle:]):assert mapping.get(x,y)==y and inv.get(y,x)==x;mapping[x]=y;inv[y]=x
     witness.append(dict(machine=machine,trial=q['trial'],fixed_relabelling=True,settle=settle,settled_isomorphism=True))
   if obj['index']%16==0:clock('stage2_legality_chunk',keys=obj['index']+1)
 save('MACHINE_LEGALITY.json',dict(status='DONE',full_size_keys=dict(counts),round_trip='independent labelled-card locations physical786 plus separate encoder and decode',no_key_rejected=True,orbits={k:dict(v) for k,v in orbits.items()},constructor_inner_attempts={k:dict(min=min(v),max=max(v),sum=sum(v)) for k,v in inner.items()},witness=witness,H82=dict(status='NOT_BUILT',h=82,S_h=0,reader=0,required_T_h=82,required_swap=[82,82],failure='A disjoint transposition cannot be a self-swap; every choice of h has the same witness.')))
 checkpoint('stage2_legality',status='DONE',counts=dict(counts))
if __name__=='__main__':run()
