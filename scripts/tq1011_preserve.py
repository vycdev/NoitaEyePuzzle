"""Compare named historical puzzle receipts with the task's starting commit."""
import sys
sys.dont_write_bytecode=True
from tq1011_common import *

def main():
    base=subprocess.check_output(['git','rev-parse','bf04c3492'],text=True).strip()
    paths=['AGENTS.md','scripts/jb1008_engine.cpp','scripts/jb1008_leading_equivalence.py',
           'scripts/tol1001_physical.py','results/joint_bound_1008_20261104/LADDER1008.json',
           'results/joint_bound_1008_20261104/LADDER_RULES1008.json',
           'results/joint_bound_1008_20261104/LADDER_EQUIVALENCE1008.json',
           'results/joint_bound_1008_20261104/PILOT_e1_RESULT1008.json',
           'results/joint_bound_1008_20261104/PILOT_e2_RESULT1008.json',
           'results/joint_bound_1008_20261104/LEADING_EQUIVALENCE1008.md',
           'results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md']
    rows=[]
    for path in paths:
        old=subprocess.check_output(['git','show',base+':'+path])
        h=hashlib.sha256(old).hexdigest();assert sha(ROOT/path)==h,path
        rows.append(dict(path=path,sha256=h,bytes=len(old),unchanged=True))
    write(R/'PRESERVATION1011.json',dict(status='PASS',starting_commit=base,paths=rows))
    clock('stage5_preservation_checkpoint',unchanged=len(rows))

if __name__=='__main__':main()
