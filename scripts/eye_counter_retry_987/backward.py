"""Conservative local x86 pointer origins, including spilled Game pointers.
The result records uncertainty rather than assigning a type from an offset alone.
"""
import capstone as c
from legacy_backward import canonical
U=('UNKNOWN',None,'no proved Game origin')
def regname(i,r):return canonical(i.reg_name(r))
def offsets(rows):
 es=0;bp=None;out=[]
 for i in rows:
  out.append((es,bp));op=i.operands;m=i.mnemonic
  if m=='push':es=es-4 if es is not None else None
  elif m=='pop':es=es+4 if es is not None else None
  elif m=='mov' and len(op)==2 and op[0].type==c.CS_OP_REG and op[1].type==c.CS_OP_REG:
   d,s=regname(i,op[0].reg),regname(i,op[1].reg)
   if d=='ebp' and s=='esp':bp=es
   elif d=='esp' and s=='ebp':es=bp
  elif m in ('add','sub') and len(op)==2 and op[0].type==c.CS_OP_REG and regname(i,op[0].reg)=='esp':
   es=(es+(1 if m=='add' else -1)*op[1].imm) if es is not None and op[1].type==c.CS_OP_IMM else None
  elif m=='and' and op and op[0].type==c.CS_OP_REG and regname(i,op[0].reg)=='esp':es=None
  elif m=='leave':es=bp+4 if bp is not None else None;bp=None
 return out
