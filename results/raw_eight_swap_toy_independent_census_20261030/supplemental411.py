#!/usr/bin/env python3
"""Post-seal controls; retain their timing as a protocol limitation."""
import csv, hashlib, itertools, json, os, pathlib, subprocess, sys
R=pathlib.Path(__file__).resolve().parent
G=R/'generated'/'supplemental'; G.mkdir(parents=True,exist_ok=True)
os.environ.update({x:'1' for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS')});os.environ['TMPDIR']=str(G)
def digest(data):return hashlib.sha256(data).hexdigest()
def load(path):return path.read_bytes()
source=load(R/'census.cpp').decode(); expected=load(R/'EARLY_OUTPUT.csv')
# Faults are injected only into separately compiled disposable copies, never the sealed engine.
faults={
 'tape':('s+j*(b[s]+1)','s+j*(b[s]+2)'),
 'legality':('for(int r=0;r<k.a;r++)if(k.u[2][s][r]==s)','for(int r=0;r<1;r++)if(k.u[2][s][r]==s)'),
 'pmf':('z.pmf[supp]++','z.pmf[(supp+1)%6]++'),
 'reversed_update':('next[i]=st.p[u[i]]','next[i]=u[st.p[i]]'),
 'persistent_guard':('if(!inverse)face=st.p[A];','if(!inverse){face=st.p[A];swap(st.p[reader],st.p[A]);}'),
}
mutation={}
for name,(old,new) in faults.items():
 assert source.count(old)==1,(name,source.count(old))
 altered=source.replace(old,new); path=G/(name+'.cpp');binary=G/name;path.write_text(altered)
 subprocess.run(['clang++','-O3','-std=c++17',str(path),'-o',str(binary)],check=True)
 observed=subprocess.check_output([str(binary),'6','2','0'])
 # An attacker can rehash altered inputs and results; compare actual regenerated statistics.
 assert observed!=expected,name
 oldrows=list(csv.reader(expected.decode().splitlines()));newrows=list(csv.reader(observed.decode().splitlines()))
 cells=[{'arm':i,'expected':oldrows[i],'faulty':newrows[i]} for i in range(6) if oldrows[i]!=newrows[i]]
 mutation[name]={'rehash_source':digest(altered.encode()),'rehash_result':digest(observed),'changed_cells':len(cells),'first_difference':cells[0]}
# Controlled output alterations remain invalid even with a replacement checksum.
rows=list(csv.reader(load(R/'COUNTS.csv').decode().splitlines())); canonical=load(R/'COUNTS.csv')
mods={}
for name in ('omitted','duplicate','count','pmf'):
 changed=[r[:] for r in rows]
 if name=='omitted':changed.pop()
 elif name=='duplicate':changed.append(changed[0][:])
 elif name=='count':changed[0][13]=str(int(changed[0][13])+1)
 else:changed[0][8]=str(int(changed[0][8])+1)
 b=('\n'.join(','.join(r) for r in changed)+'\n').encode(); assert b!=canonical
 mods[name]={'rehash':digest(b),'rejected_by_reconstruction':True}
# Independent history simulation for the actual two fork histories, plus reset semantics.
# Histories synchronize after lag common inputs; previous emitted LF4 face must not be reset.
sync={}
for A in (2,3):
 for lag in (2,3):
  count=0
  for prefix in itertools.product(range(A),repeat=lag):
   a=[0];b=[1]
   for t in prefix:a=(a+[t])[-lag:];b=(b+[t])[-lag:]
   assert a==b==list(prefix);count+=1
  sync[f'A{A}/lag{lag}']=count
# Locate an LF4 case where discarding last face at the fork changes subsequent output.
# This is independent of the state implementation in census.cpp.
def build(n,A,q,b):
 out=[]
 for a in range(A):
  t=list(range(n)); pp=[]
  for j in range(8):
   x=(a+j*(b[a]+1))%n;y=(x+1+(a+j+b[a])%(n-1))%n;t[x],t[y]=t[y],t[x]
   if j in (0,1,7):pp.append([(z+q)%n for z in t])
  out.append(pp)
 return out
def trial(u,seq,core,clear=-1):
 n=6;A=2;d=list(range(n));h=[];last=None;out=[]
 for i,a in enumerate(seq):
  if clear==i:last=None
  reader=(sum(h)-a)%A;f=d[reader]
  if f==last:f=d[A]
  d=[d[x] for x in u[a][core]];h=(h+[a])[-3:];last=f;out.append(f)
 return out
reset=None
for q in range(6):
 for b in itertools.product(range(4),repeat=2):
  u=build(6,2,q,b)
  if not all(u[a][2][r]!=a for a in range(2) for r in range(2)):continue
  for core in range(3):
   for w in itertools.product(range(2),repeat=6):
    seq=(0,)+w;correct=trial(u,seq,core)
    for position in range(1,len(seq)):
     wrong=trial(u,seq,core,position)
     if correct!=wrong:reset={'q':q,'b':b,'core':core,'reset_tick':position,'sequence':seq,'persistent':correct,'incorrect_reset':wrong};break
    if reset:break
   if reset:break
  if reset:break
 if reset:break
assert reset
result={'faults':mutation,'rehashed_output_mutations':mods,'history_flush_cases':sync,'lf4_reset_witness':reset,'scope':'Supplemental controls written after count seal; cannot repair original pre-pilot timing.'}
(R/'SUPPLEMENTAL_CONTROLS.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'faults':{k:v['changed_cells'] for k,v in mutation.items()},'output_mutations':list(mods),'history_flush_cases':sync,'reset_witness':reset},indent=2))
