"""Exact successor-table consumer; compiled child replaces the Python process."""
from zs1167_common import *
def bank(n=83,A=27):return [3*a%n for a in range(A)]
def draw(seed,model='M1',n=83,A=27):
 r=random.Random(seed);sigma=list(range(n));r.shuffle(sigma);B=bank(n,A) if model=='M1' else r.sample(range(n),A)
 e=[r.choice([v for v in range(n) if -v%n not in B]) for _ in range(A)]
 return dict(n=n,A=A,reset=sigma,bank=B,shifts=[(e[a]+B[a])%n for a in range(A)],model=model)
def emit(key,pt):
 n=key['n'];B=key.get('bank',bank(n,key['A']));assert len(set(B))==key['A'];assert sorted(key['reset'])==list(range(n));out=[]
 for a,d in enumerate(key['shifts']):assert (B[a]-d)%n not in B
 for row in pt:
  s=0;body=[]
  for a in row:body.append(key['reset'][(s+B[a])%n]);s=(s+key['shifts'][a])%n
  out.append(body)
 return out
def verify(key,pt,ct,crib=None):
 assert emit(key,pt)==ct;n=key['n'];B=key.get('bank',bank(n,key['A']));ind=[]
 for row in pt:
  deck=key['reset'][:];body=[]
  for a in row:
   body.append(deck[B[a]]);d=key['shifts'][a];deck=deck[d:]+deck[:d]
  ind.append(body)
 assert ind==ct
 if crib:assert all(a is None or a==pt[b][t] for b,row in enumerate(crib) for t,a in enumerate(row[:len(pt[b])]));
 return True

def prefix(ct,k):
 out=[]
 for row in ct:out.append(row[:max(0,k)]);k-=len(row)
 return out

def serialize(spec,path):
 ct=spec['ciphertext'];n=spec.get('n',83);A=spec.get('A',27);model=spec.get('model','M1');crib=spec.get('crib',[[] for _ in ct]);coords=[-1]*n
 if spec.get('supplied_naming') is not None:
  for x,g in enumerate(spec['supplied_naming']):coords[g]=x
 B=spec.get('supplied_bank',bank(n,A) if model=='M1' else [-1]*A)
 if model=='M2' and not spec.get('enumerate_keys') and spec.get('supplied_naming') is None and spec.get('supplied_bank') is None:B[0]=0;B[1]=3%n
 shifts=spec.get('supplied_shifts');e=[-1]*A if shifts is None else [(shifts[a]-B[a])%n for a in range(A)]
 rows=[f'{n} {A} {len(ct)} {1 if model=="M1" else 2} {int(spec.get("enumerate_keys",False))} {int(spec.get("mutant",False))} {spec["seconds"]}']
 for b,row in enumerate(ct):rows += [str(len(row)), ' '.join(map(str,row)),' '.join(str(crib[b][t]) if t<len(crib[b]) and crib[b][t] is not None else '-1' for t in range(len(row)))]
 rows+=[' '.join(map(str,v)) for v in (coords,B,e)];Path(path).write_text('\n'.join(rows)+'\n')

def invoke(spec,tag):
 ip=G/f'inputs/{tag}.txt';op=G/f'outputs/{tag}.raw.json';tp=G/f'outputs/{tag}.trace.jsonl';serialize(spec,ip)
 os.execv(str(G/'zsucc'),[str(G/'zsucc'),str(ip),str(op),str(tp)])

def decode(raw,spec):
 out={k:v for k,v in raw.items() if k not in ('coord','bank','e','key_rows')};n=spec.get('n',83);A=spec.get('A',27)
 if 'coord' in raw:
  reset=[0]*n
  for g,x in enumerate(raw['coord']):reset[x]=g
  key=dict(n=n,A=A,reset=reset,bank=raw['bank'],shifts=[(raw['bank'][a]+raw['e'][a])%n for a in range(A)],model=spec.get('model','M1'))
  if spec.get('model','M1')=='M1':assert key['bank']==bank(n,A)
  if spec.get('supplied_bank') is not None:assert key['bank']==spec['supplied_bank']
  if spec.get('supplied_naming') is not None:assert key['reset']==spec['supplied_naming']
  if spec.get('supplied_shifts') is not None:assert key['shifts']==spec['supplied_shifts']
  if not spec.get('mutant'):verify(key,raw['plaintext'],spec['ciphertext'],spec.get('crib'))
  out.update(key=key,exact_reencryption=not spec.get('mutant'),complete=raw['status'] in ('SAT','UNSAT','COMPLETE'))
 return out
if __name__=='__main__':
 if sys.argv[1]=='compile':subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG','scripts/zs1167_native.cpp','-o',str(G/'zsucc')],check=True)
 else:invoke(read(sys.argv[1]),sys.argv[2])
