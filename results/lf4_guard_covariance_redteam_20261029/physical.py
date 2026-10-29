"""Two independently expressed physical machines; no historical physical code."""
from copy import deepcopy

def inverse(p):
 q=[0]*len(p)
 for x,y in enumerate(p):q[y]=x
 return q

def toy(N,A):
 S=list(range(N))
 for a in range(A):S[a],S[a+A]=S[a+A],S[a]
 U=[]
 for a in range(A):
  u=S.copy();r=(a+1)%A;u[r],u[r+A]=u[r+A],u[r];U.append(u)
 return {'deck':list(range(N)),'read':list(range(A)),'S':S,'actions':U}

class Deck:
 def __init__(self,key,mode,guard,state=None):
  self.k=key;self.mode=mode;self.guard=guard;self.D=key['deck'].copy();self.h=[];self.last=-1
  if state:self.D=state['D'].copy();self.h=state['h'].copy();self.last=state['last']
  self.A=len(key['read']);self.spare=next(p for p in range(len(self.D)) if p not in key['read'])
 def state(self):return {'D':self.D.copy(),'h':self.h.copy(),'last':self.last}
 def frame(self):
  P=self.D.copy();pos=self.D.index(self.last) if self.last>=0 else -1
  active=self.guard and pos in self.k['read']
  if active:P[pos],P[self.spare]=P[self.spare],P[pos]
  order=list(range(len(P)))
  for a,p in enumerate(self.k['read']):order[p]=self.k['read'][(sum(self.h)-a)%self.A] if self.mode=='LF4' else p
  full=[P[p] for p in order];bank=[full[p] for p in self.k['read']]
  return full,bank,pos,active
 def step(self,a):
  before=self.state();full,bank,pos,active=self.frame();idx=(sum(self.h)-a)%self.A if self.mode=='LF4' else a
  requested=self.k['read'][idx];effective=self.spare if active and requested==pos else requested;c=bank[a]
  self.D=[self.D[p] for p in self.k['actions'][a]];self.h=(self.h+[a])[-3:];self.last=c
  return {'before':before,'input':a,'face':c,'raw_face':before['D'][requested],'requested_reader':requested,'effective_reader':effective,'guard_bank_activation':bool(active),'selected_emission_change':bool(c!=before['D'][requested]),'bank':bank,'full_effective':full,'after':self.state()}

class Locations:
 """Face->site forward/inverse machine; emits by locating sites, never gather deck."""
 def __init__(self,key,mode,guard,state=None):
  self.k=key;self.mode=mode;self.guard=guard;self.loc=inverse(key['deck']);self.mem=[];self.previous=-1
  if state:self.loc=inverse(state['D']);self.mem=state['h'].copy();self.previous=state['last']
  self.iu=[inverse(u) for u in key['actions']];self.A=len(key['read']);self.spare=next(p for p in range(len(self.loc)) if p not in key['read'])
 def state(self):return {'D':inverse(self.loc),'h':self.mem.copy(),'last':self.previous}
 def bank(self):
  banned=self.loc[self.previous] if self.previous>=0 else -1;active=self.guard and banned in self.k['read'];out=[]
  for a in range(self.A):
   j=(sum(self.mem)-a)%self.A if self.mode=='LF4' else a;p=self.k['read'][j]
   if active and p==banned:p=self.spare
   out.append(self.loc.index(p))
  return out
 def advance(self,a,c):
  self.loc=[self.iu[a][p] for p in self.loc];self.mem=(self.mem+[a])[-3:];self.previous=c
 def encode(self,a):
  c=self.bank()[a];self.advance(a,c);return c
 def decode(self,c):
  # Invert physical selected site first, then the Latin letter coordinate.
  site=self.loc[c];banned=self.loc[self.previous] if self.previous>=0 else -1
  if self.guard and banned in self.k['read']:
   if c==self.previous:raise ValueError('excluded previous face')
   if site==self.spare:site=banned
  if site not in self.k['read']:raise ValueError('outside bank')
  j=self.k['read'].index(site);a=(sum(self.mem)-j)%self.A if self.mode=='LF4' else j
  self.advance(a,c);return a

def arrow_counter(left,right):
 f={};g={};arrows=[]
 for t,(x,y) in enumerate(zip(left,right)):
  if (x in f and f[x]!=y) or (y in g and g[y]!=x):
   earlier=next(i for i,(u,v) in enumerate(arrows) if (u==x)!=(v==y))
   return {'first_conflict':t,'survival':t,'censored':False,'arrows':[list(arrows[earlier]),[x,y]],'positions':[earlier,t]}
  f[x]=y;g[y]=x;arrows.append((x,y))
 return {'first_conflict':None,'survival':len(left),'censored':True,'arrows':[],'positions':[]}

def kernel_counter(left,right):
 # Pairwise equality comparison; no dictionary or mapping extension.
 for j in range(len(left)):
  for i in range(j):
   if (left[i]==left[j]) != (right[i]==right[j]):return j
 return None

