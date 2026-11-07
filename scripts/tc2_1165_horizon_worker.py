"""Supervised entry for the unchanged CNF plus prefix-witness observer."""
import runpy,sys
from pathlib import Path
_,ip,op=sys.argv[1:]
p=str(Path(__file__).with_name('tc2_1165_cnf_horizon.py'))
sys.argv=[p,ip,op]
runpy.run_path(p,run_name='__main__')
