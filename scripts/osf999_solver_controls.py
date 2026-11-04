from osf999_common import *
from osf999_solver import run,check,ints
from osf999_laws import states
from osf999_power import plant,source
def main():
 tiny=[];lib=C.CDLL(str(G/'solver.dylib'));lib.solve999.argtypes=[C.c_int]*4+[C.c_void_p]*4+[C.c_int]*2+[C.c_uint64,C.c_double]+[C.c_void_p]*3
 for j in range(24):
  rng=random.Random(999060000+j);A=3;r=2;ct=[[rng.randrange(3)for _ in range(18)]];m=dict(id='TINY',kind='mod',r=2,k=1,reset=True);ss=states(ct,m);off=[0,0,3,12,39];lm=[]
  for n in range(1,5):
   for q in range(A**(n-1)):
    z=[rng.random()+.1 for _ in range(A)];lm.extend(math.log(v/sum(z))for v in z)
  def objective(pt):
   total=0
   for row in pt:
    for t in range(len(row)):
     n=min(t+1,4);code=0
     for a in row[t-n+1:t+1]:code=code*A+a
     total+=lm[off[n]+code]
   return total/18
  best=-1e100;count=0
  for p0 in itertools.permutations(range(A)):
   for p1 in itertools.permutations(range(A)):
    text=[[(p0,p1)[s][c]for s,c in zip(ss[0],ct[0])]];best=max(best,objective(text));count+=1
  D=(C.c_int*166)();P=(C.c_int*18)();st=(C.c_double*6)();lma=(C.c_float*len(lm))(*lm)
  rc=lib.solve999(A,r,1,1,ints([18]),ints(ct[0]),ints(ss[0]),lma,4,10000,999061000+j,2,D,P,st);assert rc==1 and abs(st[0]-best)<1e-6,(j,st[0],best)
  assert check(ct,m,A,list(D),[list(P)])['valid'];tiny.append(dict(index=j,enumerated=count,best_exact=best,solver=st[0]))
 supplied=[];mutants=[]
 for A in[27,30]:
  for r in[2,5,8,12]:
   m=dict(id='MOD'+str(r),kind='mod',r=r,k=1,reset=True);src=source(A,999062000+r+A);ct,E=plant(src['plaintext'],m,A,999063000+r+A);D=[-1]*(r*83)
   for s,row in enumerate(E):
    for a,labels in enumerate(row):D[s*83+labels[0]]=a
   z=check(ct,m,A,D,src['plaintext']);assert z['valid'];supplied.append(dict(A=A,r=r,characters=z['characters']))
   if A==27 and r==2:
    d=D[:];used=[i for i,v in enumerate(d[:83])if v>=0];d[used[1]]=d[used[0]];mutants.append(dict(kind='duplicate_row_letter',caught=not check(ct,m,A,d,src['plaintext'])['valid']))
    p=[v[:]for v in src['plaintext']];p[-1][-1]=(p[-1][-1]+1)%A;mutants.append(dict(kind='last_plaintext_character',caught=not check(ct,m,A,D,p)['valid']))
    c=[v[:]for v in ct];c[-1][-1]=(c[-1][-1]+1)%83;mutants.append(dict(kind='last_ciphertext_character',caught=not check(c,m,A,D,src['plaintext'])['valid']))
 assert all(x['caught']for x in mutants)
 write(R/'SOLVER_CONTROLS999.json',dict(label='PASS',tiny_exhaustive=tiny,total_tiny_keys=sum(z['enumerated']for z in tiny),supplied_key=supplied,fault_mutants=mutants,source_sha256=sha(Path(__file__))))
 print(canon(dict(tiny=len(tiny),supplied=len(supplied),mutants=mutants)))
if __name__=='__main__':stage('stage2_controls',main)
