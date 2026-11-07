"""Finite exact joint source/key constructor for the declared puzzle models.

CP-SAT enforces the literal encoder, source union, forks/mask/no-doubles and
histogram. The unchanged1054 detector is an exact lazy predicate: every failed
complete candidate is blocked by its full ciphertext (or invalid token source).
Only exhaustion of the unstrengthened model earns EXACT_UNSAT. Guided strata
are witness searches and can never exclude the larger grammar.
"""
from sd1151_models import *
from ortools.sat.python import cp_model as cp
N=83;W=4;BOOK_CHARS=16000
GRAMMAR=dict(w=W,book_prefix_characters=BOOK_CHARS,tiling='Each body is tiled by length4windows, with the final piece length4..7; every piece is any verbatim window in the first16000normalizedcharacters of any book in the frozen pool. All seam coordinates and window offsets are disclosed. Nomenclators use token windows of >=4tokens and require canonical greedy retokenization; expanded A27character length is reported separately.',free='Any A27source with the pinned copy/fork/mask union. Nomenclators use the original token-count framing, requiring canonical greedy expansion to A27.',scope='Finite declared grammar only. A NAT UNSAT does not exclude continuous natural language or other books/tilings.')
def pinned_extra(path):
 dst=P/path
 if not dst.exists():
  dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(subprocess.check_output(['git','show',PIN+':'+path]))
 return dst
def book_pool(ids=None):
 rows=read(R/'SOURCES1151.json')['books'];return [r['book'] for r in rows] if ids is None else ids
@lru_cache(None)
def windows(name,ids,length):
 vals={}
 for bid in ids:
  text=(G/f'books/PG{bid}.txt').read_text()[:BOOK_CHARS]
  v=M97['tokenize'](name,text) if name.startswith('N_') else [ABC.index(c) for c in text]
  for t in range(len(v)-length+1):vals.setdefault(tuple(v[t:t+length]),(bid,t))
 return tuple(vals),vals
