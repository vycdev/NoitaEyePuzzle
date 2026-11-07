"""Stage2 build, controlled exact-engine validation and synthetic power pilot."""
from tc1177_common import *
from tc1177_run import child
from tc1177_checkpoint import checkpoint

def main():
 clock('stage2_start')
 m=child('clang++',['-O3','-std=c++17','-dynamiclib','scripts/tc1177_engine.cpp','-o',G/'engine.dylib'],'engine_build',120,native=True);assert m['reason']=='EXIT'
 good=False
 for cap in (300,900):
  m=child('scripts/tc1177_controls.py',[],f'exact_controls_{cap}',cap)
  if m['reason']=='EXIT'and(R/'CONTROLS1177.json').exists():good=read(R/'CONTROLS1177.json')['status']=='PASS';break
  if m['reason']not in('TIME','MEMORY'):raise RuntimeError('FAILED_CONTROL '+str(m))
 assert good,'controls did not finish under primary and raised cap'
 write(R/'CRIBFREE1177.json',dict(status='IMPLEMENTED_VALIDATED',premise='Q[g] belongs to every observed context image of K[p]; bijective Q and per-context injectivity are necessary and sufficient. Each exact phase-domain removal has zero supported coordinate or fails a local perfect matching. Global Hall/SCC removes exactly unsupported naming edges. Binary phase-domain partitions are disjoint and exhaustive. Finite search is complete when it terminates; a cap remains UNKNOWN.',leaf='All19phase choices singleton; exact global perfect matching produces a full naming; every observation has a unique source letter. Independent encrypter verifies all nine bodies before SAT is returned.',controls=pin(R/'CONTROLS1177.json'),code=[pin(ROOT/'scripts/tc1177_engine.cpp'),pin(ROOT/'scripts/tc1177_decoder.py')],binary=pin(G/'engine.dylib')))
 checkpoint('exact image and Hall controls before synthetic pilot')
 m=child('scripts/tc1177_pilot.py',[],'pilot_controller',min(2400,(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-60))
 # This controller calls one numerical child at a time; supervisor controller
 # bookkeeping does not start an additional numerical worker.
 assert m['reason']=='EXIT',m
 checkpoint('synthetic crib-free power pilot complete')
if __name__=='__main__':main()
