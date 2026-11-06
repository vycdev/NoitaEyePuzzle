"""Static-bank exact consumer and independent forward-bank certificates."""
from m94_1131_round2_models import *
from m94_1131_engine import *
from m94_1131_round2 import literal2
STATIC={'SINGLETON_CLOCK','CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE','POSITION_BEND'}
def build_static():subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m94_1131_static.cpp'),'-o',str(G/'static_census')],check=True)
def site_banks(model,k,lengths,n=83,A=27,switch=49):
 return [[[z if t<switch else chart(b,k,n)[z] for a in range(A) for z,_ in [step(model,k,initial(model,k,n,A),a,t,n,A)]] for t in range(l)] for b,l in enumerate(lengths)]
def static_call(model,ct,label,n=83,A=27,switch=49,cap=30):
 assert model in STATIC;clock('static_consumer_before',label=label,model=model);lengths=list(map(len,ct));start=time.monotonic()
 text=f'{n} {A} {len(ct)} 4 {cap}\n'+' '.join(map(str,lengths))+'\n'+'\n'.join(' '.join(map(str,row)) for row in ct)+'\n'
 for k in range(4):
  banks=site_banks(model,k,lengths,n,A,switch)
  text+='\n'.join(' '.join(map(str,sites)) for body in banks for sites in body)+'\n'
 ip=G/f'inputs/{label}.native.txt';op=G/f'outputs/{label}.json';ep=G/f'outputs/{label}.stderr';ip.write_text(text)
 import signal
 with ip.open() as inp,op.open('w') as out,ep.open('w') as err:
  proc=subprocess.Popen([str(G/'static_census')],stdin=inp,stdout=out,stderr=err,start_new_session=True)
  try:proc.wait(timeout=cap+10);timed=False
  except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait();timed=True
 obj=None
 if not timed and proc.returncode==0:obj=read(op)
 status='WATCHDOG_CAP' if timed else 'CHILD_ERROR' if proc.returncode else obj['status']
 rec=dict(label=label,model=model,status=status,cap=cap,watchdog=cap+10,seconds=time.monotonic()-start,native_seconds=None if obj is None else obj['seconds'],keys=None if obj is None else obj['keys'],tested=None if obj is None else obj['tested'],input=pin(ip),output=pin(op),stderr=pin(ep),owned_child_only=True)
 write(G/f'outputs/{label}.call.json',rec)
 with (R/'CALLS1131.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 return rec,[] if obj is None else obj['solutions']

def forward_cell_keys(model,b,t,y,n=83,A=27,switch=49):
 """Independent forward construction, not the inverse-bank consumer.

 For each u and each possible source letter, solve v=y-u*site. Every
 compatible affine key occurs exactly as a bit in this finite set.
 """
 ss=sizes(model,n,A);offsets=[sum(ss[:a]) for a in range(A)];bits=0;units=[u for u in range(1,n) if math.gcd(u,n)==1]
 for k in range(4):
  for ai,u in enumerate(units):
   for a in range(A):
    phase=(t*(t+1)//2 if model=='POSITION_BEND' else t)+k*a
    x=offsets[a]+phase%ss[a];x=x if t<switch else chart(b,k,n)[x];v=(y-u*x)%n
    bits|=1<<((k*len(units)+ai)*n+v)
 return bits

def forward_certificate(model,ct,label,n=83,A=27,switch=49,minimal=True):
 assert model in STATIC;units=[u for u in range(1,n) if math.gcd(u,n)==1];total=4*len(units)*n;allbits=(1<<total)-1;remaining=allbits;facts=[];bits=[]
 for b,row in enumerate(ct):
  for t,y in enumerate(row):
   fact=dict(body=b,clock=t,glyph=y);allowed=forward_cell_keys(model,b,t,y,n,A,switch);facts.append(fact);bits.append(allowed);remaining&=allowed
   if remaining==0:break
  if remaining==0:break
 if remaining:
  return dict(status='OPEN',compatible_keys=remaining.bit_count(),facts_checked=len(facts),domain=total),remaining
 keep=list(range(len(facts)))
 if minimal:
  for idx in list(keep):
   both=allbits
   for j in keep:
    if j!=idx:both&=bits[j]
   if both==0:keep.remove(idx)
 witnesses=[]
 for i in keep:
  both=allbits
  for j in keep:
   if j!=i:both&=bits[j]
  assert both;index=(both&-both).bit_length()-1;k,rem=divmod(index,len(units)*n);ui,v=divmod(rem,n);key=[k,units[ui],v]
  # Direct independent forward encryption validates every deletion witness.
  assert all(any(literal2(model,key,[[] for _ in range(facts[j]['body'])]+[[0]*facts[j]['clock']+[a]],n,A,switch)[facts[j]['body']][-1]==facts[j]['glyph'] for a in range(A)) for j in keep if j!=i)
  witnesses.append(dict(deleted=facts[i],key=key))
 # Independent complete literal check of every retained-cell membership for
 # each paid key; no primary consumer or decoder is called.
 zero=allbits
 for i in keep:zero&=forward_cell_keys(model,**dict(b=facts[i]['body'],t=facts[i]['clock'],y=facts[i]['glyph']),n=n,A=A,switch=switch)
 assert zero==0
 obj=dict(status='UNSAT',domain=total,initial_prefix_facts=len(facts),core=[facts[i] for i in keep],deletion_minimal=True,deletion_witnesses=witnesses,method='Independent forward affine-bank membership, exact bit intersection over every paid key; literal encryption validates each deletion witness.',scope='Finite mechanical and affine-naming domain only. Each atom is one observed glyph at its exact body/local clock; source is unconstrained A27, so this is also a relaxation of the shared-opening/source law.')
 write(R/f'{label}_CERT1131.json',obj);return obj,0
