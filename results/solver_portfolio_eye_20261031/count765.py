print('765_COUNT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,math,copy
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
from adapter749 import install,module,make_case
from core765 import prepare,fast_add
from methods753 import compact_class,Tap
from count753 import arithmetic,general_source
from mux765 import mux_class,node_count
from types import SimpleNamespace as NS
class Sink:
 def __init__(self):self.count=0;self.digest=hashlib.sha256();self.literals=0
 def add_clause(self,row):
  import struct
  self.count+=1;self.literals+=len(row);self.digest.update(struct.pack('<I',len(row)));self.digest.update(struct.pack('<'+'i'*len(row),*row))
 def delete(self):pass

def count_base(model):
 qs=model.proto.constraints;tables=[q for q in qs if q.has_table()];base=arithmetic(NS(proto=NS(variables=model.proto.variables,constraints=[q for q in qs if not q.has_table()])))
 for q in tables:
  e=q.table;width=len(e.exprs);assert not e.negated and not q.enforcement_literal
  assert all(len(x.vars)==1 and x.coeffs==[1] and x.offset==0 for x in e.exprs)
  rows=len(e.values)//width;assert len(e.values)%width==0
  # Action recipe tables contain distinct full-domain permutation rows.
  base['sat_variables']+=rows;base['clauses']+=rows*width+1+sum(model.proto.variables[x.vars[0]].domain[1]-model.proto.variables[x.vars[0]].domain[0]+1 for x in e.exprs)
 return base

def count_mux(model,base):
 out=dict(base);variables=model.proto.variables;indices={v.index:v for v in variables if v.name.startswith('pathidx')};converted=set();families={'removed_index_domains':0,'removed_index_relations':0,'removed_onehot_path_elements':0,'binary_index_links':0,'binary_mux_gates':0,'mux_root_equalities':0,'binary_value_links':0};nsteps=0;constant=0
 for v in indices.values():
  k=v.domain[1]+1;b=(k-1).bit_length();out['sat_variables']+=b-k;families['removed_index_domains']+=1+math.comb(k,2)
 for q in model.proto.constraints:
  if q.has_linear() and any(i in indices for i in q.linear.vars):
   e=q.linear;idx=next(i for i in e.vars if i in indices);k=indices[idx].domain[1]+1;others=[variables[i] for i in e.vars if i!=idx];sizes=[v.domain[1]-v.domain[0]+1 for v in others];assert len(sizes)==2 and math.prod(sizes)==k
   out['sat_variables']-=k;families['removed_index_relations']+=4*k+sum(sizes)+1;families['binary_index_links']+=k*(k-1).bit_length()
  if q.has_element() and len(q.element.linear_index.vars)==1 and q.element.linear_index.vars[0] in indices:
   e=q.element;k=len(e.exprs);n=variables[e.exprs[0].vars[0]].domain[1]+1;b=(n-1).bit_length();isconst=not e.linear_target.vars;nsteps+=1;constant+=isconst
   families['removed_onehot_path_elements']+=k*n*(1 if isconst else 2);nodes=node_count(k)*b;out['sat_variables']+=nodes;families['binary_mux_gates']+=4*nodes;families['mux_root_equalities']+=b*(1 if isconst else 2)
   for x in [*e.exprs,e.linear_target]:
    if x.vars:converted.add(x.vars[0])
 for i in converted:
  v=variables[i];assert v.domain[0]==0;n=v.domain[1]+1;b=(n-1).bit_length();out['sat_variables']+=b;families['binary_value_links']+=n*b
 out['clauses']+=sum(-v if k.startswith('removed_') else v for k,v in families.items());out.update(path_steps=nsteps,constant_steps=constant,converted_finite_values=len(converted),families=families);return out

def build_compact(packet):
 c=install();sat=module('sat765_compactcount',D/'generated/code/sat555.py');import direct749;direct749.install(sat);fast_add(sat);norm,labels,h=sat.normalized(packet);K=compact_class(sat);n=packet['params']['n'];a=packet['params']['a'];E=K(norm,source=n<23)
 if n>=23:general_source(E)
 for b,row in enumerate(norm['ciphertext']):
  for t in range(min(2*n+1,len(row))):E.add_emission(b,t)
 E.model.add(E.R[0]==0);high=next(v for v in E.model.proto.variables if v.name==f'max{len(E.flat)-1}')
 for j in range(1,a-1):
  unused=E.model.new_bool_var(f'unused{j}');E.model.add(high<j).only_enforce_if(unused);E.model.add(high>=j).only_enforce_if(unused.Not());E.model.add(E.R[j]<E.R[j+1]).only_enforce_if(unused)
 return sat,E,norm

def small(n,a,m,tag):
 packet,ans,_=make_case(n,a,m,1,tag);save(f'generated/solver/packet{tag}.input.json',packet);c,sat,E,norm,labels,h=prepare(packet,'cadical195');model=E.model;base=count_base(model);mux=count_mux(model,base);emitted={}
 for kind in ['M1','M6']:
  sink=Sink();sat.Solver=lambda name='g4':sink;C=(sat.CNF if kind=='M1' else mux_class(sat))(model);w=time.monotonic();cpu=time.process_time();C.sync();actual=dict(clauses=C.clauses,sat_variables=C.next,literals=sink.literals,stream_sha256=sink.digest.hexdigest(),wall=time.monotonic()-w,cpu=time.process_time()-cpu);pred=base if kind=='M1' else mux
  assert all(actual[k]==pred[k] for k in ['clauses','sat_variables']),(n,kind,actual,pred);actual['calibrated']=True;emitted[kind]=actual
 return dict(N=n,A=a,m=m,tag=tag,L=sum(packet['params']['lengths']),M1=base,M6=mux,emitted=emitted,representation='original M1 recipe tables')

def target(n,a,m,tag):
 packet,_,_=make_case(n,a,m,1,tag);sat,E,norm=build_compact(packet);base=count_base(E.model);mux=count_mux(E.model,base);extra=constant=emissions=0
 for b,row in enumerate(norm['ciphertext']):
  last={v:t for t,v in enumerate(row)}
  for card,t in last.items():
   old=len(E.paths.get((b,card),[card]))-1;extra+=max(0,t-old);constant+=int(old==0 and t>0)
  emissions+=sum((b,t) not in E.emissions for t in range(len(row)))
 k=n*a;bi=(k-1).bit_length();bn=(n-1).bit_length();B=lambda v:1+math.comb(v,2);nodes=node_count(k)*bn
 basefull=dict(sat_variables=base['sat_variables']+extra*n*(1+2*a),clauses=base['clauses']+extra*(B(n)+B(k)+4*k+a+n+1)+(2*extra-constant)*a*n*n+emissions*2*a*n)
 if n<83:assert extra==0
 mf=dict(sat_variables=mux['sat_variables']+extra*(n+bi+nodes)+(extra-constant)*bn,clauses=mux['clauses']+extra*(B(n)+k*bi+4*nodes)+(2*extra-constant)*bn+(extra-constant)*n*bn+emissions*2*a*n)
 families={'unchanged_initial_nonpath':base['clauses']-sum(mux['families'][x] for x in ['removed_index_domains','removed_index_relations','removed_onehot_path_elements']), 'onehot_added_path_positions':extra*B(n), 'binary_index_links':mux['families']['binary_index_links']+extra*k*bi,'binary_mux_gates':mux['families']['binary_mux_gates']+extra*4*nodes,'mux_root_equalities':mux['families']['mux_root_equalities']+(2*extra-constant)*bn,'binary_value_links':mux['families']['binary_value_links']+(extra-constant)*n*bn,'additional_reader_elements':emissions*2*a*n}
 assert sum(families.values())==mf['clauses']
 return dict(N=n,A=a,m=m,tag=tag,L=sum(packet['params']['lengths']),M1=basefull,M6=mf,initial_M1=base,initial_M6=mux,added_steps=extra,new_constant_steps=constant,path_steps=E.path_steps+extra,clause_families=families,largest=max(families,key=families.get),largest_formula='4 * ceil(log2 N) * mux_nodes(AN) * path_steps',representation='753 compact action table, identical count comparator',required_path_index_domain=k,guard=999,input_sha256=__import__('model518').sha(packet),emitted=False)

if __name__=='__main__':
 clock('stage3_counts_before');rows=[]
 for n,a,m in [(7,3,1),(9,3,2),(11,4,2),(13,4,3)]:
  clock('count_'+str(n)+'_before');rows.append(small(n,a,m,765330000+n));save('COUNTS_SMALL.json',dict(rows=rows,status='RUNNING'));clock('count_'+str(n)+'_checkpoint')
 save('COUNTS_SMALL.json',dict(rows=rows,status='PASS'))
 full=[]
 for n,a,m,tag in [(17,6,3,765330017),(23,7,4,765330023),(83,27,16,753330083)]:
  full.append(target(n,a,m,tag));save('COUNTS_TARGET.json',dict(rows=full,status='RUNNING'))
 end=full[-1];assert end['M1']['clauses']==88108488218;count=end['M6']['clauses'];label='MUX_WRITABLE' if count<=10**9 else 'MUX_REDUCES' if 10*count<=88108488218 else 'MUX_SAME';save('COUNTS_TARGET.json',dict(rows=full,status='PASS',size_label=label,reduction=88108488218/count,checkpoint=clock('stage3_counts_checkpoint')))

def compact_control():
 packet,_,_=make_case(11,4,2,1,765330011);sat,E,_=build_compact(packet);base=count_base(E.model);mux=count_mux(E.model,base);emitted={}
 for kind in ['M1','M6']:
  sink=Sink();sat.Solver=lambda name='g4':sink;C=(sat.CNF if kind=='M1' else mux_class(sat))(E.model);C.sync();actual=dict(clauses=C.clauses,sat_variables=C.next,stream_sha256=sink.digest.hexdigest());pred=base if kind=='M1' else mux;assert all(actual[k]==pred[k] for k in ['clauses','sat_variables']);emitted[kind]=actual
 return dict(status='PASS',N=11,A=4,m=2,tag=765330011,M1=base,M6=mux,emitted=emitted,representation='753 compact action tables; bridge calibration for target comparator')
if __name__=='__main__':save('COMPACT_COUNT_CONTROL.json',compact_control())
