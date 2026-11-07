"""Reduced prime-label exhaustive oracles and two proved puzzle faults."""
from af1161_decode import *

def literal(spec):
 n=spec['n'];bank=spec['bank'];poles=[-1]+([p for p in range(n) if p not in bank] if DESIGNS[spec['name']]['projective'] else [])
 assert spec['period']==1 and len(spec['ciphertext'])==1 and len(spec['ciphertext'][0])<49
 c=spec['ciphertext'][0];crib=spec.get('crib',[[None]*len(c)])[0];count=0
 for N in itertools.permutations(range(n)):
  inverse=[N.index(g) for g in range(n)]
  for k in itertools.product(poles,range(1,n),range(n)):
   outputs=[N[transform(k,x,n)] for x in bank];lookup={g:a for a,g in enumerate(outputs)}
   if all(g in lookup and (a is None or a==lookup[g]) for g,a in zip(c,crib)):count+=1
 return count

def patterns(length):
 def rec(xs):
  if len(xs)==length:yield xs;return
  for a in range(max(xs,default=-1)+2):yield from rec(xs+[a])
 return list(rec([]))

def main():
 encoding=sys.argv[1];out=Path(sys.argv[2]);fn=cp_decode if encoding=='CP' else bitset_decode;rows=[]
 for name in DESIGNS:
  for n,A,length in [(5,3,4),(7,3,3)]:
   for c in patterns(length):
    s=dict(name=name,n=n,bank=list(range(A)),period=1,ciphertext=[c],encoding=encoding,seconds=10)
    expected=literal(s);o=fn(s)
    assert o['status'] in ('SAT','UNSAT') and (o['status']=='SAT')==(expected>0),(s,expected,o)
    rows.append(dict(name=name,n=n,ciphertext=c,literal_keys=expected,status=o['status']))
 # Two distinct faults: exceeding one injective bank image, conflicting letters
 # for one identical label at the same phase. Neither is a timeout argument.
 faults=[]
 for name in DESIGNS:
  for kind,ct,crib in [('bank_capacity',[0,1,2,3],None),('same_label_conflicting_crib',[0,0],[0,1])]:
   s=dict(name=name,n=5,bank=[0,1,2],period=1,ciphertext=[ct],seconds=10)
   if crib is not None:s['crib']=[crib]
   expected=literal(s);o=fn(s);assert expected==0 and o['status']=='UNSAT'
   faults.append(dict(name=name,kind=kind,status='PROVED_AND_REPLAYED',production=o['status']))
  mutant=dict(name=name,n=5,bank=[0,1,2],period=1,ciphertext=[[0,1,2,3]],injectivity_mutant=True,seconds=10)
  assert fn(mutant)['status']=='SAT_MUTANT'
 write(out,dict(status='PASS',encoding=encoding,rows=rows,faults=faults,injectivity_mutants=2,full_power=False,scope='Every equality pattern through four cells at prime5 and three at prime7; literal enumeration of every N and legal phase map. Numeric label symmetry covers all strings of those lengths.'))
if __name__=='__main__':main()
