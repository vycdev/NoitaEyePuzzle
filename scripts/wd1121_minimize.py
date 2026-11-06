"""Reusable exact physical-core checks; independent forward literal replay."""
from wd1121_core import *
defs(ROOT/'scripts/m91w1117_core.py',{'physical_facts'},globals())
class CoreServer:
 def __init__(self,m,books,facts,n=83,B=9):
  self.m=m;self.books=books;self.facts=facts;self.n=n;self.B=B
  self.p=subprocess.Popen([str(G/'core_server')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
  rows=[f'{n} {len(books[0])} {B} {len(books)} {len(facts)}']+[' '.join(map(str,d)) for d in books]+[' '.join(map(str,chart(m,b,n))) for b in range(B)]+[' '.join(map(str,f['edge'])) for f in facts]
  self.p.stdin.write('\n'.join(rows)+'\n');self.p.stdin.flush();assert self.p.stdout.readline().strip()=='READY'
 def check(self,subset,cap=3):
  self.p.stdin.write(f'{len(subset)} {cap} '+' '.join(map(str,subset))+'\n');self.p.stdin.flush();o=json.loads(self.p.stdout.readline())
  if o['status']=='SAT':assert literal_witness_d(self.m,[self.facts[i] for i in subset],o['assignment'],self.books[o['hidden']],self.n)
  return o
 def close(self):
  self.p.stdin.close();assert self.p.wait(timeout=10)==0;self.p.stdout.close()
 def __enter__(self):return self
 def __exit__(self,*_):self.close()
def minimize_wide(m,fam,count,ct,cap_total=60,literal_total=60):
 started=time.monotonic();facts=physical_facts(ct);books=catalogue(m,fam)[:count];checks=[];subset=list(range(len(facts)));necessity={};incomplete=False
 with CoreServer(m,books,facts) as server:
  def check(sub):
   nonlocal incomplete
   left=cap_total-(time.monotonic()-started)
   if left<=0:incomplete=True;return dict(status='CAPPED',seconds=0)
   o=server.check(sub,min(3,max(.02,left)));checks.append(dict(size=len(sub),status=o['status'],seconds=o['seconds'],nodes=o['nodes']));return o
  assert check(subset)['status']=='UNSAT'
  gran=2
  while len(subset)>1 and not incomplete:
   size=math.ceil(len(subset)/gran);changed=False
   for off in range(0,len(subset),size):
    sub=subset[:off]+subset[off+size:];o=check(sub)
    if o['status']=='UNSAT':subset=sub;gran=max(2,gran-1);changed=True;break
    if incomplete:break
   if not changed:
    if gran>=len(subset):break
    gran=min(len(subset),2*gran)
  i=0
  while i<len(subset) and not incomplete:
   f=subset[i];sub=subset[:i]+subset[i+1:];o=check(sub)
   if o['status']=='UNSAT':subset=sub
   else:
    if o['status']=='SAT':necessity[f]=dict(deleted_id=facts[f]['id'],hidden=o['hidden'],assignment=o['assignment'])
    else:incomplete=True
    i+=1
 selected=[facts[i] for i in subset];literal=[];lit_start=time.monotonic()
 for h,D in enumerate(books):
  left=literal_total-(time.monotonic()-lit_start)
  if left<=0:break
  o=core_check(m,selected,D,cap=left,literal=True);literal.append(dict(hidden=h,status=o['status'],nodes=o['nodes'],seconds=o['seconds']))
  if o['status']!='UNSAT':break
 # An earlier deletion witness survives subsequent fact deletions. Restrict
 # its coordinate map to the final remaining fact labels and verify literally.
 nec=[]
 for i in subset:
  if i in necessity:
   w=necessity[i];assert literal_witness_d(m,[f for j,f in zip(subset,selected) if j!=i],w['assignment'],books[w['hidden']]);nec.append(w)
 cert=len(nec)==len(selected) and len(literal)==count and all(o['status']=='UNSAT' for o in literal)
 return dict(status='DELETION_MINIMAL_CERTIFIED' if cert else 'UNSAT_CORE_PARTIAL_CERTIFICATION',model=m,family=fam,count=count,original_facts=len(facts),facts=selected,necessity=nec,independent_literal=literal,checks=checks,seconds=time.monotonic()-started,scope='Omit unique physical transition/reset facts; legal hiddenparameter, exact glyphbijection, fixedpubliccharts and steps are background. WholecoreUNSATfor every hiddenvalue; eachsingledeletionSATby independently replayed witness. No language or plaintext.')
