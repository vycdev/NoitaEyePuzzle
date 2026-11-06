"""Exact observed-naming census followed by conditional copy equations.

The inherited graph propagator uses all physical adjacent edges. Its use here
is explicit: a small resulting key set is not evidence that passages did the
work. Equation modes are off, full maximal hit, and a prospective trim4 repair.
"""
from m91_1114_measure import *
def packet(model,ct,hits,n=83,A=27,switch=49,eqmode=1):
 T=[[(s+d)%n for d in steps(model,n,A)] for s in range(n)]
 rows=[' '.join(map(str,row)) for row in T]
 rows += [str(len(ct))]+[str(len(row))+' '+' '.join(map(str,row)) for row in ct]
 rows += [str(switch)]+[' '.join(map(str,chart(model,b,n))) for b in range(len(ct))]
 rows += [f'{eqmode} {len(hits)}']+[' '.join(map(str,[h['i'],h['s'],h['j'],h['u'],h['n']])) for h in hits]
 return '\n'.join(rows)+'\n'
def solve(model,ct,label,hits=None,n=83,A=27,switch=49,eqmode=1,cap=30,limit=2**20,score=False):
 if hits is None:
  assert n==83 and list(map(len,ct))==L
  hits=independent_detect(ct);assert hits==frozen_detect(ct)
 ip=G/f'inputs/{label}.txt';op=G/f'outputs/{label}.json'
 ip.write_text(packet(model,ct,hits,n,A,switch,eqmode));args=[str(G/'census'),model,'free',str(cap),str(limit),str(n),str(A)]
 if score:args.append(str(G/'selector27.bin'))
 start=time.monotonic()
 try:
  with op.open('w') as f:
   p=subprocess.run(args,input=ip.read_text(),text=True,stdout=f,stderr=subprocess.PIPE,timeout=cap+10)
  assert p.returncode==0,p.stderr
  obj=read(op)
 except subprocess.TimeoutExpired:
  obj=dict(status='UNRESOLVED_EXTERNAL_CAP',accepted_keys=0,witnesses=[],selected=None);write(op,obj)
 row=dict(model=model,label=label,eqmode=eqmode,n=n,A=A,switch=switch,hits=len(hits),cap=cap,key_cap=limit,status=obj['status'],accepted_keys=obj['accepted_keys'],seconds=time.monotonic()-start,input=pin(ip),output=pin(op))
 with (G/'calls.jsonl').open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print('CENSUS',label,obj['status'],obj['accepted_keys'],round(row['seconds'],3),flush=True)
 return obj,row
def truth_equations(model,x,trim=0):
 hits=x['hits']
 if trim:
  hits=[dict(h,s=h['s']+trim,u=h['u']+trim,n=h['n']-2*trim) for h in hits if h['n']>2*trim]
 return literal_copy_equations(model,x['ciphertext'],hits,x['naming'])