class Trace:
 def __init__(self,rows,cfg,start,seeds=None,returns=None):
  self.rows=rows;self.cfg=cfg;self.start=start;self.seeds=seeds or {};self.returns=returns or {};self.off=offsets(rows);self.cache={};self.active=set();self.flow=None
  self.branch_prefix=[False]
  for i in rows:self.branch_prefix.append(self.branch_prefix[-1] or i.mnemonic.startswith('j') or i.mnemonic.startswith('loop'))
 def stackkey(self,k,mem):
  if mem.index:return None
  b=self.rows[k].reg_name(mem.base)
  if b=='ebp':return ('bp',mem.disp)
  if b=='esp' and self.off[k][0] is not None:return ('sp',self.off[k][0]+mem.disp)
  return None
 def reg(self,k,r,depth=0):
  r=canonical(r);key=(k,r)
  if r in ('esp','ebp'):return ('NOT_GAME',None,'current stack frame')
  if key in self.cache:return self.cache[key]
  if depth>48 or key in self.active:return ('UNKNOWN',None,'def-use recursion bound')
  self.active.add(key);out=self._reg(k,r,depth);self.active.remove(key)
  if k<len(self.rows):
   if self.flow is None:
    from cfgflow import Flow
    self.flow=Flow(self.rows,self.cfg,self.start,self.seeds,self.returns)
   alt=self.flow.reg(k,r)
   if alt[0]!='UNKNOWN':out=alt
   elif self.branch_prefix[k]:
    # A textual last definition can be bypassed by an incoming branch.
    # The CFG join is authoritative when that possibility exists.
    out=alt
  self.cache[key]=out;return out
 def _reg(self,k,r,depth):
  for j in range(k-1,-1,-1):
   i=self.rows[j];op=i.operands;m=i.mnemonic
   if not i.id:return ('UNKNOWN',None,'data boundary '+hex(i.address))
   if m.startswith('j') or m.startswith('ret') or m in ('int3','int','leave'):
    return ('UNKNOWN',None,'control-flow boundary '+hex(i.address))
   if m=='call':
    t=op[0].imm if op and op[0].type==c.CS_OP_IMM else None
    if r=='eax' and (t==self.cfg['getter'] or t in self.returns):return ('GAME',0,'return Game from '+hex(t)+' at '+hex(i.address))
    if r in ('eax','ecx','edx'):return ('UNKNOWN',None,'call-clobbered '+r+' at '+hex(i.address))
   writes={regname(i,x) for x in i.regs_access()[1]}
   if r not in writes:continue
   if m=='mov' and len(op)==2 and op[0].type==c.CS_OP_REG and op[0].size==4:return self.value(j,op[1],depth+1)
   if m=='lea' and len(op)==2 and op[1].type==c.CS_OP_MEM:
    mem=op[1].mem
    if mem.index:return ('UNKNOWN',None,'indexed address '+hex(i.address))
    if not mem.base:return ('NOT_GAME',mem.disp,'absolute address '+hex(i.address))
    v=self.reg(j,i.reg_name(mem.base),depth+1)
    if v[0]=='GAME':return (v[0],v[1]+mem.disp,v[2]+'; lea '+hex(i.address))
    return v
   if m in ('add','sub') and len(op)==2 and op[1].type==c.CS_OP_IMM:
    v=self.reg(j,r,depth+1)
    if v[0]=='GAME':return ('GAME',v[1]+op[1].imm*(1 if m=='add' else -1),v[2]+'; adjusted '+hex(i.address))
    return v
   if m=='pop' and op and op[0].size==4 and self.off[j][0] is not None:
    return self.slot(j,('sp',self.off[j][0]),depth+1)
   if m=='xor' and len(op)==2 and op[1].type==c.CS_OP_REG and regname(i,op[0].reg)==regname(i,op[1].reg):return ('NOT_GAME',0,'zero register '+hex(i.address))
   return ('UNKNOWN',None,'unsupported definition '+hex(i.address)+' '+m+' '+i.op_str)
  if r in self.seeds:return ('GAME',self.seeds[r].get('delta',0),'interprocedural '+self.seeds[r]['evidence'])
  if r=='ecx' and self.start==self.cfg['ctor']:return ('GAME',0,'constructor this at '+hex(self.start))
  return U
 def value(self,k,op,depth=0):
  i=self.rows[k]
  if op.type==c.CS_OP_REG:return self.reg(k,i.reg_name(op.reg),depth+1)
  if op.type==c.CS_OP_IMM:return ('NOT_GAME',op.imm,'immediate '+hex(i.address))
  if op.type==c.CS_OP_MEM:
   mem=op.mem
   if op.size==4 and not mem.base and not mem.index and mem.disp==self.cfg['slot']:return ('GAME',0,'singleton load '+hex(i.address))
   key=self.stackkey(k,mem)
   if key is not None and op.size==4:return self.slot(k,key,depth+1)
   return ('UNKNOWN',None,'pointer loaded from non-singleton memory '+hex(i.address))
  return U
 def slot(self,k,key,depth=0):
  if depth>48:return U
  for j in range(k-1,-1,-1):
   i=self.rows[j];op=i.operands;m=i.mnemonic
   if m.startswith('j') or m.startswith('ret'):return ('UNKNOWN',None,'spill crosses branch '+hex(i.address))
   if m=='mov' and len(op)==2 and op[0].type==c.CS_OP_MEM and self.stackkey(j,op[0].mem)==key:
    if op[0].size==4:
     v=self.value(j,op[1],depth+1);return (v[0],v[1],v[2]+'; spill '+hex(i.address))
    return ('UNKNOWN',None,'partial stack store')
   if m=='push' and key[0]=='sp' and self.off[j][0] is not None and self.off[j][0]-4==key[1]:
    v=self.value(j,op[0],depth+1);return (v[0],v[1],v[2]+'; push/pop '+hex(i.address))
  # EBP+8 is first stack argument for standard framed functions.
  arg=(key[1]-8)//4 if key[0]=='bp' else (key[1]-4)//4
  exact=key[1]>=8 and key[1]%4==0 if key[0]=='bp' else key[1]>=4 and key[1]%4==0
  seed=self.seeds.get('arg'+str(arg)) if exact else None
  return ('GAME',seed.get('delta',0),'interprocedural '+seed['evidence']) if seed else ('UNKNOWN',None,'unresolved local/argument '+str(key))
