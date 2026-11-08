"""Sequential research controller: no overlapping numerical children."""
from sp1198_common import *
def main():
 for n in (2,3,4,5):
  clock('controller_stage_before',number=n)
  with (G/f'logs/stage{n}.log').open('w') as f:r=subprocess.run([PY,str(ROOT/f'scripts/sp1198_stage{n}.py')],stdout=f,stderr=subprocess.STDOUT)
  if r.returncode:raise RuntimeError(f'Stage{n} failed: see owned log')
 clock('controller_science_complete')
if __name__=='__main__':main()
