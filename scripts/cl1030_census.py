import sys;sys.dont_write_bytecode=True
"""No-language CL puzzle legality census; no naming branches or key emission."""
from cl1030_common import *
def call(name,p,fault=0):
 p=dict(p,cap=60,limit=1000000,fault=fault)
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(encode(p));began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'root_engine'),'2','-'],stdin=fi,stdout=fo,check=True,timeout=80)
 out=[json.loads(v)for v in op.read_text().splitlines()];assert len(out)==1
 s=out[0];assert s['status']=='ROOT_CENSUS'and s['words']==math.prod(map(len,p['dom']))and s['language_evaluations']==0 and s['hits']==0
 assert len(s['survivor_ids'])==s['root_complete']+s['naming_keywords']
 x=dict(name=name,input=pin(ip),output=pin(op),summary=s,wall_seconds=time.monotonic()-began)
 with(G/'CENSUS_CALLS1030.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 return x

def brute(p):
 found=set();keys=0
 for w in itertools.product(*p['dom']):
  moves=physical_actions(p['n'],p['a'],w);survives=False
  for q in itertools.permutations(range(p['n'])):
   if any(v>=0 and q[j]!=v for j,v in enumerate(p['q'])):continue
   ok=True
   for body,known in zip(p['ct'],p['cr']):
    pos=list(q)
    for t,label in enumerate(body):
     site=pos[label]
     if site%3 or site//3>=p['a']:ok=False;break
     a=site//3
     if t<len(known)and known[t]!=a:ok=False;break
     pos=[moves[a][v]for v in pos]
    if not ok:break
   if ok:keys+=1;survives=True
  if survives:
   index=0
   for v in w:index=index*p['base']+v
   found.add(index)
 return found,keys

def independent(name,p):
 d=[p['n'],p['a'],len(p['ct']),60,1,0]
 for v in p['dom']:d +=[len(v),*v]
 d+=p['q']
 for c,r in zip(p['ct'],p['cr']):d +=[len(c),len(r),*c,*r]
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,d))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'independent992')],stdin=fi,stdout=fo,check=True,timeout=80)
 out=[json.loads(v)for v in op.read_text().splitlines()];x=dict(name=name,input=pin(ip),output=pin(op),summary=out[-1],wall_seconds=time.monotonic()-start)
 with(G/'INDEPENDENT_CALLS1030.jsonl').open('a')as f:f.write(json.dumps(x)+'\n')
 if len(out)>1:
  write(R/'COMPLETE_KEY_STOP1030.json',dict(call=x,reason='Independent complete puzzle key; stop and apply Tier2'))
  raise RuntimeError('COMPLETE_KEY_STOP')
 return x
