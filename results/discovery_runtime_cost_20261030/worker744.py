"""Fresh interpreter, one persistent SAT instance, no evaluator reads."""
import sys,time
BOOT_W=time.monotonic();BOOT_C=time.process_time()
import importlib.util,json,os,resource
from pathlib import Path
from runtime744 import *
sys.dont_write_bytecode=True

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def adapter(code):
    if code=='555':
        p=ROOT.parents[1]/'results/n11_discovery_new_paradigm_20261030/common555.py'
        c=module('common555',p);c.ROOT=ROOT;c.install();c.history()
    else:
        # Original738 adapter and dependencies, copied byte-for-byte; roots redirected.
        core=module('core738',ROOT/'generated/code738/core738.py');core.ROOT=ROOT
        c=module('common555',ROOT/'generated/code738/common555.py');c.ROOT=ROOT
        # load() resolves the copied model at ROOT; redirect its exact model path.
        oldload=c.load
        def load(path,name):return module(name,ROOT/'generated/code738/model518.py')
        c.load=load;c.install();c.history()
    os.environ['TMPDIR']=str(ROOT/'generated/tmp')
    return c

def main():
    code,instr,tag,stem,cap,fault=sys.argv[1:];tag=int(tag);cap=float(cap);instr=bool(int(instr))
    before=calibration();c=adapter('555' if code=='direct' else code)
    # 555 dependency selection is identical to its original sys.path order.
    if code=='738':sys.path.insert(0,str(ROOT/'generated/code738'))
    sat=module('sat744_selected',ROOT/f'generated/code{738 if instr else 555}/sat555.py')
    if code=='direct':
        import direct744;direct744.install(sat)
    meter=Meter();meter.layers['interpreter_imports']=dict(wall=time.monotonic()-BOOT_W-sum(x['wall'] for x in before.values()),cpu=time.process_time()-BOOT_C-sum(x['cpu'] for x in before.values()))
    Encoding=sat.Encoding;CNF=sat.CNF
    for name in ['__init__','add_emission','refine']:
        setattr(Encoding,name,meter.wrap(getattr(Encoding,name),'ortools_construction'))
    Encoding.block_class=meter.wrap(Encoding.block_class,'class_blocks')
    original_sync=CNF.sync
    first=[True]
    def sync(self):
        with meter.layer('cnf_translation'):
            original_sync(self)
            if fault=='encoding' and first[0]:
                first[0]=False
                for _ in range(2):
                    extra=CNF(self.model);original_sync(extra);extra.solver.delete()
    CNF.sync=sync
    OriginalSolver=sat.Solver
    class SolverProxy:
        def __init__(self,*a,**kw):self.inner=OriginalSolver(*a,**kw);self.saved_clauses=[];self.fault_done=False
        def __getattr__(self,n):return getattr(self.inner,n)
        def add_clause(self,row):
            self.saved_clauses.append(list(row));return self.inner.add_clause(row)
        def solve_limited(self,*a,**kw):
            with meter.layer('solving'):
                if fault=='solving' and not self.fault_done:
                    self.fault_done=True
                    # Fault: solve two complete redundant copies of the initial CNF.
                    for _ in range(2):
                        extra=OriginalSolver(name='g4',bootstrap_with=self.saved_clauses)
                        extra.solve();extra.delete()
                out=self.inner.solve_limited(*a,**kw)
                return out
    sat.Solver=SolverProxy
    for obj,name in [(Encoding,'witness')]:setattr(obj,name,meter.wrap(getattr(obj,name),'replay'))
    import solver270,source_probability
    solver270.physical=meter.wrap(solver270.physical,'replay');solver270.legal=meter.wrap(solver270.legal,'replay')
    source_probability.probability=meter.wrap(source_probability.probability,'replay')
    packet=read(f'generated/solver/packet{tag}.input.json')
    w=time.monotonic();cpu=time.process_time()
    with meter.layer('control_serialization'):
        out=sat.propose(packet,stem,cap,744000000+tag%100000)
    out.update(layers=meter.layers,measured_wall=time.monotonic()-w,measured_cpu=time.process_time()-cpu,peak_memory_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,code=code,instrumentation=instr,fault=fault,calibration_before=before,calibration_after=calibration(),own_priority=os.getpriority(os.PRIO_PROCESS,0))
    save(f'generated/solver/{stem}.output.json',out)
    print(json.dumps(dict(stem=stem,complete=out['complete'],classes=len(out['classes']),cpu=out['measured_cpu'],wall=out['measured_wall'],layers=out['layers'])),flush=True)
if __name__=='__main__':main()
