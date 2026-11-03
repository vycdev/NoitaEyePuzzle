"""Local CFG companion to backward def-use; joins require agreement on all paths.
Unknown call results, escaped locals, and unresolved branches are not invented types.
"""
import collections
import capstone as c
from legacy_backward import canonical
class Flow:
 def __init__(self,rows,cfg,start,seeds,returns):
  self.rows=rows;self.cfg=cfg;self.start=start;self.seeds=seeds;self.returns=returns;self.states=[];self.edges=[];self.limit=False;self.compute()
 def r(self,i,n):return canonical(i.reg_name(n))
 def get(self,state,r):return state.get(r)
 def val(self,k,op,s):
  i=self.rows[k]
  if op.type==c.CS_OP_REG:return s.get(self.r(i,op.reg))
  if op.type==c.CS_OP_IMM:return ('NOT_GAME',op.imm,'constant '+hex(i.address))
  if op.type==c.CS_OP_MEM:
   m=op.mem
   if not m.base and not m.index and m.disp==self.cfg['slot'] and op.size==4:return ('GAME',0,'CFG singleton load '+hex(i.address))
   if i.reg_name(m.base)=='ebp' and not m.index and op.size==4:
    key='local:'+str(m.disp)
    return s.get(key)
  return None
 def put(self,s,key,val):
  if val is None:s.pop(key,None)
  else:s[key]=val
 def transfer(self,k,state):
  i=self.rows[k];m=i.mnemonic;op=i.operands;s=state.copy()
  if m=='call':
   t=op[0].imm if op and op[0].type==c.CS_OP_IMM else None
   for r in ('eax','ecx','edx'):s.pop(r,None)
   if t==self.cfg['getter'] or t in self.returns:s['eax']=('GAME',0,'CFG Game return '+hex(i.address)+' target '+hex(t))
   return s
  if m=='mov' and len(op)==2:
   if op[0].type==c.CS_OP_REG:
    d=self.r(i,op[0].reg)
    if op[0].size==4:self.put(s,d,self.val(k,op[1],state))
    else:s.pop(d,None)
    return s
   if op[0].type==c.CS_OP_MEM and i.reg_name(op[0].mem.base)=='ebp' and not op[0].mem.index:
    self.put(s,'local:'+str(op[0].mem.disp),self.val(k,op[1],state) if op[0].size==4 else None);return s
  if m=='lea' and len(op)==2 and op[0].type==c.CS_OP_REG:
   d=self.r(i,op[0].reg);mem=op[1].mem;b=self.r(i,mem.base) if mem.base else '';v=state.get(b)
   if b in ('esp','ebp'):v=('NOT_GAME',None,'CFG current stack address '+hex(i.address))
   elif not mem.base and not mem.index:v=('NOT_GAME',mem.disp,'CFG absolute address '+hex(i.address))
   elif v and not mem.index and v[1] is not None:v=(v[0],v[1]+mem.disp,v[2])
   else:v=None
   self.put(s,d,v);return s
  if m in ('add','sub') and len(op)==2 and op[0].type==c.CS_OP_REG:
   d=self.r(i,op[0].reg);v=state.get(d)
   if v and v[1] is not None and op[1].type==c.CS_OP_IMM:self.put(s,d,(v[0],v[1]+op[1].imm*(1 if m=='add' else -1),v[2]))
   else:s.pop(d,None)
   return s
  if m=='xor' and len(op)==2 and op[0].type==op[1].type==c.CS_OP_REG and op[0].reg==op[1].reg:
   self.put(s,self.r(i,op[0].reg),('NOT_GAME',0,'CFG zero register '+hex(i.address)));return s
  for r in i.regs_access()[1]:
   name=self.r(i,r)
   if name not in ('esp','ebp','eflags'):s.pop(name,None)
  return s
 def compute(self):
  rows=self.rows;n=len(rows);index={i.address:k for k,i in enumerate(rows)};succ=[]
  for k,i in enumerate(rows):
   m=i.mnemonic;op=i.operands;edges=[]
   if not (m=='jmp' or m.startswith('ret') or m in ('int3','ud2','hlt')) and k+1<n:edges.append(k+1)
   if (m.startswith('j') or m.startswith('loop')) and op and op[0].type==c.CS_OP_IMM and op[0].imm in index:edges.append(index[op[0].imm])
   succ.append(edges)
  self.edges=succ;states=[None]*n
  if not n:self.states=states;return
  initial={}
  for r,v in self.seeds.items():
   if r.startswith('arg'):initial['local:'+str(8+4*int(r[3:]))]=('GAME',v.get('delta',0),'CFG seeded '+v['evidence'])
   else:initial[r]=('GAME',v.get('delta',0),'CFG seeded '+v['evidence'])
  if self.start==self.cfg['ctor']:initial['ecx']=('GAME',0,'CFG constructor this '+hex(self.start))
  states[0]=initial;q=collections.deque([0]);pending={0};steps=0
  while q:
   k=q.popleft();pending.discard(k);steps+=1
   if steps>max(10000,30*n):self.limit=True;break
   out=self.transfer(k,states[k])
   for j in succ[k]:
    old=states[j]
    if old is None:new=out.copy()
    else:new={r:v for r,v in old.items() if r in out and v[:2]==out[r][:2]}
    if old!=new:
     states[j]=new
     if j not in pending:q.append(j);pending.add(j)
  self.states=states;self.steps=steps
 def reg(self,k,r):
  if self.limit:return ('UNKNOWN',None,'CFG iteration cap')
  if r in ('esp','ebp'):return ('NOT_GAME',None,'CFG stack base')
  if k>=len(self.states):return ('UNKNOWN',None,'CFG outside function')
  s=self.states[k]
  return s.get(canonical(r),('UNKNOWN',None,'CFG unresolved input/join')) if s is not None else ('UNKNOWN',None,'CFG unreachable candidate')
