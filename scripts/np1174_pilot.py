from np1174_solver import *
from np1174_independent import replay

def crib_for(a,rung):
 if rung=='AN':return a['plaintext']
 out=[]
 for b,row in enumerate(a['plaintext']):
  if rung=='R':n=0
  elif rung=='C24':n=min(24,OPEN[b])
  elif rung=='C12':n=min(12,OPEN[b])
  else:n=0
  out.append([v if t<n else None for t,v in enumerate(row)])
 if rung=='M24':
  shared=[t for t in range(24) if len({r[t] for r in a['ciphertext']})==1]
  out=[[v if t in shared else None for t,v in enumerate(row)] for row in a['plaintext']]
 return out

def grade(out,a):
 if out['status']!='SAT':return dict(correct=None,total=1027,success=False)
 got=sum(out['plaintext'],[]);truth=sum(a['plaintext'],[]);correct=sum(x==y for x,y in zip(got,truth));assert physical(a['name'],out['key'],out['sigma'],out['plaintext'])==a['ciphertext'];assert replay(a['name'],out['key'],out['sigma'],out['plaintext'])==a['ciphertext'];return dict(correct=correct,total=1027,success=correct>=1007,exact_reencryption=True,residual_equivalence='Joint legal-key witness for every cell' if correct<1027 else 'trivial')

def call(spec,tag,cap):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,spec|dict(seconds=cap-4));clock('call_before',tag=tag,cap=cap);mon=child('scripts/np1174_solver.py',[ip,op],cap,tag)
 seal=pin(op) if op.exists() else None;write(R/f'SEAL_{tag}.json',dict(input=pin(ip),output=seal,monitor=mon))
 out=read(op) if seal and mon['reason']=='EXIT' else dict(status='CAPPED',monitor_reason=mon['reason']);return out,dict(status=out['status'],output=seal,monitor=mon,nodes=out.get('nodes'),initial=out.get('phase_candidates_initial'))

def main():
 clock('stage1_pilot_start');rows=[];full=[]
 for name in ('POLEFIX17','TRIADIC17'):
  for i in range(2):
   a=read(G/f'answers/dev_{name}_{i}.json');o,r=call(dict(name=name,ct=a['ciphertext'],supplied_key=a['key'],supplied_sigma=a['sigma']),'control_full_'+name+'_'+str(i),120);r.update(design=name,plant=i,grade=grade(o,a));assert r['grade']['correct']==1027;full.append(r)
  for rung in ('AN','C24','R'):
   for i in range(2):
    a=read(G/f'answers/dev_{name}_{i}.json');o,r=call(dict(name=name,ct=a['ciphertext'],crib=crib_for(a,rung)),'pilot_'+name+'_'+rung+'_'+str(i),600);r.update(design=name,rung=rung,plant=i,grade=grade(o,a));rows.append(r);write(R/'PILOT1174.json',dict(rows=rows,full_size=full,exposed_development=True))
 clock('stage1_pilot_complete');checkpoint('stage1 exact phase-image controls gauge and exposed pilot')
if __name__=='__main__':main()
