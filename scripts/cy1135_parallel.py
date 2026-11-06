"""Read-only library loading for a second serial numerical worker."""
import cy1135_engine as engine
import cy1135_measure as measure
import cy1135_screen as screen
from cy1135_screen import *
def load_engine():
 # Identical initialization from the already-qualified build function, with
 # only its compiler subprocess removed. No loaded dylib is overwritten.
 tree=ast.parse((ROOT/'scripts/cy1135_engine.py').read_text());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='build');fn.body=[x for x in fn.body if not (isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and ast.unparse(x.value.func)=='subprocess.run')];exec(compile(ast.Module(body=[fn],type_ignores=[]),'cy1135_readonly_library_load','exec'),engine.__dict__);engine.build()
def load_metrics():
 measure._METRICS=measure.ctypes.CDLL(str(G/'metrics.dylib'));measure._METRICS.cy_metrics.argtypes=[measure.ctypes.c_void_p]*3+[measure.ctypes.c_int,measure.ctypes.c_void_p]
def attach():
 load_engine();load_metrics();screen.build=lambda:None;screen.build_detectors=lambda:None;screen.measures=measure.measures

def main():
 clock('parallel_partition_freeze_before',concurrent_numerical_workers=2)
 rows=[r for r in read(G/'grammar_members.json') if r['family']=='DECK'];write(G/'partition_deck.json',rows)
 write(R/'PARALLEL_PARTITION1135.json',dict(before_second_worker_screening=True,total_workers_at_most=2,library_threads_each=1,primary='Existing INITIAL3controller completes FINITEprefix; root stops only its owned tool session once all16384FINITErows exist. Any duplicateDECKprefix is preserved and receives no extra coverage.',secondary=dict(label='PART_DECK',members=len(rows),inventory=pin(G/'partition_deck.json')),same_frozen_source_thresholds_and_key_domain=True,read_only_native_artifacts=[pin(G/'native.dylib'),pin(G/'metrics.dylib')],code=pin(Path(__file__)),Eye_reads=0))
 checkpoint('stage2 freeze two disjoint state-shape partitions at two numerical workers')
 attach()
 for i,family in enumerate(['FINITE','DECK']):
  inp=read(G/f'answers/control_full_{i}.json');assert inp['family']==family;assert inverse(family,inp['mask'],inp['key'],inp['ciphertext'])==inp['plaintext'];assert native_encode(family,inp['mask'],inp['key'],inp['plaintext'])==inp['ciphertext']
 screen.run('PART_DECK',rows)
if __name__=='__main__':main()
