"""Timed-child adapter to the exact native naming-hidden puzzle engine."""
from fs1182_common import *
import ctypes,struct

def model_spec(name,ct,crib=None,key=None):
 T=FINITE[name]['emit'];N=FINITE[name]['next'];segments=[];locations=[]
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   if t in (0,28,36,ALIGN[b]):segments.append([]);locations.append([])
   a=-1 if crib is None or b>=len(crib) or t>=len(crib[b]) or crib[b][t] is None else crib[b][t]
   segments[-1].append([g,0 if t<49 else b+1,a]);locations[-1].append([b,t])
 dom=[(1<<83)-1]*83
 if key is not None:
  for x,g in enumerate(key['sigma']):dom[g]=1<<x
 return dict(M=83,A=27,T=T,N=N,charts=[list(range(83))]+[chart(b) for b in range(9)],segments=segments,domains=dom,locations=locations)

def native(spec,seconds,tag):
 bp=G/f'inputs/{tag}.bin';op=G/f'outputs/{tag}.native.json'
 def ints(xs):return struct.pack('<'+'i'*len(xs),*xs)
 M,A,S,C=spec['M'],spec['A'],len(spec['T']),len(spec['charts'])
 with bp.open('wb') as f:
  f.write(ints([M,A,S,C,len(spec['segments']),int(spec.get('inject',True))]))
  for rows in (spec['T'],spec['N'],spec['charts']):
   for row in rows:f.write(ints(row))
  for d in spec.get('domains',[(1<<M)-1]*M):f.write(int(d).to_bytes(16,'little'))
  for seg in spec['segments']:
   f.write(ints([len(seg)]))
   for obs in seg:f.write(ints(obs))
 lib=ctypes.CDLL(str(G/'fs1182.dylib'));fn=lib.fs1182_solve;fn.argtypes=[ctypes.c_char_p,ctypes.c_char_p,ctypes.c_double];fn.restype=ctypes.c_int
 assert fn(str(bp).encode(),str(op).encode(),seconds)==0
 rr=read(op)
 if rr['status']=='SAT':
  q=rr['q'];assert len(q)==M and all((spec.get('domains',[(1<<M)-1]*M)[g]>>x)&1 for g,x in enumerate(q))
  if spec.get('inject',True):assert sorted(q)==list(range(M))
  for obs,text in zip(spec['segments'],rr['segments']):
   s=0
   for (g,c,crib),a in zip(obs,text):
    assert 0<=a<A and (crib<0 or crib==a);assert spec['charts'][c][spec['T'][s][a]]==q[g];s=spec['N'][s][a]
  rr['physical_checked']=True
 return rr

def solve(name,ct,seconds,tag,crib=None,key=None,first_death=False):
 start=time.monotonic();trace=[];witnesses=[]
 def run(h):
  rem=seconds-(time.monotonic()-start)
  if rem<=.002:return dict(status='CAPPED',reason='total first-death budget')
  pp=prefix(ct,h);sp=model_spec(name,pp,crib,key);r=native(sp,rem,tag+'_'+str(h))
  if r['status']=='SAT':
   pt=[[0]*len(row) for row in pp]
   for loc,txt in zip(sp['locations'],r['segments']):
    for (b,t),a in zip(loc,txt):pt[b][t]=a
   q=r['q'];sigma=[q.index(x) for x in range(83)];k=dict(sigma=sigma);assert physical(name,k,pt)==pp
   w=dict(horizon=h,key=k,plaintext=pt);witnesses.append(w);r['witness_index']=len(witnesses)-1
  trace.append(dict(horizon=h,**{k:v for k,v in r.items() if k not in ('q','segments')}));return r
 H=sum(map(len,ct));r=run(H);lo=0;hi=None
 if r['status']=='SAT':lo=H
 elif r['status']=='UNSAT':hi=H
 if first_death and hi:
  while hi-lo>1:
   h=(hi+lo)//2;rr=run(h)
   if rr['status']=='SAT':lo=h
   elif rr['status']=='UNSAT':hi=h
   else:break
 return dict(status=r['status'],seconds=time.monotonic()-start,trace=trace,witnesses=witnesses,first_death_cell=hi if hi is not None and hi==lo+1 else None,first_death_bracket=[lo+1,hi],exact_survival_through=lo)

if __name__=='__main__':
 spec=read(sys.argv[1]);out=sys.argv[2]
 if (G/'withdraw_native_pilot').exists() and spec.get('tag','').startswith('pilot_'):
  write(out,dict(status='SKIPPED_BACKEND_REVISION',seconds=0.0,trace=[dict(reason='Initial native-only speed pilot withdrawn; full fresh hybrid speed pilot follows.')]))
  sys.exit(0)
 if 'native_spec' in spec:r=native(spec['native_spec'],spec['seconds'],spec['tag'])
 else:r=solve(**spec)
 write(out,r)
