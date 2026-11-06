"""Deletion-minimal physical cores and independent finite literal enumeration."""
from m91w1117_models import *
def physical_facts(ct,switch=49,n=83):
 facts={};
 for b,row in enumerate(ct):
  if row:
   key=(n,row[0],0,0 if switch else b);facts.setdefault(key,[]).append([b,0])
  for t in range(1,len(row)):
   key=(row[t-1],row[t],0 if t-1<switch else b,0 if t<switch else b);facts.setdefault(key,[]).append([b,t-1,t])
 return [dict(id=i,edge=list(k),occurrences=v) for i,(k,v) in enumerate(sorted(facts.items()))]
def core_packet(model,facts,n=83,A=27,B=9):
 rows=[f'{n} {A} {B}',' '.join(map(str,steps(model,n,A)))]
 rows+=[' '.join(map(str,chart(model,b,n))) for b in range(B)]
 rows+=[str(len(facts))]+[' '.join(map(str,f['edge'])) for f in facts]
 return '\n'.join(rows)+'\n'
def native_check(model,facts,cap=3,n=83,A=27,B=9):
 out=subprocess.check_output([str(G/'core'),str(cap)],input=core_packet(model,facts,n,A,B),text=True,timeout=cap+10)
 obj=json.loads(out)
 if obj['status']=='SAT':assert literal_witness(model,facts,obj['assignment'],n,A)
 return obj
def literal_witness(model,facts,assignment,n=83,A=27):
 pos=dict(assignment);glyphs=[k for k in pos if k!=n]
 if len({pos[k] for k in glyphs})!=len(glyphs):return False
 for f in facts:
  u,v,p,c=f['edge'];state=pos[u] if u==n else list(chart(model,p,n)).index(pos[u]);target=list(chart(model,c,n)).index(pos[v])
  if not any((state+d)%n==target for d in steps(model,n,A)):return False
 return True
def independent_enumeration(model,facts,cap=60,n=83,A=27):
 """Exhaust all injective coordinate assignments with literal edge support.

 Uses explicit ring-step simulation to construct legal pairs, then Python
 finite-domain enumeration. No native/CP solver or production decoder called.
 """
 started=time.monotonic();labels=sorted({x for f in facts for x in f['edge'][:2]});ix={g:i for i,g in enumerate(labels)};M=len(labels);full=(1<<n)-1;arcs={};unary=[full]*M
 for f in facts:
  u,v,p,c=f['edge'];i,j=ix[u],ix[v];ph=list(chart(model,p,n));ch=list(chart(model,c,n));supports=[0]*n
  for state in range(n):
   x=state if u==n else ph[state]
   for d in steps(model,n,A):
    y=ch[(state+d)%n]
    if u!=v and u!=n and v!=n and x==y:continue
    if i==j and x!=y:continue
    supports[x]|=1<<y
  if i==j:unary[i]&=sum(1<<x for x in range(n) if supports[x]>>x&1);continue
  if (i,j) not in arcs:arcs[i,j]=supports
  else:arcs[i,j]=[x&y for x,y in zip(arcs[i,j],supports)]
 # Add reversed support explicitly; conjunctions may occur in both directions.
 for (i,j),s in list(arcs.items()):
  rev=[sum(1<<x for x in range(n) if s[x]>>y&1) for y in range(n)]
  arcs[j,i]=[x&y for x,y in zip(arcs.get((j,i),[full]*n),rev)]
 nodes=0;leaves=0;timed=False;found=None
 def search(d):
  nonlocal nodes,leaves,timed,found
  nodes+=1
  if time.monotonic()-started>cap:timed=True;return
  change=True
  while change:
   change=False;fixed=[x for k,x in zip(labels,d) if k!=n and x and x.bit_count()==1]
   if len(set(fixed))<len(fixed):return
   used=0
   for x in fixed:used|=x
   for k in range(M):
    if labels[k]!=n and d[k].bit_count()>1:
     nd=d[k]&~used
     if nd!=d[k]:d[k]=nd;change=True
    if not d[k]:return
   for (i,j),s in arcs.items():
    nd=0;z=d[i]
    while z:
     bit=z&-z;z-=bit
     if s[bit.bit_length()-1]&d[j]:nd|=bit
    if not nd:return
    if nd!=d[i]:d[i]=nd;change=True
  choices=[i for i in range(M) if d[i].bit_count()>1]
  if not choices:
   leaves+=1;found=[[g,d[i].bit_length()-1] for i,g in enumerate(labels)];assert literal_witness(model,facts,found,n,A);return
  v=min(choices,key=lambda i:(d[i].bit_count(),-sum(i in pair for pair in arcs)))
  z=d[v]
  while z and found is None and not timed:
   bit=z&-z;z-=bit;nd=d.copy();nd[v]=bit;search(nd)
 search(unary.copy())
 return dict(status='SAT' if found is not None else 'CAPPED' if timed else 'UNSAT',nodes=nodes,leaves=leaves,assignment=found,seconds=time.monotonic()-started,literal=True)
def minimize(model,ct,cap_total=180):
 start=time.monotonic();allfacts=physical_facts(ct);facts=allfacts.copy();calls=[]
 def check(sub):
  o=native_check(model,sub,cap=min(3,max(.1,cap_total-(time.monotonic()-start))));calls.append(dict(size=len(sub),status=o['status'],nodes=o['nodes']));return o
 assert check(facts)['status']=='UNSAT'
 # Deterministic chunk deletion followed by every individual fact. SAT
 # witnesses prove necessity of every remaining fact, not just irreducibility
 # under an incomplete oracle.
 gran=2
 while len(facts)>1 and time.monotonic()-start<cap_total:
  size=math.ceil(len(facts)/gran);changed=False
  for off in range(0,len(facts),size):
   sub=facts[:off]+facts[off+size:]
   if check(sub)['status']=='UNSAT':facts=sub;gran=max(2,gran-1);changed=True;break
  if not changed:
   if gran>=len(facts):break
   gran=min(len(facts),gran*2)
 necessary=[];unresolved=[];i=0
 while i<len(facts) and time.monotonic()-start<cap_total:
  sub=facts[:i]+facts[i+1:];o=check(sub)
  if o['status']=='UNSAT':facts=sub;necessary=[];i=0
  else:
   if o['status']=='SAT':necessary.append(dict(deleted_id=facts[i]['id'],assignment=o['assignment']))
   else:unresolved.append(facts[i]['id'])
   i+=1
 # If later deletion invalidated recorded checks, redo final singleton tests.
 necessity=[]
 for f in facts:
  if time.monotonic()-start>=cap_total:break
  o=check([g for g in facts if g['id']!=f['id']])
  if o['status']=='SAT':necessity.append(dict(deleted_id=f['id'],assignment=o['assignment']))
 ind=independent_enumeration(model,facts,cap=60)
 minimal=len(necessity)==len(facts) and ind['status']=='UNSAT'
 return dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',type='physical_step_chart_bijection_common_reset' if any(f['edge'][0]==83 for f in facts) else 'physical_step_chart_bijection',original_facts=len(allfacts),facts=facts,necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-start,scope='Each edge is a single unique observed physical transition/chart-context fact. All-different glyph naming and fixed public charts/steps are background axioms; minimality is relative to these axioms.')
