"""Independently authored A composition and B generic inverse equivalence."""
from support import *

def composition(m,cap=None):
 root=(m['reset'],)*2;queue=[root];paths={root:[]};parent={root:None};edges={};bad=[]
 for index,(q,s) in enumerate(queue):
  if cap is not None and index>=cap:break
  pay('pairs');ee=[]
  for a in range(m['A']):
   pay('graphs');pay('transitions',2);pay('labels',3)
   b=m['pi'][q][a];c=m['pi'][s][b];v=(m['delta'][q][a],m['delta'][s][b])
   ee.append([a,b,c,list(v)])
   if c!=a:bad.append(paths[(q,s)]+[a])
   if v not in paths:paths[v]=paths[(q,s)]+[a];parent[v]=[list((q,s)),a];queue.append(v)
  edges[(q,s)]=ee
 done=len(edges)==len(paths)
 wit=min(bad,key=lambda w:(len(w),w)) if bad else None
 return dict(id=m['id'],root=list(root),cap=cap,complete=done,decision=('NO' if wit else 'YES') if done else 'INCOMPLETE',witness=wit if done else None,nodes=[dict(pair=list(p),depth=len(paths[p]),word=paths[p],parent=parent[p],edges=edges.get(p,[])) for p in sorted(paths)])

def equivalence(m,cap=None):
 # Explicit inverse Mealy output and transition tables, not composed-edge import.
 out={};step={}
 for s in range(m['Q']):
  for received in range(m['A']):
   pay('labels');recovered=next(a for a in range(m['A']) if m['pi'][s][a]==received)
   out[s,received]=recovered;step[s,received]=m['delta'][s][recovered]
 start=(m['reset'],m['reset']);front=[start];recovered_paths={start:[]};parents={start:None};records={};fail=[]
 for index,(left,right) in enumerate(front):
  if cap is not None and index>=cap:break
  pay('pairs');ee=[]
  # Generic equivalence inputs ordered by the inverse's recovered SOURCE labels.
  for received in sorted(range(m['A']),key=lambda x:out[right,x]):
   pay('graphs');pay('transitions',2);pay('labels',3)
   a=out[right,received];c=m['pi'][left][received]
   target=(m['delta'][left][received],step[right,received])
   ee.append([a,received,c,[target[1],target[0]]])
   if c!=a:fail.append(recovered_paths[(left,right)]+[a])
   if target not in recovered_paths:
    recovered_paths[target]=recovered_paths[(left,right)]+[a];parents[target]=[[right,left],a];front.append(target)
  records[(left,right)]=ee
 complete=len(records)==len(front);w=min(fail,key=lambda x:(len(x),x)) if fail else None
 nodes=[]
 for left,right in front:
  p=(left,right);nodes.append(dict(pair=[right,left],word=recovered_paths[p],depth=len(recovered_paths[p]),parent=parents[p],edges=records.get(p,[])))
 return dict(id=m['id'],root=list(start),cap=cap,complete=complete,decision=('NO' if w else 'YES') if complete else 'INCOMPLETE',witness=w if complete else None,nodes=sorted(nodes,key=lambda x:x['pair']))

def physical_a(m,w,mutant=None):
 def forward(src,update=None,replay=False):
  pay('constructions');q=m['reset'];p=0;out=[];wire=[];path=[]
  for i,a in enumerate(src):
   pay('transitions');pay('labels',4);b=m['pi'][q][a];n=m['delta'][q][a if update is None else update[i]];p=(p+1+b)%m['N'];out.append(b);wire.append(p);path.append([q,a,b,n]);q=n
  return out,wire,path
 b,wire,path=forward(w)
 pay('constructions');q=m['reset'];p=0;rec=[];ip=[]
 for v in wire:
  pay('transitions');pay('labels',4+m['A']);received=(v-p)%m['N']-1;assert 0<=received<m['A'];a=m['pi'][q].index(received);n=m['delta'][q][received if mutant=='inverse_transformed' else a];ip.append([q,received,a,n]);rec.append(a);q=n;p=v
 _,replay,rp=forward(rec,replay=True)
 cc,wire2,path2=forward(b,update=w if mutant=='second_original' else None)
 return dict(id=m['id'],word=list(w),image=b,wire=wire,path=path,recovered=rec,inverse_path=ip,replay=replay,replay_path=rp,second=cc,second_wire=wire2,second_path=path2)

def physical_b(m,w,mutant=None):
 # Named configurations and dictionaries; inverse finds the unique candidate.
 pay('labels',2*m['Q']*m['A']);pay('transitions',m['Q']*m['A'])
 f={('s'+str(q),'a'+str(a)):('a'+str(m['pi'][q][a]),'s'+str(m['delta'][q][a])) for q in range(m['Q']) for a in range(m['A'])}
 initial='s'+str(m['reset'])
 def run(seq,override=None):
  pay('constructions');state=initial;pos=0;letters=[];positions=[];history=[]
  for i,a in enumerate(seq):
   pay('transitions');pay('labels',4);old=state;token,state=f[old,'a'+str(a)];b=int(token[1:])
   if override is not None:state=f[old,'a'+str(override[i])][1]
   pos=(pos+b+1)%m['N'];letters.append(b);positions.append(pos);history.append([int(old[1:]),a,b,int(state[1:])])
  return letters,positions,history
 image,wire,path=run(w);pay('constructions');state=initial;pos=0;recovered=[];ih=[]
 for nxt in wire:
  pay('transitions');pay('labels',4+m['A']);b=(nxt-pos)%m['N']-1;old=state
  candidates=[a for a in range(m['A']) if f[state,'a'+str(a)][0]=='a'+str(b)];assert len(candidates)==1
  a=candidates.pop();state=f[state,'a'+str(b if mutant=='inverse_transformed' else a)][1];ih.append([int(old[1:]),b,a,int(state[1:])]);recovered.append(a);pos=nxt
 _,replay,rp=run(recovered);second,wire2,path2=run(image,override=w if mutant=='second_original' else None)
 return dict(id=m['id'],word=list(w),image=image,wire=wire,path=path,recovered=recovered,inverse_path=ih,replay=replay,replay_path=rp,second=second,second_wire=wire2,second_path=path2)
