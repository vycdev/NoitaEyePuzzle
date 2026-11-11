"""Explicit owner-directed, unscored replay into a new task-owned directory."""
from sc1289_common import *

def main():
 assert REFIT,'Use a unique SC1289_REFIT tag for an authorized development replay'
 assert not (R/'PINS.json').exists(),'REFIT_ALREADY_EXISTS'
 for name in ('setup','stage0','stage1','depth20','collect','harness_check','fit_check','fit','audit'):
  subprocess.run([PY,'-B','scripts/sc1289_'+name+'.py'],cwd=ROOT,check=True)
 print('Unscored replay finished. Historical receipts unchanged; no job automatically requested.')
if __name__=='__main__':main()
