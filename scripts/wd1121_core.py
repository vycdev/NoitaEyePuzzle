"""Hidden-step compatibility of only the already committed1117core facts."""
from wd1121_widen import *
def core_packet(model,facts,D,n=83,B=9):
 rows=[f'{n} {len(D)} {B}',' '.join(map(str,D))]+[' '.join(map(str,chart(model,b,n))) for b in range(B)]
 return '\n'.join(rows+[str(len(facts))]+[' '.join(map(str,f['edge'])) for f in facts])+'\n'
def literal_witness_d(model,facts,assignment,D,n=83):
 pos=dict(assignment);glyphs=[k for k in pos if k!=n]
 if len({pos[k] for k in glyphs})!=len(glyphs):return False
 for f in facts:
  u,v,p,c=f['edge'];state=pos[u] if u==n else list(chart(model,p,n)).index(pos[u]);target=list(chart(model,c,n)).index(pos[v])
  if not any((state+d)%n==target for d in D):return False
 return True
def core_check(model,facts,D,cap=2,n=83,B=9,literal=False):
 data=core_packet(model,facts,D,n,B);t=time.monotonic();exe=G/('literal' if literal else 'core')
 obj=json.loads(subprocess.check_output([str(exe),str(cap)],input=data,text=True,timeout=cap+5))
 obj['seconds']=time.monotonic()-t
 if obj['status']=='SAT':assert literal_witness_d(model,facts,obj['assignment'],D,n)
 return obj