def relabel(state,sigma):return {'D':[sigma[c] for c in state['D']],'h':state['h'].copy(),'last':sigma[state['last']] if state['last']>=0 else -1}

def codec_trace(k,mode,guard,seq,state=None):
 d=Deck(k,mode,guard,state);f=Locations(k,mode,guard,state);inv=Locations(k,mode,guard,state);trace=[]
 for a in seq:
  z=d.step(a);assert f.bank()==z['bank'];assert f.encode(a)==z['face'];assert inv.decode(z['face'])==a
  assert d.state()==f.state()==inv.state();trace.append(z)
 return trace,d.state()

def measure(traceL,traceR,k):
 assert len(traceL)==len(traceR);out={};N=len(k['deck'])
 for burn in [0,3]:
  if burn>len(traceL):continue
  L=traceL[burn:];R=traceR[burn:];lc=[z['face'] for z in L];rc=[z['face'] for z in R];a=arrow_counter(lc,rc);assert a['first_conflict']==kernel_counter(lc,rc)
  if not L:
   out[str(burn)]={'visited':a,'raw_bank_failure':None,'effective_bank_failure':None,'all_letter_conflict':None,'previous_raw_compatible':None,'histories_equal':None,'guard_activations':[0,0],'selected_changes':[0,0],'doubles':[0,0]};continue
  dl=L[0]['before']['D'];dr=R[0]['before']['D'];raw=[0]*N;eff=[0]*N
  for x,y in zip(dl,dr):raw[x]=y
  for x,y in zip(L[0]['full_effective'],R[0]['full_effective']):eff[x]=y
  rawfail=next((t for t,(x,y) in enumerate(zip(L,R)) if [raw[c] for c in x['bank']]!=y['bank']),None)
  efffail=next((t for t,(x,y) in enumerate(zip(L,R)) if [eff[c] for c in x['bank']]!=y['bank']),None)
  bl=[c for z in L for c in z['bank']];br=[c for z in R for c in z['bank']];bf=arrow_counter(bl,br)['first_conflict']
  p=L[0]['before']['last'];q=R[0]['before']['last'];compatible=(p<0 and q<0) or (p>=0 and q>=0 and raw[p]==q)
  # Common right actions must keep the raw full-deck map exactly constant.
  for x,y in zip(L,R):assert [raw[c] for c in x['after']['D']]==y['after']['D']
  out[str(burn)]={'visited':a,'raw_bank_failure':rawfail,'effective_bank_failure':efffail,'all_letter_conflict':None if bf is None else bf//len(k['read']),'previous_raw_compatible':compatible,'histories_equal':L[0]['before']['h']==R[0]['before']['h'],'guard_activations':[sum(z['guard_bank_activation'] for z in X) for X in [L,R]],'selected_changes':[sum(z['selected_emission_change'] for z in X) for X in [L,R]],'doubles':[sum(z['before']['last']==z['face'] for z in X) for X in [L,R]],'raw_map':raw,'effective_map':eff}
 return out

def make_path(job):
 k=job['key'];m=job['mode'];g=job['guard'];pl,sl=codec_trace(k,m,g,job['left']);pr,sr=codec_trace(k,m,g,job['right'])
 if job.get('right_relabel_left'):
  sr=relabel(sl,job['right_relabel_left'])
 if job.get('right_relabel_existing'):
  sr=relabel(sr,job['right_relabel_existing'])
 if 'override_left' in job:sl=deepcopy(job['override_left'])
 if 'override_right' in job:sr=deepcopy(job['override_right'])
 tl,el=codec_trace(k,m,g,job['suffix'],sl);tr,er=codec_trace(k,m,g,job['suffix'],sr)
 return {'id':job['id'],'job':job,'prefix_trace_left':pl,'prefix_trace_right':pr,'start_left':sl,'start_right':sr,'suffix_trace_left':tl,'suffix_trace_right':tr,'end_left':el,'end_right':er,'measure':measure(tl,tr,k)}

# Explicitly nonphysical counter-only carrier, for disk/report sensitivity checks.
def instrument_path(job):
 x=job['left_cipher'];y=job['right_cipher'];assert len(x)==len(y)==len(job['suffix']);ms={}
 for b in [0,3]:
  if b>len(x):continue
  v=arrow_counter(x[b:],y[b:]);assert v['first_conflict']==kernel_counter(x[b:],y[b:])
  ms[str(b)]={'visited':v,'raw_bank_failure':None,'effective_bank_failure':None,'all_letter_conflict':None,'previous_raw_compatible':None,'histories_equal':None,'guard_activations':[0,0],'selected_changes':[0,0],'doubles':[0,0]}
 return {'id':job['id'],'job':job,'nonphysical':True,'measure':ms}

_physical_make_path=make_path
def make_path(job):
 return instrument_path(job) if job.get('kind')=='nonphysical_time_varying_labels' else _physical_make_path(job)
