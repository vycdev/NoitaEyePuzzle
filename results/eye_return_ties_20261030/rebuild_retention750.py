import common750 as C
import json,runpy,sys
C.clock('retention_empty_rebuild_before');dest=C.G/'retention_empty_rebuild';dest.mkdir(exist_ok=False)
original={n:C.load(C.P/n) for n in ('RETENTION.json','RETENTION_POSITIONS.json')};realclock=C.clock;realG=C.G;realP=C.P;realsave=C.save
C.G=dest;C.P=dest;C.clock=lambda stage:None
C.save=lambda n,x,base=dest:realsave(n,x,base)
import retention750 as R
R.main();runpy.run_path(str(realP/'retention_positions750.py'),run_name='__main__')
checks=[]
for n,expected in original.items():
 actual=C.load(dest/n)
 # Elapsed execution time is metadata, not a statistical table value.
 for x in (actual,expected):x.pop('seconds',None)
 assert C.objsha(actual)==C.objsha(expected),n;checks.append(dict(name=n,canonical_hash=C.objsha(actual)))
realsave('RETENTION_REBUILD.json',dict(status='PASS',empty_directory=str(dest.relative_to(C.ROOT)),draws=2000,entire_statistical_tables_canonical_equal=True,timing_metadata_excluded=True,checks=checks),realP);realclock('retention_empty_rebuild_checkpoint')