class Builder:
 def __init__(self,name,grammar='G_FREE',fixed_key=None,observed=None,book_ids=None,guide=False,lengths=None,reduced=False,source_A=None,contract=True,encode_flat=False,enforce_union=True):
  self.name=name;self.grammar=grammar;self.fixed=fixed_key;self.m=cp.CpModel();self.guide=guide;self.reduced=reduced
  self.lengths=L if lengths is None else lengths;self.h=max(self.lengths);self.n=83;self.serial=0;self.key={};self.keyvars=[];self.seams=[];self.book_ids=tuple(book_pool(book_ids)) if grammar=='G_NAT' else ()
  A=source_A or (83 if name.startswith('N_') else 27);self.A=A
  if reduced or not enforce_union:
   self.classes=[list(range(sum(self.lengths[:b]),sum(self.lengths[:b+1]))) for b in range(len(self.lengths))];self.neq=[]
  else:self.classes,self.neq=union_geometry()
  roots=sorted(set(sum(self.classes,[])));self.av={r:self.var(0,A-1,'a') for r in roots};self.aa=[[self.av[r] for r in row] for row in self.classes]
  for r,q in self.neq:self.m.Add(self.av[r]!=self.av[q])
  if grammar=='G_NAT':
   for b,row in enumerate(self.aa):
    t=0
    while t<len(row):
     length=min(W,len(row)-t)
     if len(row)-t-W<W:length=len(row)-t
     assert length>=W
     domain,_=windows(name,self.book_ids,length);assert domain,'No windows in declared pool'
     self.m.AddAllowedAssignments(row[t:t+length],domain);self.seams.append((b,t,length));t+=length
  self.raw=self.compiler()
  sigma=self.key.get('sigma') if isinstance(self.key,dict) else None
  self.gg=[]
  for b,row in enumerate(self.raw):
   rr=[]
   for t,z in enumerate(row):
    y=z if name=='D_DIFFERENCE' or t<49 or name in ('QROW','TRIROW') else self.element(z,M97['chart'](b),'chart')
    if sigma is not None:y=self.element(y,sigma,'sigma')
    if name.startswith('CK_'):y=self.mod(y+self.cuts[b] if name!='CK_DELAY49_CT_LAST' or t>=49 else y,83,'cut')
    rr.append(y)
   self.gg.append(rr)
  if observed is not None:
   for rr,cy in zip(self.gg,observed):
    for x,y in zip(rr,cy):self.m.Add(x==y)
  if contract:
   if reduced:
    for rr in self.gg:
     for a,b in zip(rr,rr[1:]):self.m.Add(a!=b)
   else:
    for rr in self.gg:
     for a,b in zip(rr,rr[1:]):self.m.Add(a!=b)
    for i,j,f in TREE:
     for t in range(f):self.m.Add(self.gg[i][t]==self.gg[j][t])
     self.m.Add(self.gg[i][f]!=self.gg[j][f])
    for t,e in enumerate(MASK):self.m.Add(self.gg[0][t]==self.gg[1][t]) if e else self.m.Add(self.gg[0][t]!=self.gg[1][t])
    if encode_flat:self.histogram()
    if guide:self.copy_guide()
 def var(self,lo,hi,tag):
  self.serial+=1;return self.m.NewIntVar(lo,hi,f'{tag}{self.serial}')
 def eq(self,x,y):
  q=self.m.NewBoolVar(f'e{self.serial}');self.serial+=1;self.m.Add(x==y).OnlyEnforceIf(q);self.m.Add(x!=y).OnlyEnforceIf(q.Not());return q
 def mod(self,x,n,tag='mod'):
  if isinstance(x,int):return x%n
  v=self.var(0,n-1,tag);self.m.AddModuloEquality(v,x,n);return v
 def element(self,index,arr,tag='el'):
  if isinstance(index,int):return arr[index]
  v=self.var(0,max(arr) if all(isinstance(a,int) for a in arr) else 6888,tag);self.m.AddElement(index,arr,v);return v
 def field(self,k,lo,hi,shape=None):
  if self.fixed is not None:
   return self.fixed[k] if isinstance(self.fixed,dict) else self.fixed
  if shape is None:
   v=self.var(lo,hi,k);self.keyvars.append(v)
  else:v=[self.field(k+'_'+str(i),lo,hi) for i in range(shape)]
  return v
 def perm(self):
  if self.fixed is not None:return self.fixed['sigma']
  if not getattr(self,'has_observed',False):return list(range(83))
  v=self.field('sigma',0,82,83);self.m.AddAllDifferent(v);return v
 def compiler(self):
  name=self.name;out=[]
  if name.startswith(('H_','N_','T_')) or name in ('B_RUNNING','D_DIFFERENCE'):self.key['sigma']=self.perm()
  if name=='T_POLY':self.key['coefficients']=([self.var(1,82,'u'),self.var(0,82,'v'),self.var(0,82,'w')] if self.fixed is None else self.fixed['coefficients']);self.keyvars+=self.key['coefficients'] if self.fixed is None else []
  if name=='H_IID':self.key['tape']=self.field('tape',0,11,sum(L))
  if name.startswith('F'):
   width=4 if name=='F_WIDE' else 2;modulus=83**(width//2);rounds=3 if name=='F3' else 2
   self.key['tables']=[(self.fixed['tables'][r] if self.fixed is not None else [self.var(0,modulus-1,'f') for _ in range(modulus)]) for r in range(rounds)]
   if self.fixed is None:self.keyvars+=sum(self.key['tables'],[])
  stream=None
  if name.startswith('CA_'):stream=self.ca()
  if name=='B_RUNNING':
   tape=M97['book_tape']();size=len(tape)
   if self.fixed is None:
    off=self.var(0,size-1,'off');stride=self.m.NewIntVarFromDomain(cp.Domain.FromValues([i for i in range(1,size) if math.gcd(i,size)==1]),'stride');self.keyvars += [off,stride]
   else:off=self.fixed['offset'];stride=self.fixed['stride']
   self.key.update(offset=off,stride=stride);stream=[self.element(self.mod(off+t*stride,size,'addr'),tape) for t in range(self.h)]
  if name=='B_ADDRESS':
   # Offset is an exact finite outer branch, supplied by solve(); no offset is excluded on a branch cap.
   assert self.fixed is not None and 'offset' in self.fixed
   off=self.fixed['offset'];bank_=M97['addresses'](off);u=self.fixed.get('u');v=self.fixed.get('v')
   if u is None:u=self.var(1,82,'u');v=self.var(0,82,'v');self.keyvars += [u,v]
   self.key.update(offset=off,u=u,v=v)
  if name.startswith('CK_') or name[:2] in ('C_','E_','P_'):
   self.d=descriptor(name);self.key=[self.var(0,82,'dial') for _ in range(49)] if self.fixed is None else self.fixed;self.keyvars += self.key if self.fixed is None else []
  if name in ('QROW','TRIROW'):
   self.key=[self.var(1,82,'k'),self.var(0,81,'u'),self.var(0,81,'v'),self.var(0,82,'q')] if self.fixed is None else self.fixed;self.keyvars+=self.key if self.fixed is None else []
   k,u,v,q=self.key;prev_lookup=[]
   for b in range(27):
    t1=self.var(0,81*676,'ub');t2=self.var(0,81*676,'vb')
    self.m.Add(t1==u*(b if name=='QROW' else b*(b+1)//2));self.m.Add(t2==v*(b*b if name=='QROW' else b%3));prev_lookup.append(self.mod(t1+t2,82))
  self.cuts=[]
  for b,row in enumerate(self.aa):
   rr=[];prev=0;counts=[0]*27
   if name.startswith('F'):
    for t in range(0,len(row)//width*width,width):
     x,y=(83*row[t]+row[t+1],83*row[t+2]+row[t+3]) if width==4 else row[t:t+2]
     for table in self.key['tables']:x,y=y,self.mod(x+self.element(y,table),modulus)
     if width==4:
      xh=self.var(0,82,'hi');yh=self.var(0,82,'hi');self.m.AddDivisionEquality(xh,x,83);self.m.AddDivisionEquality(yh,y,83)
      rr += [xh,self.mod(x,83),yh,self.mod(y,83)]
     else:rr += [x,y]
    rr+=row[len(row)//width*width:];out.append(rr);continue
   history=[];phase_counter=0
   if name.startswith('CK_'):
    variant=name[3:];cut=0
    if b:
     previous=out[-1];source=self.aa[b-1]
     # previous here is prechart/precut: obtain exact emitted glyph expressions.
     pg=[]
     for t,z in enumerate(previous):
      g=z if t<49 else self.element(z,M97['chart'](b-1),'pc')
      g=self.mod(g+self.cuts[-1],83) if variant!='DELAY49_CT_LAST' or t>=49 else g;pg.append(g)
     if variant in ('CT_LAST','DELAY49_CT_LAST'):cut=pg[-1]
     elif variant=='CT_TAIL4':cut=self.mod(sum(pg[-4:]),83)
     elif variant=='CT_SUM':cut=self.mod(sum(pg),83)
     elif variant=='CT_FIRST':cut=pg[0]
     elif variant=='PT_LAST':cut=source[-1]
     elif variant=='PT_TAIL4':cut=self.mod(sum(source[-4:]),83)
     elif variant=='PT_SUM':cut=self.mod(sum(source),83)
    self.cuts.append(cut)
   for t,a in enumerate(row):
    if name in ('H_CYCLE','H_CONTEXT','B_ADDRESS'):
     choices=[]
     for j in range(27):
      qj=self.eq(a,j);size=4 if j<2 else 3
      if name=='B_ADDRESS':site=self.element(counts[j],bank_[j])
      else:site=(0 if j==0 else 4 if j==1 else 8+3*(j-2))+counts[j]
      choices.append((qj,site));new=self.var(0,size-1,'cnt')
      inc=1+(prev if name=='H_CONTEXT' else 0);update=self.mod(counts[j]+inc,size)
      self.m.Add(new==update).OnlyEnforceIf(qj);self.m.Add(new==counts[j]).OnlyEnforceIf(qj.Not());counts[j]=new
     z=self.var(0,82,'site')
     for qj,site in choices:self.m.Add(z==site).OnlyEnforceIf(qj)
     if name=='B_ADDRESS':
      prod=self.var(0,82*82,'prod');self.m.AddMultiplicationEquality(prod,[z,u]);z=self.mod(prod+v,83)
    elif name=='H_IID':
     choice=self.key['tape'][sum(L[:b])+t];z=self.var(0,82,'iid')
     self.m.AddAllowedAssignments([a,choice,z],[(j,r,(0 if j==0 else 4 if j==1 else 8+3*(j-2))+(r%(4 if j<2 else 3))) for j in range(self.A) for r in range(12)])
    elif name.startswith('N_'):z=a
    elif name.startswith('T_'):
     h=t if name=='T_LINEAR' else sum(c*pow(t,j+1,83) for j,c in enumerate(self.key['coefficients']))
     z=self.mod(a+h,83)
    elif stream is not None:z=self.mod(a+stream[t],83)
    elif name in ('QROW','TRIROW'):
     h=self.element(prev,prev_lookup);rank=self.mod(a+h,82);product=self.var(1,82*82,'prod');self.m.AddMultiplicationEquality(product,[k,rank+1]);z=self.mod((q if t==0 else rr[-1])+product,83)
    elif name.startswith('CK_'):
     variant=name[3:];shift=(sum(self.lengths[:b])%49 if variant=='ROTATE_LENGTH' else self.lengths[b-1]%49 if variant=='PT_REPLAY' and b else 1 if variant=='CT_REPLAY_ONE' and b else 0)
     phase=t%49 if t<49 else (t-[54,57,60,50,52,54,56,58,60][b])%49
     base=self.element(a,PD['bank'](0));z=self.mod(base+self.key[(phase+shift)%49],83)
    elif name[:2] in ('C_','E_','P_'):
     d=self.d;mode=d['mode'];src=d['source'];phase=t if t<49 else 0
     hs=row if src=='P' else history
     if t>=49:
      if src=='P':
       if mode in (0,2) and t>=50:phase=hs[t-1] if mode==0 else self.mod(3*hs[t-1]+1,49)
       elif mode in (1,3) and t>=51:
        if mode==1:phase=self.mod(hs[t-1]+2*hs[t-2],49)
        else:
         phase=self.var(0,48,'xor');self.m.AddAllowedAssignments([hs[t-1],hs[t-2],phase],[(x,y,(x^y)%49) for x in range(self.A) for y in range(self.A)])
      else:
       if mode==0 and t>=51:phase=self.eq(hs[t-1],hs[t-2])
       elif mode==1 and t>=52:phase=2*self.eq(hs[t-1],hs[t-3])
       elif mode==2 and t>=52:
        x=self.eq(hs[t-1],hs[t-2]);y=self.eq(hs[t-2],hs[t-3]);z0=self.m.NewBoolVar('both'+str(self.serial));self.serial+=1;self.m.Add(z0<=x);self.m.Add(z0<=y);self.m.Add(z0>=x+y-1);phase=3*z0
       elif mode==3:phase=(self.eq(hs[t-1],hs[t-2]) if t>=51 else 0)+(2*self.eq(hs[t-2],hs[t-3]) if t>=52 else 0)
       if src=='E':phase_counter=self.mod(phase_counter+phase,49);phase=phase_counter
     selected=self.element(phase if isinstance(phase,int) else self.linear_index(phase,0,48),self.key)
     z=self.mod(self.element(a,PD['bank'](d['bank_recipe']))+selected,83);history.append(z)
    else:
     assert name=='D_DIFFERENCE';z=self.mod(a-prev+83,83)
    rr.append(z);prev=a
   out.append(rr)
  return out
 def linear_index(self,x,lo,hi):
  if isinstance(x,int):return x
  v=self.var(lo,hi,'idx');self.m.Add(v==x);return v
 def ca(self):
  name=self.name
  if name=='CA_LINEAR':
   from sd1151_linear import basis_from_state
   if self.fixed is None:
    basis=self.field('stream_basis',0,82,83);self.key['stream_basis']=basis
   else:
    self.key['state']=self.fixed['state'];basis=basis_from_state(self.fixed['state'])
   return [self.mod(pow(6,t//83,83)*basis[t%83],83) for t in range(self.h)]
  size=82 if name=='CA_REV' else 83
  state=self.field('state',0,1 if name=='CA_RULE30' else 82,size);self.key['state']=state
  old,z=(state[:41],state[41:]) if name=='CA_REV' else (None,state);out=[]
  for t in range(self.h):
   out.append(self.mod(sum((1<<(6-j))*z[j] for j in range(7)),83) if name=='CA_RULE30' else z[0])
   if t==self.h-1:break
   if name=='CA_RULE30':
    nz=[]
    for j in range(83):
     v=self.var(0,1,'bit');self.m.AddAllowedAssignments([z[(j-1)%83],z[j],z[(j+1)%83],v],[(a,b,c,(30>>(4*a+2*b+c))&1) for a,b,c in itertools.product(range(2),repeat=3)]);nz.append(v)
   else:
    size=len(z);nz=[self.mod((old[j]+self.element(z[j],[(a*a)%83 for a in range(83)]) if name=='CA_REV' else 2*z[j])+z[(j-1)%size]+3*z[(j+1)%size],83) for j in range(size)]
   old,z=z,nz
  return out
 def histogram(self):
  values=sum(self.gg,[]);Ntot=len(values);squares=[]
  for g in range(83):
   bits=[self.eq(x,g) for x in values];c=self.var(1,35,'count');self.m.Add(c==sum(bits));sq=self.var(1,35*35,'square');self.m.AddElement(c,[j*j for j in range(36)],sq);squares.append(sq)
  self.m.Add(83*sum(squares)<=Ntot*(Ntot+180))
 def copy_guide(self):
  for i,s,j,t,n in COPIES:
   perm=[self.var(0,82,'transport') for _ in range(83)];self.m.AddAllDifferent(perm)
   for k in range(n):self.m.AddElement(self.gg[i][s+k],perm,self.gg[j][t+k])
 def keyvalue(self,solver):
  def cv(x):
   if isinstance(x,dict):return {k:cv(v) for k,v in x.items()}
   if isinstance(x,list):return [cv(v) for v in x]
   return x if isinstance(x,int) else solver.Value(x)
  key=cv(self.key)
  if self.name=='CA_LINEAR' and 'stream_basis' in key:
   from sd1151_linear import state_from_basis
   return dict(state=state_from_basis(key['stream_basis']))
  return key
 def values(self,s):return [[s.Value(a) for a in row] for row in self.aa],[[a if isinstance(a,int) else s.Value(a) for a in row] for row in self.gg]
 def nogood(self,ct):
  self.m.AddForbiddenAssignments(sum(self.gg,[]),[sum(ct,[])])

def validate_source(name,pt,grammar,ids):
 if name.startswith('N_'):
  lex=M97['lexicon'](name)
  if any(M97['tokenize'](name,''.join(lex[a] for a in row))!=row for row in pt):return False
 if grammar=='G_NAT':
  for row in pt:
   t=0
   while t<len(row):
    n=W if len(row)-t>=2*W else len(row)-t
    if tuple(row[t:t+n]) not in windows(name,tuple(ids),n)[1]:return False
    t+=n
 return True

def solve(name,grammar='G_FREE',seconds=30,fixed_key=None,observed=None,book_ids=None,guide=True,full_contract=True,outfile=None,encode_flat=False,source_union=True):
 tick=time.monotonic();book_ids=book_pool(book_ids) if grammar=='G_NAT' else [];failures=[];attempts=0;branch_keys=[fixed_key]
 if name=='D_DIFFERENCE' and full_contract:return dict(verdict='EXACT_UNSAT',grammar=grammar,proof='53reachable<83required',seconds=time.monotonic()-tick)
 if name=='B_ADDRESS' and fixed_key is None:
  # Deterministic exhaustive outer offset order, not a random-key replacement.
  branch_keys=({'offset':i} for i in range(len(M97['corpus']())))
 unstrengthened_exhausted=True
 for branch,fk in enumerate(branch_keys):
  remain=seconds-(time.monotonic()-tick)
  if remain<=0:break
  b=Builder(name,grammar,fixed_key=fk,book_ids=book_ids,guide=guide,contract=full_contract,encode_flat=encode_flat,enforce_union=source_union)
  # Only a global output relabelling is fixed in source construction. Decoder keeps the full permutation.
  if observed is not None:
   if isinstance(b.key,dict) and 'sigma' in b.key:
    # Rebuild with observed flag rather than replace an already used fixed permutation.
    b=build_observed(name,grammar,fk,observed,book_ids,guide,full_contract,source_union)
   else:
    for rr,cy in zip(b.gg,observed):
     for a,g in zip(rr,cy):b.m.Add(a==g)
  while time.monotonic()-tick<seconds:
   remain=seconds-(time.monotonic()-tick);s=cp.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=max(.001,remain);s.parameters.random_seed=1151
   validation=b.m.Validate();assert not validation,(name,validation)
   status=s.Solve(b.m)
   if status==cp.INFEASIBLE:
    if guide:unstrengthened_exhausted=False
    break
   if status not in (cp.OPTIMAL,cp.FEASIBLE):unstrengthened_exhausted=False;break
   attempts+=1;pt,ct=b.values(s);key=b.keyvalue(s);inverse_check(name,key,pt,ct)
   source_ok=validate_source(name,pt,grammar,book_ids)
   try:ms=contract_measures(ct) if full_contract else None
   except MetricCap:return dict(verdict='CAP',grammar=grammar,seconds=time.monotonic()-tick,candidates=attempts,scope='Exact detector query exceeded its guard; candidate unresolved, not rejected.')
   ok=source_ok and (all(checks(ms).values()) if full_contract else True)
   if ok:
    provenance=[]
    if grammar=='G_NAT':
     for bb,t,n in b.seams:
      bid,pos=windows(name,tuple(book_ids),n)[1][tuple(pt[bb][t:t+n])];provenance.append(dict(body=bb,start=t,length=n,book=bid,offset=pos))
    witness=dict(name=name,key=key,plaintext=pt,ciphertext=ct,grammar=grammar,windows=provenance,metrics=ms,checks=checks(ms) if ms else None,expanded_characters=sum(len(M97['lexicon'](name)[a]) for row in pt for a in row) if name.startswith('N_') else sum(map(len,pt)))
    path=Path(outfile) if outfile else G/f'witnesses/{name}_{grammar}.json';write(path,witness)
    return dict(verdict='WITNESS',grammar=grammar,seconds=time.monotonic()-tick,candidates=attempts,failed_candidates=failures,artifact=pin(path),guide=guide,windows=len(provenance),metrics=ms)
   failures.append(dict(source_ok=source_ok,failed=[k for k,v in checks(ms).items() if not v] if ms else []))
   if not source_ok:b.m.AddForbiddenAssignments(sum(b.aa,[]),[sum(pt,[])])
   else:b.nogood(ct)
  else:unstrengthened_exhausted=False
  if name!='B_ADDRESS':
   if unstrengthened_exhausted and not guide:return dict(verdict='EXACT_UNSAT',grammar=grammar,seconds=time.monotonic()-tick,candidates=attempts,failed_candidates=failures,proof='CP-SAT exhausted every encoded key/source; exact1054lazy failures all blocked.')
   break
 else:
  if unstrengthened_exhausted and not guide:return dict(verdict='EXACT_UNSAT',grammar=grammar,seconds=time.monotonic()-tick,candidates=attempts,proof='Every public book offset and every CP key/source branch exhausted.')
 return dict(verdict='CAP',grammar=grammar,seconds=time.monotonic()-tick,candidates=attempts,failed_candidates=failures,guide=guide,solver_status=str(status) if 'status' in locals() else 'BUILD_CAP',scope='No rejection; guided UNSAT is only exhaustion of a sufficient witness stratum.' if guide else 'No rejection; exact search did not exhaust its finite domain.')

def build_observed(name,grammar,fk,observed,book_ids,guide,contract,source_union=True):
 class ObservedBuilder(Builder):
  has_observed=True
 return ObservedBuilder(name,grammar,fixed_key=fk,observed=observed,book_ids=book_ids,guide=guide,contract=contract,enforce_union=source_union)
