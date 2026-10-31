print('765_PROOF_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,hashlib,struct
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
from adapter749 import install,module,make_case
from core765 import prepare,fast_add
from mux765 import mux_class
class Sink:
 def __init__(self):self.digest=hashlib.sha256();self.count=0;self.literals=0
 def add_clause(self,row):self.digest.update(struct.pack('<I',len(row)));self.digest.update(struct.pack('<'+'i'*len(row),*row));self.count+=1;self.literals+=len(row)
 def delete(self):pass
clock('stage3_design_proof_before');c=install();sat=module('sat765_guard',D/'generated/code/sat555.py');import direct749;direct749.install(sat);M=direct749.Model();M.new_int_var(0,2240,'pathidx_target_audit');sat.Solver=lambda name='g4':Sink()
try:sat.CNF(M).sync()
except AssertionError as e:guard=dict(status='PASS',M1_guard_raises=str(e),domain=2241,limit=999)
else:raise AssertionError('Original target guard unexpectedly absent')
fast_add(sat);C=mux_class(sat)(M);C.sync();assert len(C.index_bits[0])==12;guard.update(M6_index_bits=12,counting_only_full_target=True,theory_sha256=digest(D/'THEORY.md'));save('TARGET_SHAPE_AUDIT.json',guard)
proof=[]
for r in read('BENCH_INPUTS.json')[:8]:
 packet=read(f'generated/solver/packet{r["tag"]}.input.json');c,fast,E,*_=prepare(packet,'cadical195');plain=module('sat765_original_'+str(r['tag']),D/'generated/code/sat555.py');direct749.install(plain);values=[]
 for kind,s in [('original',plain),('set_lookup',fast)]:
  sink=Sink();s.Solver=lambda name='g4':sink;C=s.CNF(E.model);w=time.monotonic();cpu=time.process_time();C.sync();values.append(dict(kind=kind,hash=sink.digest.hexdigest(),clauses=C.clauses,literals=sink.literals,cpu=time.process_time()-cpu,wall=time.monotonic()-w))
 assert values[0]['hash']==values[1]['hash'];proof.append(dict(tag=r['tag'],identical=True,rows=values));save('SET_LOOKUP_PROOF.json',dict(status='RUNNING',rows=proof))
save('SET_LOOKUP_PROOF.json',dict(status='PASS',rows=proof,mathematical_reason='Replacing repeated list membership with membership in set(row) leaves each tautology predicate unchanged; row order and clause bytes are unchanged.'))
packet,_,_=make_case(13,4,3,1,765330013);save('generated/solver/packet765330013.input.json',packet);clock('stage3_design_proof_checkpoint')
