"""Binary path index and deterministic binary mux; other finite tables unchanged."""
import inspect,textwrap,math

def node_count(k):
 size=1<<(k-1).bit_length();level=list(range(k))+[0]*(size-k);count=0;serial=k
 while len(level)>1:
  nxt=[]
  for lo,hi in zip(level[::2],level[1::2]):
   if lo==hi:nxt.append(lo)
   else:nxt.append(serial);serial+=1;count+=1
  level=nxt
 return count

def mux_class(sat):
 Base=sat.CNF
 class Mux(Base):
  def __init__(self,model):
   self.index_bits={};self.binary_values={};self.mux_nodes=0;self.index_links=0;super().__init__(model)
  def allocate_special(self,var):
   if not var.name.startswith('pathidx'):return False
   lo,hi=var.domain;assert lo==0
   self.index_bits[var.index]=[self.new() for _ in range(hi.bit_length())];self.values.append({});return True
  def bits(self,e,width):
   if not e.vars:return [self.true if e.offset>>k&1 else -self.true for k in range(width)]
   assert len(e.vars)==1 and e.coeffs==[1] and e.offset==0
   i=e.vars[0]
   if i not in self.binary_values:
    dom=self.domain(i);out=[]
    for k in range(max(dom).bit_length()):
     signs={v>>k&1 for v in dom}
     if len(signs)==1:out.append(self.true if 1 in signs else -self.true);continue
     bit=self.new();out.append(bit)
     for v,lit in dom.items():self.add([-lit,bit if v>>k&1 else -bit])
    self.binary_values[i]=out
   out=self.binary_values[i];assert len(out)<=width
   return out+[-self.true]*(width-len(out))
  def special(self,q):
   if q.has_linear():
    e=q.linear;selected=[i for i in e.vars if i in self.index_bits]
    if not selected:return False
    assert not q.enforcement_literal and len(selected)==1 and e.domain==[0,0]
    idx=selected[0];coeff=dict(zip(e.vars,e.coeffs));assert coeff[idx]==1 and len(coeff)==3
    others=[i for i in e.vars if i!=idx];nxt=next(i for i in others if coeff[i]==-1);token=next(i for i in others if i!=nxt);n=-coeff[token];assert n>1
    for p,lp in self.domain(token).items():
     for pos,lpos in self.domain(nxt).items():
      code=n*p+pos
      for k,bit in enumerate(self.index_bits[idx]):self.add([-lp,-lpos,bit if code>>k&1 else -bit]);self.index_links+=1
    return True
   if q.has_element():
    e=q.element
    if len(e.linear_index.vars)!=1 or e.linear_index.vars[0] not in self.index_bits:return False
    assert not q.enforcement_literal and e.linear_index.coeffs==[1] and e.linear_index.offset==0
    idx=e.linear_index.vars[0];selectors=self.index_bits[idx];k=len(e.exprs);width=max(self.domain(e.exprs[0].vars[0])).bit_length();inputs=[self.bits(x,width) for x in e.exprs];target=self.bits(e.linear_target,width);size=1<<len(selectors)
    assert size>=k
    for b in range(width):
     level=[x[b] for x in inputs]+[inputs[0][b]]*(size-k)
     for selector in selectors:
      out=[]
      for lo,hi in zip(level[::2],level[1::2]):
       if lo==hi:out.append(lo);continue
       z=self.new();self.mux_nodes+=1
       self.add([selector,-lo,z]);self.add([selector,lo,-z]);self.add([-selector,-hi,z]);self.add([-selector,hi,-z]);out.append(z)
      level=out
     assert len(level)==1;z=level[0];v=target[b];self.add([-z,v]);self.add([-v,z])
    return True
   return False
 src=getattr(sat,'_sync_source',None)
 if src is None:src=textwrap.dedent(inspect.getsource(Base.sync))
 old='vals=[x for lo,hi in zip(list(var.domain)[::2],list(var.domain)[1::2]) for x in range(lo,hi+1)]';assert src.count(old)==1
 src=src.replace(old,'if self.allocate_special(var):continue\n        '+old)
 old='g=[-self.boolean(i) for i in q.enforcement_literal]';assert src.count(old)==1
 src=src.replace(old,old+'\n        if self.special(q):continue')
 ns={};exec(src,sat.__dict__,ns);Mux.sync=ns['sync'];return Mux
