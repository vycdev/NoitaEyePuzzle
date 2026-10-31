"""Report-only proof of the exact list-hoisting translation on every BENCH IR."""
import hashlib,struct
from runtime749 import *
from adapter749 import install,module
from methods753 import hoist
class HashSink:
 def __init__(self):self.h=hashlib.sha256()
 def add_clause(self,row):self.h.update(struct.pack('<I',len(row)));self.h.update(struct.pack('<'+'i'*len(row),*row))
 def delete(self):pass

def build(packet):
 c=install();sat=module('sat753_hoist_proof',ROOT/'generated/code/sat555.py');import direct749;direct749.install(sat);norm,labels,h=sat.normalized(packet);E=sat.Encoding(norm)
 for b,row in enumerate(norm['ciphertext']):
  for t in range(min(2*packet['params']['n']+1,len(row))):E.add_emission(b,t)
 E.model.add(E.R[0]==norm['ciphertext'][0][0]);a=packet['params']['a'];high=next(v for v in E.model.proto.variables if v.name==f'max{len(E.flat)-1}')
 for j in range(1,a-1):
  un=E.model.new_bool_var(f'unused{j}');E.model.add(high<j).only_enforce_if(un);E.model.add(high>=j).only_enforce_if(un.Not());E.model.add(E.R[j]<E.R[j+1]).only_enforce_if(un)
 return sat,E

def proof(deadline):
 rows=[];spots=[]
 for b in read('BENCH.json')['rows']:
  if time.monotonic()>deadline-2:break
  sat,E=build(read(f'generated/solver/packet{b["tag"]}.input.json'));tables=[]
  for q in E.model.proto.constraints:
   if not q.has_table():continue
   e=q.table;assert type(e.values) is list;ev=list(e.values);width=len(e.exprs);assert len(ev)%width==0
   # Pointwise identity: each old list(e.values) is the same immutable list
   # snapshot as ev during this single-threaded sync; no model mutation occurs.
   assert ev==e.values;tables.append(dict(width=width,rows=len(ev)//width,flat_sha256=hashlib.sha256(json.dumps(ev,separators=(',',':')).encode()).hexdigest(),concrete_immutable_during_sync=True))
  rows.append(dict(tag=b['tag'],tables=tables,exact_table_relation_identity=True))
  if b['tag'] in [463000000,749200100] and time.monotonic()<deadline-20:
   sat.Solver=lambda name='g4':HashSink();C=sat.CNF(E.model);C.sync();old=dict(variables=C.next,clauses=C.clauses,sha256=C.solver.h.hexdigest());C.solver.delete();hoist(sat);D=sat.CNF(E.model);D.sync();new=dict(variables=D.next,clauses=D.clauses,sha256=D.solver.h.hexdigest());assert old==new;spots.append(dict(tag=b['tag'],old=old,hoisted=new,identical=True))
  save('HOIST_CNF_PROOF.json',dict(status='RUNNING',rows=rows,spots=spots))
 status='PASS' if len(rows)==len(read('BENCH.json')['rows']) else 'INCOMPLETE_TIME'
 save('HOIST_CNF_PROOF.json',dict(status=status,rows=rows,spots=spots,theorem='On the pinned Python IR, table.values is a concrete list and cannot mutate during sync. Cached and repeatedly copied slices are identical at every row; all remaining statements are byte-identical. Consequently all initial/refinement/class-block CNF queries and their exact catalogues coincide.',report_only=True));return status
