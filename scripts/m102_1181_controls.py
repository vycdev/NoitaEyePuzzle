"""Independent exhaustive reduced port puzzles and literal supplied-key replay."""
from m102_1181_decode import *

def literal_valid(raw,pt,order,n,A):
 banks={};inverse={};ctx=()
 for x,a in zip(raw,pt):
  if (ctx,a) in banks and banks[ctx,a]!=x:return False
  if (ctx,x) in inverse and inverse[ctx,x]!=a:return False
  banks[ctx,a]=x;inverse[ctx,x]=a;ctx=(ctx+(x,))[-order:]
 return True

def reduced(order):
 rows=[];r=random.Random(1181201000+order)
 for j in range(24):
  n=3;A=2;length=6+j%3;raw=[r.randrange(n) for _ in range(length)];crib=[None]*length
  for t in range(j%4):crib[t]=r.randrange(A)
  literal=[p for p in itertools.product(range(A),repeat=length) if all(a is None or a==p[t] for t,a in enumerate(crib)) and literal_valid(raw,p,order,n,A)]
  out=fixed_ports([raw],[crib],order,n,A,reset_rule=lambda b,t:t==0)
  assert bool(literal)==(out is not None)
  if out:
   assert tuple(out['plaintext'][0])==min(literal)
   ctx=();emitted=[]
   for a in out['plaintext'][0]:
    x=out['banks'][','.join(map(str,ctx))][a];emitted.append(x);ctx=(ctx+(x,))[-order:]
   assert emitted==raw
  rows.append(dict(case=j,n=n,A=A,length=length,legal_named_texts=len(literal),exact_lexical_witness_matched=out is not None))
 return rows

def faults(order):
 # Repeated equal output history forces equal context under every glyph naming.
 raw=[0,1,0,1] if order==1 else [0,1,2,0,1,2]
 crib=[None]*len(raw);t=1 if order==1 else 2;u=len(raw)-1;crib[t]=0;crib[u]=1
 assert fixed_ports([raw],[crib],order,5,2,reset_rule=lambda b,t:t==0) is None
 # Omit injectivity: different letters may emit the same output in that bank.
 mutant=fixed_ports([raw],[crib],order,5,2,reset_rule=lambda b,t:t==0,mutant=True)
 assert mutant is not None
 raw2=[0,1,0,2] if order==1 else [0,1,2,0,1,3]
 crib2=[None]*len(raw2);crib2[t]=0;crib2[-1]=0
 assert fixed_ports([raw2],[crib2],order,5,2,reset_rule=lambda b,t:t==0) is None
 return dict(faults=[dict(status='EXACT_UNSAT',proof='Identical output suffix/context and identical next output demand two different letter names; injectivity forbids this.'),dict(status='EXACT_UNSAT',proof='Identical output suffix/context and one source letter demand two different outputs; a deterministic bank forbids this.')],mutant_omit_injectivity=dict(status='SAT',caught=True))

def full(name):
 seed=1181200000+DESIGNS.index(name);r=random.Random(seed);pt=[[r.randrange(27) for _ in range(n)] for n in L];key=key_draw(name,seed);ct=encode(name,key,pt);out=decode(name,ct,supplied=key)
 assert out['plaintext']==pt and out['exact_reencryption']
 # Independent literal replay uses only the frozen finite tables or enumerated
 # used seeded PORT rows, and never calls encode or raw_encode.
 banks={};rows=[]
 if name in FINITE:T,N=table(name)
 for b,row in enumerate(pt):
  state=0;context=();result=[]
  for t,a in enumerate(row):
   if reset(b,t):state=0;context=()
   if name in PORT:
    k=','.join(map(str,context));banks[k]=list(bank(key['bank_seed'],context));x=banks[k][a];context=(context+(x,))[-PORT[name]:]
   else:x=T[state][a];state=N[state][a]
   C=key['charts'][b] if name in PORT else chart(b);result.append(key['sigma'][x if t<49 else C[x]])
  rows.append(result)
 assert rows==ct
 return dict(seed=seed,correct=1027,exact_reencryption=True,independent_literal_replay=True)

def all_controls():
 clock('controls_start');out={}
 for name in DESIGNS:
  x=dict(name=name,supplied_key=full(name))
  if name in PORT:x.update(reduced=reduced(PORT[name]),**faults(PORT[name]))
  out[name]=x
 write(R/'CONTROLS1181.json',dict(status='PASS',designs=out,scope='PORT reduced exhaustive named-text fibres, global naming absorbed only in the chart-free reduced model. Production successful witnesses are independently replayed; construction failures remain UNKNOWN. Finite A3 is an exact all-naming SMT feasibility query.'))
 clock('controls_complete')
if __name__=='__main__':all_controls()
